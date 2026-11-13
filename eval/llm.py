"""Shared helpers for the evaluation scripts: token accounting, the grader model, fact conversion."""
import os, threading
from typing import Literal
from pydantic import BaseModel
import anthropic
from capstack import pipeline

GRADER = os.environ.get("GRADER_MODEL", "claude-sonnet-5-5")   # not the model the systems under test use
client = anthropic.Anthropic()
usage = {}
_lock = threading.Lock()


def count(tag, u):
    with _lock:
        d = usage.setdefault(tag, {"calls": 0, "in": 0, "out": 0})
        d["calls"] += 1; d["in"] += u.input_tokens; d["out"] += u.output_tokens


_orig_judge = pipeline.llm_judge
def _judge(*a, **k):
    j, u = _orig_judge(*a, **k); count("llm_judge_baseline", u); return j, u
pipeline.llm_judge = _judge


def parse(tag, system, user, schema, model=None, max_tokens=4000):
    r = client.messages.parse(model=model or GRADER, max_tokens=max_tokens, system=system,
                              messages=[{"role": "user", "content": user}], output_format=schema)
    count(tag, r.usage)
    return r.parsed_output


def facts_to_deal(name, facts):
    """Turn intake facts back into the structured deal dict, so every system sees the same parsed deal."""
    d = {"name": name, "country": None, "sectors": [], "slots": []}
    slots = {}
    for f in facts:
        if f["field"] == "geography":
            d["country"] = f["value_term"]
        elif f["field"] == "sector":
            d["sectors"].append(f["value_term"])
        elif f["slot"]:
            s = slots.setdefault(f["slot"], {"instrument": f["slot"]})
            if f["field"] == "ticket_usd":
                s["amount_usd"] = [float(f["value_min"]), float(f["value_max"])]
            elif f["field"] == "tenor_years":
                s["tenor_years"] = [float(f["value_min"]), float(f["value_max"])]
            elif f["field"] == "currency":
                s["currency"] = f["value_term"]
    d["slots"] = list(slots.values())
    return d


def fact_set(facts):
    return {(f["slot"], f["field"], f["value_term"], float(f["value_min"]) if f["value_min"] is not None else None,
             float(f["value_max"]) if f["value_max"] is not None else None) for f in facts}


class Relevance(BaseModel):
    grade: Literal[0, 1, 2, 3]
    reason: str


class Claims(BaseModel):
    n_claims: int
    n_supported: int
    n_contradicted: int
    unsupported_examples: list[str]
