"""LLM extraction of mandate clauses from GAIA text, for the focus cohort. See docs/04_mandate_layer.md, step 5.

Every clause must carry a verbatim quote; a clause whose quote is not found in the source text is rejected.
Extracted clauses have validated_at null, so none of them can eliminate a provider until a human validates them.

Usage: .venv/bin/python scripts/extract_mandates.py [--limit N] [--workers 8] [--redo]
Model: env EXTRACT_MODEL (default claude-sonnet-5-5, the bulk-extraction model for this project).
"""
import argparse, os, re, sys, json
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Literal, Optional
import anthropic
from pydantic import BaseModel
from common import local
import build_clauses

MODEL = os.environ.get("EXTRACT_MODEL", "claude-sonnet-5-5")
EXTRACTOR = f"llm:{MODEL}"
SECTIONS = ["description", "mandate_text", "preference_notes", "track_record", "research_summary", "dossier"]
# text that came from cited web research is desk_research; plain GAIA columns are gaia_field
KIND = {"research_summary": "desk_research", "dossier": "desk_research"}


class Clause(BaseModel):
    field: Literal["geography", "sector", "instrument", "currency", "ticket_usd", "tenor_years", "exclusion"]
    polarity: Literal["allows", "only", "excludes"]
    value_term: Optional[str] = None
    value_min: Optional[float] = None
    value_max: Optional[float] = None
    value_text: Optional[str] = None
    slot: Optional[str] = None
    year: Optional[int] = None
    quote: str


class Extraction(BaseModel):
    clauses: list[Clause]


def system_prompt(terms):
    by_kind = {}
    for t, kind in terms:
        by_kind.setdefault(kind, []).append(t)
    vocab = "\n".join(f"- {k}: {', '.join(sorted(v))}" for k, v in sorted(by_kind.items()))
    return f"""You extract a capital provider's investment mandate from short research texts, as typed clauses for a matching database used by a climate-assets fund manager. The texts describe one institution (a bank, fund, insurer, development finance institution, guarantor or similar).

Extract only facts about what THIS institution finances or will not finance. Each clause is one condition:

- field: geography | sector | instrument | currency | ticket_usd | tenor_years | exclusion
- polarity:
  - allows: the institution has done this or says it can (past deals and products count). This is the default.
  - only: an explicit restriction to a set or range ("invests exclusively in ASEAN+3", "tickets of USD 5-20 million only", "minimum ticket USD 10 million").
  - excludes: an explicit refusal ("does not finance coal", "no equity").
  Use only/excludes solely when the text states a limit in words. Never infer a limit from silence or from a list of examples.
- value_term: for geography, sector, instrument and currency, exactly one term from the vocabulary below. If no term fits, skip the clause (do not invent terms). Choose the most specific term the text supports.
- value_min / value_max: for ticket_usd (US dollars, e.g. 5000000) and tenor_years (years). Convert to USD only when the text gives the amount in USD; otherwise skip the clause. Either bound may be null. A single deal size is not a ticket range: skip it.
- value_text: required for field = exclusion (a short plain statement); otherwise null.
- slot: an instrument term, when a ticket, tenor or currency statement applies to one instrument only; otherwise null.
- year: the year the fact was true or stated, if the text gives one; otherwise null.
- quote: a verbatim span copied exactly from the text (at most 40 words) that states the fact. Copy characters exactly; do not paraphrase, join separate passages or add ellipses.

Vocabulary:
{vocab}

Sector terms cover climate assets only (distributed and utility power, electric mobility, asset finance for vehicles, appliances and equipment, clean cooking, green buildings, agriculture). Ignore other sectors. `sector:cap_*` terms mean the institution finances that asset class in general (for example motorcycle loans), whether or not the assets are electric.
Instrument guide: loans, credit lines, bonds bought, on-lending and project finance are instr:senior_debt unless called subordinated or mezzanine (instr:subordinated_debt); use instr:debt when seniority is unclear; LP commitments to funds are instr:fund_equity; guarantees, risk-sharing and first-loss cover are instr:guarantee; grants and technical assistance are instr:grant_ta.
A borrower receiving a loan or a guarantee is not providing that instrument: record only what the institution itself provides.

Return an empty list when the text states no usable mandate fact. Quality over quantity: at most about 15 clauses, no duplicates."""


def norm_ws(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


def build_text(row):
    parts = {s: row[s] for s in SECTIONS if row.get(s)}
    doc = "\n\n".join(f"<{s}>\n{t}\n</{s}>" for s, t in parts.items())
    return parts, doc


def extract_one(client, system, row):
    parts, doc = build_text(row)
    resp = client.messages.parse(
        model=MODEL, max_tokens=8000,
        system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content":
                   f"Institution: {row['name']} ({row['category']}; GAIA files it under {row['home'] or 'the global layer'}).\n\n{doc}"}],
        output_format=Extraction,
    )
    if resp.stop_reason == "refusal" or resp.parsed_output is None:
        return row["cid"], [], [], resp.usage, "refusal_or_unparsed"
    normed = {s: norm_ws(t) for s, t in parts.items()}
    good, bad = [], []
    for cl in resp.parsed_output.clauses:
        q = norm_ws(cl.quote).strip('"\'. ')
        section = next((s for s, t in normed.items() if q and q in t), None)
        (good if section else bad).append((cl, section))
    return row["cid"], good, bad, resp.usage, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--redo", action="store_true", help="re-extract providers that already have LLM clauses")
    a = ap.parse_args()
    client = anthropic.Anthropic(max_retries=5)
    with local() as c:
        cur = c.cursor()
        terms = cur.execute("select term_id, kind from kb.vocab_term").fetchall()
        termset = {t for t, _ in terms}
        instr = {t for t, k in terms if k == "instrument"}
        kind_of = dict(terms)
        system = system_prompt(terms)
        cur.execute("create table if not exists kb.extraction_log (canonical_id text primary key, extractor text, "
                    "n_kept int, n_rejected int, input_tokens int, output_tokens int, note text, ran_at timestamptz default now())")
        if a.redo:
            cur.execute("delete from kb.mandate_clause where extractor = %s", (EXTRACTOR,))
            cur.execute("delete from kb.extraction_log where extractor = %s", (EXTRACTOR,))
        rows = cur.execute("""
            select p.canonical_id, p.name, p.category, p.home_market, p.description, p.mandate_text, p.preference_notes,
                   p.track_record, p.research_summary,
                   (select string_agg(concat_ws(E'\n', d.summary, d.writeup, d.funding_gap_evidence), E'\n\n')
                      from gaia.dossier d where d.canonical_id = p.canonical_id) as dossier
            from gaia.provider p
            where p.in_focus_cohort and p.is_capital_provider
              and not exists (select 1 from kb.extraction_log l where l.canonical_id = p.canonical_id and l.extractor = %s)
            order by p.canonical_id""", (EXTRACTOR,)).fetchall()
        cols = ["cid", "name", "category", "home"] + SECTIONS
        todo = [dict(zip(cols, r)) for r in rows]
        todo = [r for r in todo if any(r[s] for s in SECTIONS)]
        if a.limit:
            todo = todo[:a.limit]
        print(f"{len(todo)} providers to extract with {MODEL}")
        taken_at = cur.execute("select taken_at from gaia.snapshot order by snapshot_id desc limit 1").fetchone()[0]
        tot_in = tot_out = kept = rejected = 0
        with ThreadPoolExecutor(a.workers) as ex:
            futs = {ex.submit(extract_one, client, system, r): r for r in todo}
            for i, f in enumerate(as_completed(futs), 1):
                r = futs[f]
                try:
                    cid, good, bad, usage, note = f.result()
                except Exception as e:           # log and move on; the provider stays un-extracted
                    print(f"  failed {r['cid']}: {type(e).__name__}: {str(e)[:120]}")
                    continue
                n_ok = 0
                for cl, section in good:
                    vt, slot = cl.value_term, cl.slot if cl.slot in instr else None
                    if cl.field in ("geography", "sector", "instrument", "currency"):
                        want = {"geography": "geography", "sector": "sector", "instrument": "instrument", "currency": "currency"}[cl.field]
                        if vt not in termset or kind_of[vt] != want:
                            bad.append((cl, "bad_term")); continue
                        vmin = vmax = None; vtext = None
                    elif cl.field in ("ticket_usd", "tenor_years"):
                        vt, vtext, vmin, vmax = None, None, cl.value_min, cl.value_max
                        if vmin is None and vmax is None:
                            bad.append((cl, "no_range")); continue
                        if vmin is not None and vmax is not None and vmin > vmax:
                            bad.append((cl, "min>max")); continue
                    else:
                        vt, vmin, vmax, vtext = None, None, None, cl.value_text or cl.quote
                    kind = KIND.get(section, "gaia_field")
                    cur.execute("""insert into kb.mandate_clause (canonical_id, field, polarity, value_term, value_min, value_max,
                                   value_text, slot, state, as_of, captured_at, confidence, source_kind, evidence_quote, extractor)
                                   values (%s,%s,%s,%s,%s,%s,%s,%s,'observed',%s,%s,%s,%s,%s,%s)""",
                                (cid, cl.field, cl.polarity, vt, vmin, vmax, vtext, slot,
                                 f"{cl.year}-01-01" if cl.year and 1990 <= cl.year <= 2026 else None, taken_at,
                                 "medium" if kind == "desk_research" else "low", kind, cl.quote, EXTRACTOR))
                    n_ok += 1
                cur.execute("insert into kb.extraction_log (canonical_id, extractor, n_kept, n_rejected, input_tokens, output_tokens, note) "
                            "values (%s,%s,%s,%s,%s,%s,%s) on conflict (canonical_id) do update set n_kept = excluded.n_kept, "
                            "n_rejected = excluded.n_rejected, extractor = excluded.extractor, note = excluded.note, ran_at = now()",
                            (cid, EXTRACTOR, n_ok, len(bad), usage.input_tokens + (usage.cache_read_input_tokens or 0)
                             + (usage.cache_creation_input_tokens or 0), usage.output_tokens, note))
                c.commit()
                kept += n_ok; rejected += len(bad)
                tot_in += usage.input_tokens + (usage.cache_read_input_tokens or 0) + (usage.cache_creation_input_tokens or 0)
                tot_out += usage.output_tokens
                if i % 50 == 0 or i == len(todo):
                    print(f"  {i}/{len(todo)} done; clauses kept {kept}, rejected {rejected}; tokens in {tot_in}, out {tot_out}", flush=True)
        build_clauses.apply_priors(cur)
        c.commit()


if __name__ == "__main__":
    main()
