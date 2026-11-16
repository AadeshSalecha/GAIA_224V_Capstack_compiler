"""Three LLM baselines from the original proposal, on the same backbone as the other LLM steps (Claude Opus 5.5):

  llm_web  a plain LLM with web search and fetch, and no access to the database. It names institutions; the names are
           resolved to providers through the alias table. Unresolved names are kept (they are misses for recall).
  rag      retrieval over one flattened text document per capital provider (local embeddings, BAAI/bge-small-en-v1.5),
           top 100 retrieved, the LLM re-orders the top 50, retrieval order fills places 51-100.
  agent    a tool-calling agent with a read-only SQL tool on the database and web search, at most 12 turns.

Every call returns {"order": [canonical_id, ...], "items": [...], "unresolved": [...], "searches": [...], "urls": [...],
"evidence": str, "leak": bool, "seconds": float, "cost": {...}}.

Held-out deals: the caller imports eval/evaldb first, so capstack.db.connect() is the evaluation copy, where the held-out
deals are deleted; `heldout=True` asserts that. Leakage that remains, and that the `leak` flag tries to catch:
  - web search can find the historical deal (press releases), and the model may remember it;
  - free text in the database (provider descriptions, dossiers) was not scrubbed of the held-out deals. RAG documents use
    description and mandate text only; the agent may not read gaia.dossier, gaia.evidence, track_record,
    research_summary or the run schema (results of earlier runs).
`leak` is True when text the system saw (search results, fetched pages, SQL rows, or the RAG documents it was shown)
names the true investor together with the counterparty or the amount.
"""
import json, os, re, sys, time, threading, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anthropic
from pydantic import BaseModel
import llm
from capstack.db import connect, Vocab, ROOT
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import common

MODEL = os.environ.get("BASELINE_MODEL", "claude-opus-5-5")
# Prices are an assumption for cost estimates only (Opus 5.5 list prices were not verified): USD per token, per search.
PRICE_IN, PRICE_OUT, PRICE_SEARCH = float(os.environ.get("PRICE_IN", 5)) / 1e6, float(os.environ.get("PRICE_OUT", 25)) / 1e6, 0.01
client = anthropic.Anthropic(max_retries=6, timeout=anthropic.Timeout(600, connect=20))
_lock = threading.Lock()
cost = {}          # tag -> {"calls", "in", "out", "searches", "usd"}


def charge(tag, u):
    s = getattr(getattr(u, "server_tool_use", None), "web_search_requests", 0) or 0
    tin = (u.input_tokens or 0) + (getattr(u, "cache_creation_input_tokens", 0) or 0) + (getattr(u, "cache_read_input_tokens", 0) or 0)
    usd = tin * PRICE_IN + (u.output_tokens or 0) * PRICE_OUT + s * PRICE_SEARCH
    with _lock:
        d = cost.setdefault(tag, {"calls": 0, "in": 0, "out": 0, "searches": 0, "usd": 0.0})
        d["calls"] += 1; d["in"] += tin; d["out"] += u.output_tokens or 0; d["searches"] += s; d["usd"] += usd
    llm.count(tag, u)
    return usd


def _final(**kw):
    """One request with a hard 5-minute limit, retried twice (a streamed request once hung for 17 minutes)."""
    for attempt in range(3):
        try:
            return client.messages.create(timeout=300, **kw)
        except anthropic.APITimeoutError:
            if attempt == 2:
                raise
            print("  request timed out; retrying", file=sys.stderr, flush=True)


# ---------------------------------------------------------------- shared helpers
_vocab = {}
def vocab():
    with connect() as c:
        key = c.info.dbname
        if key not in _vocab:
            _vocab[key] = Vocab(c.cursor())
        return _vocab[key]


def assert_eval_db():
    with connect() as c:
        assert c.info.dbname.endswith("_eval"), f"held-out baseline would read {c.info.dbname}, not the evaluation copy"


def money(x):
    x = float(x)
    return f"USD {x/1e9:.1f} billion" if x >= 1e9 else f"USD {x/1e6:.1f} million" if x >= 1e6 else f"USD {x/1e3:.0f} thousand"


def deal_text(deal, slot):
    """Plain-English rendering of one slot of a structured deal (the shape pipeline.deal_from_json takes)."""
    v = vocab()
    parts = [f"Capital-stack slot: {v.name(slot['instrument'])}."]
    if slot.get("amount_usd") is not None:
        a = slot["amount_usd"]
        lo, hi = (a[0], a[1]) if isinstance(a, (list, tuple)) else (a, a)
        parts.append(f"Size: about {money(lo)}." if lo == hi else f"Size: {money(lo)} to {money(hi)}.")
    if slot.get("tenor_years") is not None:
        t = slot["tenor_years"]
        lo, hi = (t[0], t[1]) if isinstance(t, (list, tuple)) else (t, t)
        parts.append(f"Tenor: {lo:g} years." if lo == hi else f"Tenor: {lo:g} to {hi:g} years.")
    if slot.get("currency"):
        parts.append(f"Currency: {v.name(slot['currency'])}.")
    if deal.get("country"):
        parts.append(f"Country of the project: {v.name(deal['country'])}.")
    if deal.get("sectors"):
        parts.append("Sector: " + ", ".join(v.name(s) for s in deal["sectors"]) + ".")
    return " ".join(parts)


SUFFIX = re.compile(r"\b(the|limited|ltd|plc|inc|llc|jsc|pjsc|co|company|corp|corporation|pte|sa|ag|nv|n v|bv|mbh|gmbh|tbk|bhd|berhad|"
                    r"public|joint stock commercial|joint stock|commercial)\b")


def variants(name):
    """Normalised forms of a name, strongest first: as given, without brackets, without legal suffixes."""
    n0 = common.norm(name)
    n1 = common.norm(re.sub(r"\([^)]*\)", " ", str(name)))
    strip = lambda x: re.sub(r"\s+", " ", SUFFIX.sub(" ", x)).strip()
    n2 = strip(n1)
    # weaker forms: a bracketed long form ("... (MB Bank)") and the parts of "A / B"
    extra = [strip(common.norm(b)) for b in re.findall(r"\(([^)]+)\)", str(name)) if " " in b.strip()]
    extra += [strip(common.norm(re.sub(r"\([^)]*\)", " ", p))) for p in re.split(r"\s+/\s+", str(name))] if " / " in str(name) else []
    return [x for x in dict.fromkeys([n0, n1, n2] + extra) if len(x) >= 3]


def acronyms(name):
    """Bracketed short forms that look like acronyms: 'FMO', 'VPBank', 'IsDB'."""
    return [common.norm(a) for a in re.findall(r"\(([^)]+)\)", str(name))
            if " " not in a.strip() and 2 <= len(a.strip()) <= 12 and sum(ch.isupper() for ch in a) >= 2]


class Resolver:
    """Institution name -> canonical_id, by the normalised alias table (same rule as the known-names check), plus
    bracket-free and suffix-free forms on both sides, and bracketed acronyms only when they are unique."""
    def __init__(self):
        self.alias, self.name, self.ok, acr = {}, {}, set(), {}
        with connect() as c:
            rows = c.execute("select a.canonical_id, a.alias from gaia.provider_alias a join gaia.provider p "
                             "using (canonical_id) where p.is_capital_provider").fetchall()
            prov = c.execute("select canonical_id, name from gaia.provider where is_capital_provider").fetchall()
        for cid, n in prov:
            self.name[cid] = n; self.ok.add(cid)
        for level in range(6):        # exact forms first, so a looser form never overrides an exact one
            for cid, n in prov + rows:
                v = variants(n)
                if level < len(v):
                    self.alias.setdefault(v[level], cid)
        for cid, n in prov + rows:
            for a in acronyms(n):
                acr.setdefault(a, set()).add(cid)
        self.acr = {a: next(iter(c)) for a, c in acr.items() if len(c) == 1}

    def __call__(self, s):
        if not s:
            return None
        s = str(s).strip()
        if s in self.ok:
            return s
        for v in variants(s):
            if v in self.alias:
                return self.alias[v]
        for a in acronyms(s):
            if a in self.acr:
                return self.acr[a]
        return None

_res = {}
def resolver():
    with connect() as c:
        key = c.info.dbname
    if key not in _res:
        _res[key] = Resolver()
    return _res[key]


def leak_check(truth, text):
    """True if `text` names the true investor together with the counterparty or the amount of the held-out deal."""
    if not truth or not text:
        return False
    t = common.norm(text)
    names = [common.norm(n) for n in truth.get("investor_names", []) if n and len(common.norm(n)) >= 4]
    if not any(f" {n} " in f" {t} " for n in names):
        return False
    cp = common.norm(truth.get("counterparty") or "")
    if cp and len(cp) >= 4 and "unnamed" not in cp and f" {cp} " in f" {t} ":
        return True
    a = truth.get("amount_usd")
    if a:
        m = float(a) / 1e6
        for s in {f"{m:.1f} million", f"{m:g} million", f"{m:.1f}m", f"{m:g}m", f"{int(round(float(a))):,}".replace(",", " ")}:
            if common.norm(s) and f" {common.norm(s)} " in f" {t} ":
                return True
    return False


def strings(o, out):
    if isinstance(o, str):
        if len(o) > 30:
            out.append(o)
    elif isinstance(o, dict):
        for v in o.values():
            strings(v, out)
    elif isinstance(o, list):
        for v in o:
            strings(v, out)


def parse_list(text):
    m = re.search(r"\[.*\]", text or "", re.S)
    try:
        x = json.loads(m.group(0)) if m else []
    except Exception:
        x = []
    return [i for i in x if isinstance(i, dict)]


def finish(items, extra, t0, tag, usd):
    """Resolve names, de-duplicate, build the common return shape."""
    rs = resolver()
    out, seen, unresolved = [], set(), []
    for it in items:
        cid = rs(it.get("canonical_id")) or rs(it.get("name"))
        if not cid:
            unresolved.append(it.get("name") or it.get("canonical_id")); continue
        if cid in seen:
            continue
        seen.add(cid)
        out.append({"canonical_id": cid, "name": rs.name.get(cid), "given_name": it.get("name"), "reason": it.get("reason", "")})
    return {"order": [o["canonical_id"] for o in out], "items": out, "unresolved": unresolved, "seconds": round(time.time() - t0, 1),
            "usd": round(usd, 4), "system": tag, **extra}


# ---------------------------------------------------------------- llm_web
WEB_SYS = """You are a climate-finance analyst. Name the capital providers most likely to fill one slot of a deal's capital stack: institutions (development finance institutions, development banks, guarantors, commercial and local banks, funds, impact investors, insurers) that provide this instrument, in this country or region, for this kind of asset, at about this size. Use web search to check what institutions actually do; you have no database. Rank the strongest candidates first.
Answer with ONLY a JSON array (no prose, no code fence) of up to 25 objects: [{"name": "<institution's full official name>", "reason": "<one or two sentences: why it fits, from what you found>"}]"""
WEB_TOOLS = [{"type": "web_search_20260209", "name": "web_search", "max_uses": 5},
             {"type": "web_fetch_20260209", "name": "web_fetch", "max_uses": 3}]


def user_text(deal, slot, brief=None):
    """The user message of llm_web and agent: the slot in plain English, plus the brief in the case studies."""
    return deal_text(deal, slot) + (f"\n\nDeal brief:\n{brief}" if brief else "")


def llm_web(deal, slot, brief=None, truth=None, heldout=False):
    t0, usd = time.time(), 0.0
    q = user_text(deal, slot, brief)
    msgs = [{"role": "user", "content": q}]
    corpus, searches, urls, text = [], [], [], ""
    for _ in range(5):
        r = _final(model=MODEL, max_tokens=16000, system=WEB_SYS, tools=WEB_TOOLS, messages=msgs, thinking={"type": "adaptive"})
        usd += charge("llm_web", r.usage)
        for b in r.content:
            d = b.model_dump()
            ty = d.get("type", "")
            if ty == "text":
                text += d.get("text") or ""
            elif ty == "server_tool_use":
                (searches if d.get("name") == "web_search" else urls).append(json.dumps(d.get("input"))[:300])
            elif ty.endswith("tool_result"):
                strings(d.get("content"), corpus)
                for x in (d.get("content") or []) if isinstance(d.get("content"), list) else []:
                    if isinstance(x, dict) and x.get("url"):
                        urls.append(x["url"])
        if r.stop_reason != "pause_turn":
            break
        msgs.append({"role": "assistant", "content": r.content})
    ev = "\n".join(corpus)
    return finish(parse_list(text)[:25], {"searches": list(dict.fromkeys(searches)), "urls": urls[:60], "evidence": ev[:20000],
                                          "leak": leak_check(truth, ev)}, t0, "llm_web", usd)


# ---------------------------------------------------------------- rag
EMB_MODEL = os.environ.get("RAG_EMBED_MODEL", "BAAI/bge-small-en-v1.5")
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
_rag = {}
_rag_lock = threading.Lock()


def _docs(cur):
    v = Vocab(cur)
    prov = cur.execute("""select canonical_id, name, category, home_market, is_global, left(description, 900), left(mandate_text, 700)
                          from gaia.provider where is_capital_provider order by canonical_id""").fetchall()
    alias = {}
    for cid, a in cur.execute("select canonical_id, alias from gaia.provider_alias").fetchall():
        alias.setdefault(cid, []).append(a)
    cl = {}
    for cid, f, pol, t, lo, hi, txt, slot in cur.execute(
            "select canonical_id, field, polarity, value_term, value_min, value_max, value_text, slot from kb.mandate_clause_current "
            "where state = 'observed' order by canonical_id, field, polarity").fetchall():
        val = v.name(t) if t else txt if txt else f"{lo if lo is not None else ''}–{hi if hi is not None else ''}"
        s = f" (for {v.name(slot)})" if slot else ""
        cl.setdefault(cid, {}).setdefault((f, pol), []).append(f"{val}{s}")
    deals = {}
    for cid, country, instr, n in cur.execute(
            "select investor_id, country, instrument_term, count(*) from gaia.deal_history where investor_id is not null "
            "group by 1, 2, 3 order by 4 desc").fetchall():
        deals.setdefault(cid, []).append(f"{n} in {country or '?'} ({v.name(instr) if instr else 'instrument unknown'})")
    docs = []
    for cid, name, cat, home, glob, desc, mand in prov:
        lines = [f"{name}. Type: {cat}. Home market: {home or ('global' if glob else 'unknown')}."]
        if alias.get(cid):
            lines.append("Also known as: " + "; ".join(sorted(set(alias[cid]))[:8]) + ".")
        if desc:
            lines.append("Description: " + desc)
        if mand:
            lines.append("Mandate: " + mand)
        for (f, pol), vals in sorted(cl.get(cid, {}).items()):
            lines.append(f"{f} {pol}: " + ", ".join(dict.fromkeys(vals))[:300])
        if deals.get(cid):
            lines.append("Recorded deals: " + "; ".join(deals[cid][:8]) + ".")
        docs.append((cid, "\n".join(lines)))
    return docs


def rag_index():
    with connect() as c:
        key = c.info.dbname
        with _rag_lock:
            if key in _rag:
                return _rag[key]
            import numpy as np
            from sentence_transformers import SentenceTransformer
            docs = _docs(c.cursor())
            h = hashlib.md5("\n\n".join(d for _, d in docs).encode()).hexdigest()[:12]
            path = os.path.join(ROOT, "data", "private", "rag", f"{key}_{EMB_MODEL.replace('/', '_')}_{h}.npz")
            model = SentenceTransformer(EMB_MODEL)
            if os.path.exists(path):
                emb = np.load(path)["emb"]
            else:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                emb = model.encode([d for _, d in docs], batch_size=64, normalize_embeddings=True, show_progress_bar=False)
                np.savez(path, emb=emb, ids=np.array([i for i, _ in docs]))
            _rag[key] = (docs, emb, model)
            return _rag[key]


class Rerank(BaseModel):
    class Item(BaseModel):
        doc: int
        reason: str
    ranking: list[Item]


RERANK_SYS = """You are a climate-finance analyst. You get one slot of a deal's capital stack and up to 50 capital-provider records retrieved from a database. Order the providers from most to least likely to fill this slot (provides this instrument, in this country or region, for this kind of asset, at about this size), judging from the records and what you know about the institutions. Missing information is not a reason to rank a provider last. Return every record number once, best first, each with a reason of at most 20 words."""


def rag_prepare(deal, slot, brief=None, truth=None, k=100, rerank_n=50):
    """Retrieval (local, no LLM) and the rerank request. Returns a JSON-serialisable dict: the user message, the
    retrieved canonical_ids (top k), the ones shown to the reranker, their documents, and the leak flag."""
    import numpy as np
    docs, emb, model = rag_index()
    q = deal_text(deal, slot)
    with _rag_lock:
        qe = model.encode([QUERY_PREFIX + q + (" " + brief[:1500] if brief else "")], normalize_embeddings=True)[0]
    sims = emb @ qe
    top = [int(j) for j in np.argsort(-sims)[:k]]
    shown = top[:rerank_n]
    body = "\n\n".join(f"[{i}] {docs[j][1][:1100]}" for i, j in enumerate(shown))
    return {"q": q, "user": f"{q}" + (f"\n\nDeal brief:\n{brief}" if brief else "") + f"\n\nPROVIDER RECORDS\n{body}",
            "top": [docs[j][0] for j in top], "shown": [docs[j][0] for j in shown],
            "ev": {docs[j][0]: docs[j][1] for j in shown}, "leak": leak_check(truth, body)}


def rag_finish(prep, ranking, t0, usd):
    """ranking: [(record number, reason), ...] as the reranker returned it."""
    shown, order, items = prep["shown"], [], []
    for doc, reason in ranking:
        if 0 <= doc < len(shown) and shown[doc] not in order:
            order.append(shown[doc]); items.append({"canonical_id": shown[doc], "reason": reason})
    for cid in prep["top"]:           # anything the reranker left out keeps its retrieval place, then 51-100
        if cid not in order:
            order.append(cid); items.append({"canonical_id": cid, "reason": "(retrieval order)"})
    out = finish(items, {"searches": [prep["q"]], "urls": [], "leak": prep["leak"]}, t0, "rag", usd)
    for it in out["items"]:
        it["evidence"] = prep["ev"].get(it["canonical_id"], "")[:20000]
    out["evidence"] = ""
    return out


def rag(deal, slot, brief=None, truth=None, heldout=False, k=100, rerank_n=50):
    t0, usd = time.time(), 0.0
    prep = rag_prepare(deal, slot, brief=brief, truth=truth, k=k, rerank_n=rerank_n)
    r = client.messages.parse(model=MODEL, max_tokens=16000, system=RERANK_SYS, thinking={"type": "adaptive"},
                              messages=[{"role": "user", "content": prep["user"]}], output_format=Rerank)
    usd += charge("rag", r.usage)
    return rag_finish(prep, [(it.doc, it.reason) for it in (r.parsed_output.ranking if r.parsed_output else [])], t0, usd)


# ---------------------------------------------------------------- agent
SCHEMA = """Postgres, read-only. Main tables (others exist but are not needed):
gaia.provider(canonical_id text pk, name, category, home_market (one of 11 markets or null), is_global bool, is_capital_provider bool -- only rows with true are candidates, description, mandate_text, website, min_check_raw, max_check_raw, aum_raw)
gaia.provider_alias(canonical_id, alias, alias_norm -- lower-case, punctuation removed)
gaia.deal_history(investor_id -> provider, investor_name, counterparty_name, country text e.g. 'Vietnam', sector_raw, role_raw, instrument_term, amount_usd, deal_year, source)
kb.vocab_term(term_id e.g. 'geo:vietnam','sector:mob_e2w','instr:senior_debt','ccy:vnd', kind geography|sector|instrument|currency, label, parent_id)
kb.vocab_ancestor(term_id, ancestor_id, depth) -- closure table: ancestor_id covers term_id (depth 0 = itself)
kb.mandate_clause_current(clause_id, canonical_id, field geography|sector|instrument|currency|ticket_usd|tenor_years|exclusion, polarity allows|only|excludes, value_term, value_min, value_max, value_text, slot -- instrument the clause applies to, null = all, state observed|imputed, confidence, source_kind, evidence_quote, validated_at)
kb.provider_mandate_json(canonical_id, mandate jsonb) -- all current clauses of a provider grouped by field
A clause value matches a deal value when it equals it or is an ancestor of it (use kb.vocab_ancestor). 'allows' = evidence it does this; 'only' = restricted to these values; 'excludes' = never. Imputed clauses are category defaults, not evidence."""
AGENT_SYS = f"""You are a climate-finance analyst with a database of about 4,700 capital providers and a web search tool. Find the capital providers most likely to fill one slot of a deal's capital stack: those that provide this instrument, in this country or region, for this kind of asset, at about this size. Query the database with run_sql (several focused queries; the schema is below), check the strongest candidates on the web if useful, then stop. You have at most 12 turns.
Finish with ONLY a JSON array (no prose, no code fence) of up to 25 objects, best first: [{{"canonical_id": "<id from gaia.provider>", "name": "<name>", "reason": "<one or two sentences: why it fits, citing what the database or the web showed>"}}]

{SCHEMA}"""
SQL_TOOL = {"name": "run_sql", "description": "Run one read-only SQL query on the provider database. Returns up to 200 rows as JSON. 10-second timeout.",
            "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}
BLOCKED = re.compile(r"\brun\s*\.|\bdossier\b|gaia\s*\.\s*evidence|track_record|research_summary|\bpg_|information_schema", re.I)


HIDE = []      # lower-case names; result rows that mention one are withheld (case studies: the deal's own company)


def run_sql(query):
    if BLOCKED.search(query):
        return {"error": "That table or column is not available for this task."}
    try:
        with connect() as c:
            c.read_only = True
            with c.transaction():
                cur = c.cursor()
                cur.execute("set local statement_timeout = '10s'")
                cur.execute(query)
                if cur.description is None:
                    return {"rows": []}
                cols = [d.name for d in cur.description]
                rows = cur.fetchmany(200)
                if HIDE:
                    rows = [r for r in rows if not any(h in " ".join(str(x) for x in r).lower() for h in HIDE)]
                return {"columns": cols, "rows": [[str(x)[:400] if x is not None else None for x in r] for r in rows], "truncated": len(rows) == 200}
    except Exception as e:
        return {"error": f"{type(e).__name__}: {str(e)[:300]}"}


def agent(deal, slot, brief=None, truth=None, heldout=False, max_turns=12):
    if heldout:
        assert_eval_db()
    t0, usd = time.time(), 0.0
    msgs = [{"role": "user", "content": user_text(deal, slot, brief)}]
    tools = [SQL_TOOL, {"type": "web_search_20260209", "name": "web_search", "max_uses": 5}]
    corpus, searches, urls, text = [], [], [], ""
    for turn in range(max_turns):
        last = turn == max_turns - 1
        kw = dict(model=MODEL, max_tokens=16000, system=AGENT_SYS, tools=tools, messages=msgs, thinking={"type": "adaptive"})
        if last:
            kw["tool_choice"] = {"type": "none"}
        t1 = time.time()
        r = _final(**kw)
        usd += charge("agent", r.usage)
        if os.environ.get("BASELINE_VERBOSE"):
            print(f"  agent turn {turn + 1}: {r.stop_reason}, {round(time.time() - t1)}s, ${usd:.3f}", file=sys.stderr, flush=True)
        text = ""
        results = []
        for b in r.content:
            d = b.model_dump()
            ty = d.get("type", "")
            if ty == "text":
                text += d.get("text") or ""
            elif ty == "server_tool_use":
                searches.append("web: " + json.dumps(d.get("input"))[:300])
            elif ty.endswith("tool_result"):
                strings(d.get("content"), corpus)
                for x in (d.get("content") or []) if isinstance(d.get("content"), list) else []:
                    if isinstance(x, dict) and x.get("url"):
                        urls.append(x["url"])
            elif ty == "tool_use" and d.get("name") == "run_sql":
                q = (d.get("input") or {}).get("query", "")
                searches.append("sql: " + q[:600])
                res = run_sql(q)
                s = json.dumps(res, default=str)[:15000]
                corpus.append(s)
                results.append({"type": "tool_result", "tool_use_id": d["id"], "content": s})
        if r.stop_reason == "pause_turn":
            msgs.append({"role": "assistant", "content": r.content}); continue
        if r.stop_reason != "tool_use":
            break
        msgs.append({"role": "assistant", "content": r.content})
        msgs.append({"role": "user", "content": results + ([{"type": "text", "text": "This is your last turn: give the final JSON array now."}]
                                                            if turn == max_turns - 2 else [])})
    ev = "\n".join(corpus)
    return finish(parse_list(text)[:25], {"searches": list(dict.fromkeys(searches)), "urls": urls[:60], "evidence": ev[:20000],
                                          "leak": leak_check(truth, ev), "turns": turn + 1}, t0, "agent", usd)


SYSTEMS = {"llm_web": llm_web, "rag": rag, "agent": agent}


def run(name, deal, slot, brief=None, truth=None, heldout=False):
    if heldout:
        assert_eval_db()
    for attempt in range(4):
        try:
            return SYSTEMS[name](deal, slot, brief=brief, truth=truth, heldout=heldout)
        except (anthropic.APIConnectionError, anthropic.InternalServerError, anthropic.RateLimitError):
            if attempt == 3:
                raise
            time.sleep(30 * (attempt + 1))
