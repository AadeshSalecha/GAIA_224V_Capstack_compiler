"""Explain: turn the solver trace into a short rationale. The template version adds nothing that is not in
the trace; the optional LLM version may only rephrase the trace and its quotes."""
import json, os
import anthropic
from pydantic import BaseModel
from .verdict import FIELD_LABEL

MODEL = os.environ.get("EXPLAIN_MODEL", "claude-opus-5-5")
SOURCE = {"stated_mandate": "its stated mandate", "regulatory_rule": "a regulator's rule", "observed_deal": "past deals",
          "interview": "an interview", "pitchbook": "the provider's own marketing deck", "desk_research": "desk research",
          "gaia_field": "a GAIA field", "model_tag": "a GAIA model tag", "category_prior": "a category default"}


def readable(fields):
    """Field statuses for the LLM, with source kinds spelled out (so 'pitchbook' is not read as a data vendor)."""
    out = {}
    for f, v in fields.items():
        e = v.get("evidence")
        out[FIELD_LABEL[f]] = {"status": v.get("status"), "evidence": readable_list([e])[0] if e else None}
    return out


def readable_list(evs):
    return [{"field": FIELD_LABEL.get(e["field"], e["field"]), "polarity": e["polarity"], "value": e["value"],
             "source": SOURCE.get(e["source_kind"], e["source_kind"]), "confidence": e["confidence"],
             "as_of": e["as_of"], "validated_by_a_human": e["validated"], "quote": e["quote"]} for e in evs]


def template(result):
    parts = []
    sup = [(f, v) for f, v in result["fields"].items() if v.get("status") == "supported"]
    if sup:
        bits = [f"{FIELD_LABEL[f]} ({v['evidence']['value']}, from {SOURCE.get(v['evidence']['source_kind'], v['evidence']['source_kind'])})"
                for f, v in sup]
        parts.append("Supported by evidence: " + "; ".join(bits) + ".")
    imp = [FIELD_LABEL[f] for f, v in result["fields"].items() if v.get("status") == "imputed"]
    mis = [FIELD_LABEL[f] for f, v in result["fields"].items() if v.get("status") == "missing"]
    if imp:
        parts.append("Assumed from the category default: " + ", ".join(imp) + ".")
    if mis:
        parts.append("No evidence either way: " + ", ".join(mis) + ".")
    if result["verdict"] == "ineligible":
        parts.insert(0, "Ineligible: a validated restriction rules this deal out. " + " ".join(p["text"].capitalize() + "." for p in result["pivotal"]))
    elif result["verdict"] == "inconclusive":
        parts.insert(0, "Inconclusive: an unvalidated restriction says this deal does not fit. " + " ".join(p["text"].capitalize() + "." for p in result["pivotal"]))
    return " ".join(parts)


class Rationale(BaseModel):
    canonical_id: str
    rationale: str


class Rationales(BaseModel):
    items: list[Rationale]


SYSTEM = """You write short rationales for an investment analyst choosing capital providers for one slot of a climate-asset deal. For each provider you get a solver trace: the verdict, which deal fields its mandate evidence supports (with the source and a quote), which fields are assumed or unknown, any restriction, and the pivotal condition.

Write two or three plain sentences per provider: why it fits or does not, what the strongest evidence is, and what the analyst would need to confirm. Use only what is in the trace and its quotes. Do not add facts about the provider from your own knowledge, do not speculate about appetite, and say plainly when the fit rests on defaults or missing data."""


def user_content(deal_summary, slot_label, traces):
    return f"Deal: {deal_summary}\nSlot: {slot_label}\n\nProviders:\n{json.dumps(traces, default=str)}"


def llm_rationales(deal_summary, slot_label, traces, client=None):
    """traces: list of {canonical_id, name, category, verdict, fields, assumptions, pivotal}. Returns {id: text}."""
    client = client or anthropic.Anthropic()
    resp = client.messages.parse(
        model=MODEL, max_tokens=16000, system=SYSTEM,
        messages=[{"role": "user", "content": user_content(deal_summary, slot_label, traces)}],
        output_format=Rationales)
    if resp.parsed_output is None:
        return {}, resp.usage
    return {r.canonical_id: r.rationale for r in resp.parsed_output.items}, resp.usage
