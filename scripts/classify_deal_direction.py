"""Decide, for each GAIA dossier transaction, which party provided the capital.

The dossier transaction file names the dossier's subject in `investor_name` even when the subject was the borrower
(for example "HDBank | FMO | lender | green bond" is FMO lending to HDBank). An LLM reads each row and answers:
  subject       the subject (investor_name) provided the capital        -> keep the row as it is
  counterparty  the counterparty provided the capital to the subject    -> swap the two parties
  none          not a financing between the two (a partnership, internal funding, an unnamed or generic counterparty,
                or the direction cannot be told)                         -> leave the row out of the deal history
Writes data/curation/deal_direction.csv, which scripts/load_deals.py applies. Costs about USD 2. Resumable.
Run: .venv/bin/python scripts/classify_deal_direction.py [snapshot_date]
"""
import csv, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from typing import Literal
import pandas as pd
import anthropic
from pydantic import BaseModel
from common import ROOT, local, snapshot_dir

SNAP = snapshot_dir(sys.argv[1] if len(sys.argv) > 1 else None)
OUT = os.path.join(ROOT, "data", "curation", "deal_direction.csv")
MODEL = os.environ.get("DIRECTION_MODEL", "claude-sonnet-5-5")
SYS = """Each row is a transaction record from a research dossier about one institution (the SUBJECT). The other party is the COUNTERPARTY. The `role` and `instrument` columns were written loosely: `role` sometimes describes what the subject did and sometimes what the counterparty did. Using the names, the institution types, the instrument text, the amount and what you know about these institutions, decide who provided the capital (lent, invested equity, gave a guarantee or a grant):
- "subject": the subject provided capital to the counterparty, or for the named project.
- "counterparty": the counterparty provided capital to the subject (the subject was the borrower, investee, guaranteed party or grantee).
- "none": this is not a financing between these two (a commercial partnership, a parent funding its own unit, co-lenders in the same deal where neither funds the other, an arranger mandate without funding), or the counterparty is unnamed / generic / "not verified", or you cannot tell the direction.
A development finance institution, development bank, guarantor or fund facing a commercial bank, leasing company, microfinance institution or operating company is almost always the provider. Co-lenders: if the row says the subject lent to a project alongside the counterparty, answer "subject" only if the project is clearly the recipient; otherwise "none". Give one row of output per input row, with the same key, and a reason of at most 15 words."""


class Row(BaseModel):
    key: str
    provider: Literal["subject", "counterparty", "none"]
    reason: str


class Rows(BaseModel):
    rows: list[Row]


def main():
    t = pd.read_csv(os.path.join(SNAP, "transactions.csv"), dtype=str, keep_default_na=False)
    with local() as c:
        cat = dict(c.execute("select m.source_canonical_id, p.category from gaia.provider_id_map m join gaia.provider p using (canonical_id)").fetchall())
    done = {r["txn_key"]: r for r in csv.DictReader(open(OUT))} if os.path.exists(OUT) else {}
    todo = [r for r in t.itertuples() if r.txn_key not in done]
    client = anthropic.Anthropic()
    def batch(rows):
        items = [{"key": r.txn_key, "subject": r.investor_name, "subject_type": cat.get(r.investor_canonical_id, "unknown"),
                  "counterparty": r.counterparty_name, "counterparty_type": cat.get(r.counterparty_canonical_id, "unknown"),
                  "role": r.role, "instrument": r.instrument, "amount": r.amount, "country": r.country, "year": r.deal_year} for r in rows]
        for _ in range(3):
            try:
                res = client.messages.parse(model=MODEL, max_tokens=8000, system=SYS, output_format=Rows,
                                            messages=[{"role": "user", "content": json.dumps(items, indent=0)}])
                got = {x.key: x for x in res.parsed_output.rows}
                if all(i["key"] in got for i in items):
                    return [(k, got[k].provider, got[k].reason) for k in (i["key"] for i in items)]
            except Exception as e:
                print("retry:", type(e).__name__, e)
        return []
    chunks = [todo[i:i + 20] for i in range(0, len(todo), 20)]
    with ThreadPoolExecutor(6) as ex:
        for res in ex.map(batch, chunks):
            for k, p, why in res:
                done[k] = {"txn_key": k, "provider": p, "reason": why}
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, ["txn_key", "provider", "reason"]); w.writeheader()
        for k in t.txn_key:
            if k in done:
                w.writerow({x: done[k][x] for x in ("txn_key", "provider", "reason")})
    vc = pd.Series([done[k]["provider"] for k in t.txn_key if k in done]).value_counts()
    print(f"classified {len(done)} of {len(t)}:", vc.to_dict())


if __name__ == "__main__":
    main()
