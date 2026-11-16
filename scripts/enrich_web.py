"""Web enrichment: published mandate facts for the providers that matter most, as mandate clauses.

For each target provider:
  1. Research call (Claude Sonnet 5.5 with the web search and web fetch tools): find the institution's published
     eligibility rules and return findings, each a URL plus a verbatim quote.
  2. Verify every quote mechanically: it must appear in text the tools returned, or in the page when this script
     fetches the URL itself. Unverified findings are dropped (and logged).
  3. Extraction call (same prompt and schema as scripts/extract_mandates.py) over the verified quotes only.
Clauses are stored with extractor 'llm:<model>:web', source_kind 'stated_mandate' (high confidence) when the page is on
the provider's own website, else 'desk_research' (medium). Nothing is validated, so no clause can eliminate a provider.

Only the institution's name, category and country are sent out. Every provider's raw findings go to
data/snapshot/<date>/web_enrichment.jsonl, which also makes the run resumable.

Usage: .venv/bin/python scripts/enrich_web.py [--limit N] [--budget USD] [--workers 6] [--ids id1,id2 | --ids-file F] [--retry]
After a run: .venv/bin/python scripts/llm_clauses_io.py export   (so a rebuild restores these clauses for free)
"""
import argparse, io, json, os, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse
import anthropic, httpx2 as httpx
from common import local, snapshot_dir
import extract_mandates as em
import llm_clauses_io

MODEL = os.environ.get("ENRICH_MODEL", "claude-sonnet-5-5")
EXTRACTOR = f"llm:{MODEL}:web"
PRICE_IN, PRICE_OUT, PRICE_SEARCH = 2 / 1e6, 10 / 1e6, 0.01      # Sonnet 5.5 list prices; web search per request
TOOLS = [{"type": "web_search_20260209", "name": "web_search", "max_uses": 4},
         {"type": "web_fetch_20260209", "name": "web_fetch", "max_uses": 3}]
RESEARCH = """You research one capital provider (a development finance institution, development bank, guarantor, fund, bank or insurer) for a database that matches climate-asset deals in Asia and Africa to capital providers. Find what the institution itself publishes about what it can and cannot finance. Prefer its own website, policy documents, product pages, annual reports and investor presentations; a regulator or a shareholder's page is second best; news is a last resort.

Look for, in this order of value:
1. Stated limits: countries or regions it is restricted to or excluded from; minimum and maximum ticket or exposure per deal; maximum tenor; instruments it does not offer; currencies it can or cannot lend or guarantee in; sectors or activities it excludes.
2. What it offers: instruments (senior debt, subordinated or mezzanine debt, equity, fund commitments, guarantees, grants or technical assistance, insurance), typical ticket range in USD, typical tenor, local-currency capability, countries of operation.
3. Climate relevance: whether it finances distributed solar, mini-grids, storage, electric mobility, clean cooking, green buildings, energy efficiency or asset finance for these.

Use at most a few searches and open the most promising pages. Then answer with ONLY a JSON array (no prose, no code fence) of up to 12 findings:
[{"url": "<page the quote is on>", "quote": "<verbatim text copied exactly from that page, at most 40 words, no ellipses>", "year": <year the page or document is from, or null>}]
Each quote must state one fact on its own, including the number or place it is about. Copy characters exactly; never paraphrase or stitch passages together. If you find nothing reliable, answer []."""
_lock = threading.Lock()
spent = {"usd": 0.0, "in": 0, "out": 0, "searches": 0}


def charge(u):
    s = getattr(getattr(u, "server_tool_use", None), "web_search_requests", 0) or 0
    tin = (u.input_tokens or 0) + (getattr(u, "cache_creation_input_tokens", 0) or 0) + (getattr(u, "cache_read_input_tokens", 0) or 0)
    with _lock:
        spent["in"] += tin; spent["out"] += u.output_tokens or 0; spent["searches"] += s
        spent["usd"] += tin * PRICE_IN + (u.output_tokens or 0) * PRICE_OUT + s * PRICE_SEARCH


def strings(o, out):
    """Every long string inside a tool-result block: the text the tools actually returned."""
    if isinstance(o, str):
        if len(o) > 40:
            out.append(o)
    elif isinstance(o, dict):
        for v in o.values():
            strings(v, out)
    elif isinstance(o, list):
        for v in o:
            strings(v, out)


def research(client, row):
    msgs = [{"role": "user", "content": f"Institution: {row['name']}\nType: {row['category']}\n"
             f"Country it is filed under: {row['home'] or 'international'}\nWebsite: {row['website'] or 'unknown'}"}]
    corpus, text = [], ""
    for _ in range(4):
        resp = client.messages.create(model=MODEL, max_tokens=6000, system=RESEARCH, tools=TOOLS, messages=msgs)
        charge(resp.usage)
        for b in resp.content:
            d = b.model_dump()
            if d.get("type") == "text":
                text += d.get("text") or ""
                for c in d.get("citations") or []:
                    if c.get("cited_text"):
                        corpus.append(c["cited_text"])
            elif d.get("type", "").endswith("tool_result"):
                strings(d.get("content"), corpus)
        if resp.stop_reason != "pause_turn":
            break
        msgs.append({"role": "assistant", "content": resp.content})
    m = re.search(r"\[.*\]", text, re.S)
    try:
        found = json.loads(m.group(0)) if m else []
    except Exception:
        found = []
    return [f for f in found if isinstance(f, dict) and f.get("url") and f.get("quote")], em.norm_ws(" \n ".join(corpus))


_pages = {}
def page_text(url):
    if url in _pages:
        return _pages[url]
    txt = ""
    try:
        r = httpx.get(url, timeout=25, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0 (compatible; research-client)"})
        if r.status_code == 200:
            if "pdf" in r.headers.get("content-type", "") or url.lower().endswith(".pdf"):
                import pypdf
                txt = " ".join((p.extract_text() or "") for p in pypdf.PdfReader(io.BytesIO(r.content)).pages[:80])
            else:
                import html
                txt = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", r.text)))
    except Exception:
        txt = ""
    _pages[url] = em.norm_ws(txt)
    return _pages[url]


def verify(findings, corpus):
    out = []
    for f in findings:
        q = em.norm_ws(str(f["quote"])).strip('"\'. ')
        how = None
        if len(q) >= 20:
            how = "tool_text" if q in corpus else ("fetched_page" if q in page_text(f["url"]) else None)
        out.append({**f, "verified": how})
    return out


def domain(u):
    h = urlparse(u if "//" in u else "//" + u).hostname or ""
    return h.lower().removeprefix("www.")


def one(client, system, row):
    findings, corpus = research(client, row)
    checked = verify(findings, corpus)
    good = [f for f in checked if f["verified"]]
    clauses = []
    if good:
        doc = "\n\n".join(f"<source_{i}>\n{f['quote']}\n</source_{i}>" for i, f in enumerate(good))
        resp = client.messages.parse(
            model=MODEL, max_tokens=8000, system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
            messages=[{"role": "user", "content": f"Institution: {row['name']} ({row['category']}; filed under {row['home'] or 'the global layer'}).\n"
                       f"The passages below are verbatim excerpts from published sources about it.\n\n{doc}"}],
            output_format=em.Extraction)
        charge(resp.usage)
        if resp.parsed_output:
            nq = [em.norm_ws(f["quote"]) for f in good]
            for cl in resp.parsed_output.clauses:
                q = em.norm_ws(cl.quote).strip('"\'. ')
                src = next((good[i] for i, t in enumerate(nq) if q and q in t), None)
                if src:
                    clauses.append((cl, src))
    return checked, clauses


def targets(cur, ids=None):
    if ids:
        where, args = "p.canonical_id = any(%s)", (ids,)
    else:
        where, args = """p.is_capital_provider and (
              p.category in ('Bilateral Development Finance Institution', 'Multilateral Development Bank (MDB)',
                             'Credit Guarantor (non-DFI)', 'Apex / Wholesale Fund', 'State-Owned / Policy Bank')
              or p.canonical_id in (select canonical_id from run.match_result where stage = 'verdict' and rank <= 30))""", ()
    rows = cur.execute(f"""
        select p.canonical_id, p.name, p.category, p.home_market, p.website,
               (select count(*) from gaia.deal_history d where d.investor_id = p.canonical_id) as n_deals,
               (select count(*) from run.match_result r where r.canonical_id = p.canonical_id and r.stage = 'verdict' and r.rank <= 30) as n_top
        from gaia.provider p where {where}
        order by (p.category in ('Bilateral Development Finance Institution', 'Multilateral Development Bank (MDB)', 'Credit Guarantor (non-DFI)')) desc,
                 n_top desc, n_deals desc, p.in_focus_cohort desc, p.canonical_id""", args).fetchall()
    return [dict(zip(["cid", "name", "category", "home", "website", "n_deals", "n_top"], r)) for r in rows]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    ap.add_argument("--budget", type=float, default=45.0, help="stop starting new providers once this many USD are spent (list prices)")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--ids")
    ap.add_argument("--ids-file", help="a file with one canonical_id per line")
    ap.add_argument("--retry", action="store_true", help="research the given ids again even if the log already has them "
                    "(a new log line is appended; earlier clauses are kept)")
    a = ap.parse_args()
    if a.ids_file:
        a.ids = ",".join(l.strip() for l in open(a.ids_file) if l.strip())
    client = anthropic.Anthropic(max_retries=4, timeout=300)
    log_path = os.path.join(snapshot_dir(), "web_enrichment.jsonl")
    done = set()
    if os.path.exists(log_path):
        done = {json.loads(l)["canonical_id"] for l in open(log_path) if l.strip()}
    if a.retry:
        if not a.ids:
            sys.exit("--retry needs --ids or --ids-file")
        done -= set(a.ids.split(","))
    with local() as c:
        cur = c.cursor()
        terms = cur.execute("select term_id, kind from kb.vocab_term").fetchall()
        kind_of, instr = dict(terms), {t for t, k in terms if k == "instrument"}
        system = em.system_prompt(terms)
        todo = [r for r in targets(cur, a.ids.split(",") if a.ids else None) if r["cid"] not in done]
        if a.ids:                      # keep the caller's priority order
            pos = {x: i for i, x in enumerate(a.ids.split(","))}
            todo.sort(key=lambda r: pos.get(r["cid"], 1e9))
        if a.limit:
            todo = todo[:a.limit]
        print(f"{len(todo)} providers to research with {MODEL}; budget ${a.budget}", flush=True)
        n_clauses = n_prov = 0
        with ThreadPoolExecutor(a.workers) as ex, open(log_path, "a") as log:
            it = iter(todo)
            futs = {}
            def submit():
                if spent["usd"] >= a.budget:
                    return
                r = next(it, None)
                if r:
                    futs[ex.submit(one, client, system, r)] = r
            for _ in range(a.workers):
                submit()
            while futs:
                f = next(as_completed(futs))
                r = futs.pop(f)
                submit()
                try:
                    checked, clauses = f.result()
                except Exception as e:
                    print(f"  failed {r['cid']} {r['name'][:40]}: {type(e).__name__}: {str(e)[:150]}", flush=True)
                    continue
                kept = 0
                seen, found = set(), set()
                for cl, src in clauses:
                    vt, slot = cl.value_term, cl.slot if cl.slot in instr else None
                    vmin = vmax = vtext = None
                    if cl.field in ("geography", "sector", "instrument", "currency"):
                        if kind_of.get(vt) != cl.field:
                            continue
                    elif cl.field in ("ticket_usd", "tenor_years"):
                        vt, vmin, vmax = None, cl.value_min, cl.value_max
                        if (vmin is None and vmax is None) or (vmin is not None and vmax is not None and vmin > vmax):
                            continue
                    else:
                        vt, vtext = None, cl.value_text or cl.quote
                    key = (cl.field, cl.polarity, vt, vmin, vmax, vtext, slot)
                    if key in seen:
                        continue
                    seen.add(key)
                    own = bool(r["website"]) and domain(src["url"]) and (domain(src["url"]) == domain(r["website"])
                                                                           or domain(src["url"]).endswith("." + domain(r["website"])))
                    kind = "stated_mandate" if own else "desk_research"
                    yr = cl.year or (src.get("year") if isinstance(src.get("year"), int) else None)
                    cur.execute("""insert into kb.mandate_clause (canonical_id, field, polarity, value_term, value_min, value_max, value_text,
                                   slot, state, as_of, captured_at, confidence, source_kind, evidence_quote, evidence_url, extractor)
                                   values (%s,%s,%s,%s,%s,%s,%s,%s,'observed',%s,now(),%s,%s,%s,%s,%s)""",
                                (r["cid"], cl.field, cl.polarity, vt, vmin, vmax, vtext, slot,
                                 f"{yr}-01-01" if yr and 1990 <= yr <= 2026 else None,
                                 "high" if own else "medium", kind, cl.quote, src["url"], EXTRACTOR))
                    kept += 1; found.add(cl.field)
                rec = {"canonical_id": r["cid"], "findings": checked, "clauses_kept": kept}
                row = llm_clauses_io.web_attempt_row(dict(rec, by=None, ran_at=None))
                cur.execute("insert into kb.extraction_log (canonical_id, extractor, n_findings, n_kept, n_rejected, fields_found, note) "
                            "values (%s,%s,%s,%s,%s,%s,%s)", row[:5] + (sorted(found), row[5]))
                c.commit()
                n_clauses += kept; n_prov += 1
                log.write(json.dumps({"canonical_id": r["cid"], "name": r["name"], "findings": checked, "clauses_kept": kept,
                                      "by": "api-retry" if a.retry else "api",
                                      "ran_at": time.strftime("%Y-%m-%dT%H:%M:%S")}) + "\n"); log.flush()
                if n_prov % 10 == 0:
                    print(f"  {n_prov} providers, {n_clauses} clauses, ${spent['usd']:.2f} ({spent['searches']} searches)", flush=True)
        import build_clauses
        build_clauses.apply_priors(cur)
    print(f"done: {n_prov} providers, {n_clauses} clauses kept; tokens in {spent['in']:,} out {spent['out']:,}, "
          f"{spent['searches']} searches, about ${spent['usd']:.2f} at list prices")


def import_subagent(folder):
    """Load clauses researched by Claude Code subagents (used when the API key has no credit). Each *.jsonl line is
    {"canonical_id", "clauses": [{field, polarity, value_term, value_min, value_max, value_text, slot, year, quote, url}]}.
    A clause is kept only if its quote is found verbatim on the page at its url, which this function fetches itself."""
    import glob
    ext = "llm:claude-sonnet-5-5:web-subagent"
    log_path = os.path.join(snapshot_dir(), "web_enrichment.jsonl")
    done = {json.loads(l)["canonical_id"] for l in open(log_path) if l.strip()}
    n_prov = n_kept = n_seen = 0
    with local() as c, open(log_path, "a") as log:
        cur = c.cursor()
        terms = cur.execute("select term_id, kind from kb.vocab_term").fetchall()
        kind_of, instr = dict(terms), {t for t, k in terms if k == "instrument"}
        site = dict(cur.execute("select canonical_id, website from gaia.provider").fetchall())
        name = dict(cur.execute("select canonical_id, name from gaia.provider").fetchall())
        for path in sorted(glob.glob(os.path.join(folder, "*.jsonl"))):
            for line in open(path):
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                cid = rec.get("canonical_id")
                if cid not in name or cid in done:
                    continue
                done.add(cid)
                kept, seen, checked = 0, set(), []
                for cl in rec.get("clauses") or []:
                    try:
                        cl = em.Clause(**{k: cl.get(k) for k in em.Clause.model_fields}), cl.get("url") or ""
                    except Exception:
                        continue
                    cl, url = cl
                    n_seen += 1
                    q = em.norm_ws(cl.quote).strip('"\'. ')
                    ok = len(q) >= 20 and url.startswith("http") and q in page_text(url)
                    checked.append({"url": url, "quote": cl.quote, "verified": "fetched_page" if ok else None})
                    if not ok:
                        continue
                    vt, slot = cl.value_term, cl.slot if cl.slot in instr else None
                    vmin = vmax = vtext = None
                    if cl.field in ("geography", "sector", "instrument", "currency"):
                        if kind_of.get(vt) != cl.field:
                            continue
                    elif cl.field in ("ticket_usd", "tenor_years"):
                        vt, vmin, vmax = None, cl.value_min, cl.value_max
                        if (vmin is None and vmax is None) or (vmin is not None and vmax is not None and vmin > vmax):
                            continue
                    else:
                        vt, vtext = None, cl.value_text or cl.quote
                    key = (cl.field, cl.polarity, vt, vmin, vmax, vtext, slot)
                    if key in seen:
                        continue
                    seen.add(key)
                    w = site.get(cid)
                    own = bool(w) and domain(url) and (domain(url) == domain(w) or domain(url).endswith("." + domain(w)))
                    cur.execute("""insert into kb.mandate_clause (canonical_id, field, polarity, value_term, value_min, value_max, value_text,
                                   slot, state, as_of, captured_at, confidence, source_kind, evidence_quote, evidence_url, extractor)
                                   values (%s,%s,%s,%s,%s,%s,%s,%s,'observed',%s,now(),%s,%s,%s,%s,%s)""",
                                (cid, cl.field, cl.polarity, vt, vmin, vmax, vtext, slot,
                                 f"{cl.year}-01-01" if cl.year and 1990 <= cl.year <= 2026 else None,
                                 "high" if own else "medium", "stated_mandate" if own else "desk_research", cl.quote, url, ext))
                    kept += 1
                c.commit()
                n_prov += 1; n_kept += kept
                log.write(json.dumps({"canonical_id": cid, "name": name[cid], "findings": checked, "clauses_kept": kept, "by": "subagent",
                                      "ran_at": time.strftime("%Y-%m-%dT%H:%M:%S")}) + "\n"); log.flush()
        import build_clauses
        build_clauses.apply_priors(cur)
    print(f"subagent import: {n_prov} providers, {n_seen} clauses offered, {n_kept} kept after the quote check")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--import-subagent":
        import_subagent(sys.argv[2])
    else:
        main()
