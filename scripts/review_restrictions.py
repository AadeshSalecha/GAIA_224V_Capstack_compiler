"""Human review of the restrictions the solver can check.

  make                      write data/private/restriction_review.xlsx: one row per restriction with what the system
                            believes, the quote, the source and a 'verdict' dropdown (right / wrong / partly / unsure)
  apply --by <initials>     read the sheet back: 'right' marks the clause validated, 'wrong' quarantines it (it stops
                            counting), 'partly' and 'unsure' change nothing. Decisions are kept in
                            data/curation/restriction_decisions.csv (no quotes) so a rebuild re-applies them.
  apply --by <name> --sheet <file> --no-validate
                            the same for a review that was not done by a person (an audit agent): 'wrong' still
                            quarantines, but 'right' is only recorded, because a restriction may eliminate providers
                            only after a person has validated it
  reapply                   re-apply the saved 'wrong' decisions (build_all.sh runs this; validations.py handles 'right')
The sheet is under data/private because some quotes come from interviews.
"""
import argparse, csv, os, sys
from common import local, ROOT
import validations

SHEET = os.path.join(ROOT, "data", "private", "restriction_review.xlsx")
DECISIONS = os.path.join(ROOT, "data", "curation", "restriction_decisions.csv")
KEY = validations.KEY
SOURCE = {"stated_mandate": "its own website or documents", "regulatory_rule": "a regulator's rule", "observed_deal": "past deals",
          "interview": "an interview", "pitchbook": "its marketing material", "desk_research": "third-party web research",
          "gaia_field": "a GAIA column", "model_tag": "a model tag"}
INSTR = {"instr:guarantee": "guarantees", "instr:senior_debt": "senior debt", "instr:debt": "debt", "instr:equity": "equity",
         "instr:subordinated_debt": "subordinated debt", "instr:fund_equity": "fund investments", "instr:grant_ta": "grants"}


def money(x):
    x = float(x)
    return f"${x / 1e6:g}M" if x >= 1e6 else f"${x / 1e3:g}k"


def belief(r):
    f, pol, label, lo, hi, slot = r["field"], r["polarity"], r["label"], r["value_min"], r["value_max"], r["slot"]
    scope = f" (for {INSTR.get(slot, slot)})" if slot else ""
    if f in ("ticket_usd", "tenor_years"):
        fmt = money if f == "ticket_usd" else (lambda v: f"{float(v):g} years")
        what = "Ticket size" if f == "ticket_usd" else "Tenor"
        rng = f"between {fmt(lo)} and {fmt(hi)}" if lo is not None and hi is not None else f"at most {fmt(hi)}" if hi is not None else f"at least {fmt(lo)}"
        return f"{what} must be {rng}{scope}. A deal outside this is rejected."
    noun = {"geography": "in", "instrument": "using", "sector": "in the sector", "currency": "in"}[f]
    if pol == "only":
        return f"Only does deals {noun} {label}{scope}. Anything else is rejected."
    return f"Never does deals {noun} {label}{scope}."


def rows(conn):
    cur = conn.execute(f"""select c.clause_id, p.name, p.category, {', '.join('c.' + k for k in KEY)}, v.label, c.source_kind, c.confidence,
                                  c.as_of, c.evidence_quote, c.evidence_url, c.validated_by, c.state
                           from kb.mandate_clause c join gaia.provider p using (canonical_id)
                           left join kb.vocab_term v on v.term_id = c.value_term
                           where c.superseded_by is null and c.polarity in ('only', 'excludes') and c.state in ('observed', 'quarantined')
                             and c.field <> 'exclusion' and (c.value_term is not null or c.value_min is not null or c.value_max is not null)
                           order by p.name, c.field, c.value_min nulls first, c.value_max""")
    cols = [d.name for d in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def earlier():
    """Saved decisions, keyed by what the clause says."""
    if not os.path.exists(DECISIONS):
        return {}
    return {tuple(r[k] for k in KEY): r for r in csv.DictReader(open(DECISIONS))}


def make():
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    with local() as c:
        rs = rows(c)
    wb = Workbook(); ws = wb.active; ws.title = "Restrictions"
    head = ["clause_id", "Provider", "Type", "What the system believes", "Quote it is based on", "Source", "Link", "As of",
            "Your verdict", "If wrong or partly: what is true", "Other limits recorded for this provider on the same field", "Earlier review (not yet a person's validation)"]
    ws.append(head)
    prev = earlier()
    for r in rs:
        same = [belief(x) for x in rs if x["canonical_id"] == r["canonical_id"] and x["field"] == r["field"] and x["clause_id"] != r["clause_id"]]
        done = "right" if r["validated_by"] else "wrong" if r["state"] == "quarantined" else ""
        d = prev.get(tuple("" if r[k] is None else str(r[k]) for k in KEY))
        before = f"{d['reviewed_by']}: {d['verdict']}. {d['note']}".strip() if d and not (done and d["verdict"] == done and not d["note"]) else ""
        ws.append([r["clause_id"], r["name"], r["category"], belief(r), r["evidence_quote"],
                   f"{SOURCE.get(r['source_kind'], r['source_kind'])} ({r['confidence']} confidence)", r["evidence_url"],
                   str(r["as_of"] or ""), done, "", " | ".join(same), before])
        if r["evidence_url"]:
            cell = ws.cell(row=ws.max_row, column=7); cell.hyperlink = r["evidence_url"]; cell.font = Font(color="0563C1", underline="single")
    dv = DataValidation(type="list", formula1='"right,wrong,partly,unsure"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(f"I2:I{ws.max_row}")
    for col, w in zip("ABCDEFGHIJKL", (9, 30, 22, 44, 60, 26, 30, 11, 13, 40, 44, 60)):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for cell in ws[1]:
        cell.font = Font(bold=True); cell.fill = PatternFill("solid", fgColor="DDEBF7")
    for r_ in range(2, ws.max_row + 1):
        ws.cell(row=r_, column=9).fill = PatternFill("solid", fgColor="FFF2CC")
    ws.freeze_panes = "C2"
    guide = wb.create_sheet("How to review")
    for line in ["Each row is one hard limit the system believes a capital provider has. If you mark it 'right', the system may reject deals because of it.",
                 "", "right   = the provider really has this limit, as an institution-wide rule (for the instrument shown, if one is shown).",
                 "wrong   = it does not have this limit, or the quote is about something else (one product, one programme, one past deal, a different entity).",
                 "partly  = there is a limit but the value or scope is off. Write what is true in the next column. Nothing changes until it is corrected.",
                 "unsure  = you cannot tell from the quote and link. Nothing changes.",
                 "", "Common traps: a cap for one product or window read as a cap for the whole institution; a per-borrower limit read as a per-deal limit;",
                 "a typical range read as a hard rule; a limit that applies only to one country programme.",
                 "The last column shows other limits recorded for the same provider and field. Several limits are treated as alternatives: a deal only has to fit one.",
                 "", "When done, save the file and run:  .venv/bin/python scripts/review_restrictions.py apply --by <your initials>"]:
        guide.append([line])
    guide.column_dimensions["A"].width = 140
    wb.save(SHEET)
    print(f"{len(rs)} restrictions written to {SHEET}")


def apply(by, sheet=SHEET, validate=True):
    from openpyxl import load_workbook
    ws = load_workbook(sheet)["Restrictions"]
    counts, decisions = {}, []
    with local() as c:
        for row in ws.iter_rows(min_row=2, values_only=True):
            cid, verdict, note = row[0], (row[8] or "").strip().lower(), row[9] or ""
            if not verdict:
                continue
            counts[verdict] = counts.get(verdict, 0) + 1
            key = c.execute(f"select {', '.join(KEY)} from kb.mandate_clause where clause_id = %s", (cid,)).fetchone()
            if key is None:
                continue
            decisions.append(list(key) + [verdict, by, note])
            if verdict == "right" and validate:
                c.execute("update kb.mandate_clause set state = 'observed', validated_by = %s, validated_at = coalesce(validated_at, now()) where clause_id = %s",
                          ("human:" + by, cid))
            elif verdict == "wrong":
                c.execute("update kb.mandate_clause set state = 'quarantined', validated_by = null, validated_at = null where clause_id = %s", (cid,))
        validations.save(c)
    new = {tuple("" if v is None else str(v) for v in d[:len(KEY)]) for d in decisions}
    kept = [[r[k] for k in KEY] + [r["verdict"], r["reviewed_by"], r["note"]] for r in earlier().values()
            if tuple(r[k] for k in KEY) not in new]
    with open(DECISIONS, "w", newline="") as f:
        w = csv.writer(f); w.writerow(KEY + ["verdict", "reviewed_by", "note"]); w.writerows(kept + decisions)
    n = sum(counts.values())
    print(f"reviewed {n}: {counts}")
    if counts.get("right", 0) + counts.get("wrong", 0):
        print(f"precision of extracted restrictions (right / (right + wrong)): {counts.get('right', 0)} / {counts.get('right', 0) + counts.get('wrong', 0)}")
    print("Restart the web app to use them. 'partly' rows are listed in", DECISIONS, "for correction.")


def reapply():
    if not os.path.exists(DECISIONS):
        return
    n = 0
    with local() as c:
        idmap = dict(c.execute("select source_canonical_id,canonical_id from gaia.provider_id_map").fetchall())
        for r in csv.DictReader(open(DECISIONS)):
            if r["verdict"] != "wrong":
                continue
            r["canonical_id"] = idmap.get(r["canonical_id"],r["canonical_id"])
            cond = " and ".join(f"{k} is not distinct from %s" for k in KEY)
            n += c.execute(f"update kb.mandate_clause set state = 'quarantined' where {cond} and superseded_by is null",
                           [r[k] if r[k] != "" else None for k in KEY]).rowcount
    print("restrictions quarantined after review:", n)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["make", "apply", "reapply"]); ap.add_argument("--by")
    ap.add_argument("--sheet"); ap.add_argument("--no-validate", action="store_true")
    a = ap.parse_args()
    if a.cmd == "make":
        make()
    elif a.cmd == "apply":
        if not a.by:
            sys.exit("give your initials: --by XY")
        apply(a.by, a.sheet or SHEET, not a.no_validate)
    else:
        reapply()
