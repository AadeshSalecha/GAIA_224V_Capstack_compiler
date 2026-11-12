"""Intake: turn a pasted deal brief into typed deal facts. The model only translates; it never guesses.

Every fact must carry a verbatim span of the brief. A fact whose span is not found in the brief is dropped,
which leaves that field unresolved.
"""
import os, re
from typing import Optional
import anthropic
from pydantic import BaseModel

MODEL = os.environ.get("INTAKE_MODEL", "claude-opus-5-5")


class SectorFact(BaseModel):
    term: str
    quote: str


class Slot(BaseModel):
    instrument: str                      # an instrument term
    amount_usd_min: Optional[float] = None
    amount_usd_max: Optional[float] = None
    amount_quote: Optional[str] = None
    tenor_years_min: Optional[float] = None
    tenor_years_max: Optional[float] = None
    tenor_quote: Optional[str] = None
    currency: Optional[str] = None       # a currency term
    currency_quote: Optional[str] = None
    quote: str                           # span that names this slot


class DealIntake(BaseModel):
    name: str
    country: Optional[str] = None        # a geography term
    country_quote: Optional[str] = None
    sectors: list[SectorFact]
    slots: list[Slot]


def system_prompt(vocab):
    lines = [f"- {k}: {', '.join(vocab.terms(k))}" for k in ("geography", "sector", "instrument", "currency")]
    return f"""You translate a deal brief written by an investment analyst into a fixed schema for a matching system. The deal is a climate-asset financing (for example an electric two-wheeler leasing company or a rooftop solar portfolio) that needs capital providers for each slot of its capital stack.

Fill only what the brief states. If the brief does not state something, leave it null or leave the list empty. Never guess, infer from typical deals, or fill a default.

- name: a short name for the deal, taken from the brief.
- country: the geography term for the country where the assets or the borrower operate.
- sectors: the climate-asset sector terms the deal's assets fall under, most specific first. One entry per distinct asset type.
- slots: one entry per piece of the capital stack the brief says it is raising or needs (for example senior debt, mezzanine, equity, a guarantee, a grant). For each: the instrument term; the amount in US dollars (min and max equal when one figure is given; convert only if the brief gives USD or an explicit exchange rate); the tenor in years; the currency term if the brief says what currency that slot is in.
- Every *_quote and quote field is a verbatim span copied exactly from the brief that states that fact. A fact without a span will be discarded.

Use exactly these terms:
{chr(10).join(lines)}

Instrument guide: a mezzanine or subordinated tranche is instr:subordinated_debt; use instr:debt only when the brief does not say whether debt is senior or subordinated; a credit guarantee, first-loss cover or risk-sharing facility is instr:guarantee; a grant or technical assistance is instr:grant_ta; an LP commitment to a fund is instr:fund_equity. Currency: use ccy:local or ccy:hard when the brief says "local currency" or "hard currency" without naming one."""


def _norm(s):
    s = (s or "").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


def parse_brief(brief, vocab, client=None):
    """Return (name, facts, dropped). facts are dicts ready for run.deal_fact."""
    client = client or anthropic.Anthropic()
    resp = client.messages.parse(model=MODEL, max_tokens=16000, system=system_prompt(vocab),
                                 messages=[{"role": "user", "content": brief}], output_format=DealIntake)
    if resp.stop_reason == "refusal" or resp.parsed_output is None:
        raise RuntimeError(f"intake model returned no parsed output (stop_reason={resp.stop_reason})")
    return facts_from_intake(resp.parsed_output, brief, vocab) + (resp.usage,)


def facts_from_intake(d, brief, vocab):
    nb = _norm(brief)
    facts, dropped = [], []
    def ok(quote):
        q = _norm(quote).strip('"\'. ')
        return bool(q) and q in nb
    def add(field, slot=None, term=None, lo=None, hi=None, quote=None, kind=None):
        if term is not None and vocab.kind.get(term) != kind:
            dropped.append(f"{field}: '{term}' is not a {kind} term"); return False
        if not ok(quote):
            dropped.append(f"{field}: span not found in the brief ({(quote or '')[:60]!r})"); return False
        facts.append({"slot": slot, "field": field, "value_term": term, "value_min": lo, "value_max": hi,
                      "state": "observed", "evidence_quote": quote})
        return True
    if d.country:
        add("geography", term=d.country, quote=d.country_quote, kind="geography")
    for s in d.sectors:
        add("sector", term=s.term, quote=s.quote, kind="sector")
    for s in d.slots:
        if vocab.kind.get(s.instrument) != "instrument" or not ok(s.quote):
            dropped.append(f"slot {s.instrument}: not an instrument term, or its span is not in the brief")
            continue
        facts.append({"slot": s.instrument, "field": "instrument", "value_term": s.instrument, "value_min": None,
                      "value_max": None, "state": "observed", "evidence_quote": s.quote})
        if s.amount_usd_min is not None or s.amount_usd_max is not None:
            lo = s.amount_usd_min if s.amount_usd_min is not None else s.amount_usd_max
            hi = s.amount_usd_max if s.amount_usd_max is not None else s.amount_usd_min
            add("ticket_usd", slot=s.instrument, lo=lo, hi=hi, quote=s.amount_quote)
        if s.tenor_years_min is not None or s.tenor_years_max is not None:
            lo = s.tenor_years_min if s.tenor_years_min is not None else s.tenor_years_max
            hi = s.tenor_years_max if s.tenor_years_max is not None else s.tenor_years_min
            add("tenor_years", slot=s.instrument, lo=lo, hi=hi, quote=s.tenor_quote)
        if s.currency:
            add("currency", slot=s.instrument, term=s.currency, quote=s.currency_quote, kind="currency")
    return d.name, facts, dropped
