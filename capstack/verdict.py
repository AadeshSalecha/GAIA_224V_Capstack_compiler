"""VERDICT-style decision for one (deal slot, provider) pair.

Mandate restrictions (`only` / `excludes` clauses) are hard constraints; deal facts are soft. Z3's MaxSMT
finds the largest set of deal facts the restrictions allow; facts left out are the pivotal conditions.

Two tiers of restriction:
  validated   -> can make a provider `ineligible`
  unvalidated -> can only make it `inconclusive` (unless config trust_unvalidated is set)
Missing, imputed or unresolved information never makes a provider ineligible; it is listed as an assumption.
"""
import threading
import z3

_Z3_LOCK = threading.Lock()      # Z3's default context is not thread-safe; concurrent solves crash the process

SET_FIELDS = ("geography", "sector", "instrument", "currency")
RANGE_FIELDS = ("ticket_usd", "tenor_years")
FIELDS = SET_FIELDS + RANGE_FIELDS
CONF_W = {"high": 0.8, "medium": 0.6, "low": 0.35}
FIELD_LABEL = {"geography": "geography", "sector": "sector", "instrument": "instrument", "currency": "currency",
               "ticket_usd": "ticket size", "tenor_years": "tenor"}


def fmt_money(x):
    if x is None:
        return "?"
    x = float(x)
    for unit, div in (("bn", 1e9), ("M", 1e6), ("k", 1e3)):
        if abs(x) >= div:
            return f"${x / div:,.1f}{unit}".replace(".0", "")
    return f"${x:,.0f}"


def fmt_range(field, lo, hi):
    f = fmt_money if field == "ticket_usd" else (lambda v: f"{float(v):g} years")
    if lo is not None and hi is not None:
        return f"{f(lo)} to {f(hi)}" if float(lo) != float(hi) else f(lo)
    return f"at least {f(lo)}" if lo is not None else f"at most {f(hi)}"


def clause_applies(cl, slot, vocab):
    return cl["slot"] is None or vocab.related(cl["slot"], slot)


def clause_weight(cl):
    if cl["state"] == "imputed":
        return 0.15
    if cl["validated_at"] is not None:
        return 1.0
    return CONF_W[cl["confidence"]]


def describe(cl, vocab):
    if cl["value_term"]:
        v = vocab.name(cl["value_term"])
    elif cl["value_min"] is not None or cl["value_max"] is not None:
        v = fmt_range(cl["field"], cl["value_min"], cl["value_max"])
    else:
        v = cl["value_text"] or ""
    return v


def evidence(cl, vocab):
    return {"clause_id": cl["clause_id"], "field": cl["field"], "polarity": cl["polarity"], "value": describe(cl, vocab),
            "state": cl["state"], "confidence": cl["confidence"], "source_kind": cl["source_kind"],
            "as_of": str(cl["as_of"]) if cl["as_of"] else None, "validated": cl["validated_at"] is not None,
            "quote": cl["evidence_quote"], "url": cl["evidence_url"]}


def _solve(restrictions, facts, vocab):
    """MaxSMT over deal facts under the given restrictions. Returns (violated fact indexes, contradictory)."""
    if not restrictions:
        return [], False
    with _Z3_LOCK:
        return _solve_locked(restrictions, facts, vocab)


def _solve_locked(restrictions, facts, vocab):
    opt = z3.Optimize()
    idx = {}
    def term_ix(t):
        return idx.setdefault(t, len(idx))
    fact_vars = []
    for i, f in enumerate(facts):
        if f["field"] in SET_FIELDS:
            v = z3.Int(f"f{i}")
            fact_vars.append(v)
            opt.add_soft(v == term_ix(f["value_term"]), 1, f"s{i}")
        else:
            v = z3.Real(f"f{i}")
            fact_vars.append(v)
            lo = f["value_min"] if f["value_min"] is not None else f["value_max"]
            hi = f["value_max"] if f["value_max"] is not None else f["value_min"]
            opt.add_soft(z3.And(v >= float(lo), v <= float(hi)), 1, f"s{i}")
    for field in FIELDS:
        vars_f = [(fact_vars[i], facts[i]) for i in range(len(facts)) if facts[i]["field"] == field]
        if not vars_f:
            continue
        rs = [r for r in restrictions if r["field"] == field]
        only = [r for r in rs if r["polarity"] == "only"]
        excl = [r for r in rs if r["polarity"] == "excludes"]
        if field in SET_FIELDS:
            allowed = set()
            for r in only:
                if r["value_term"]:
                    allowed |= vocab.desc[r["value_term"]] | set(vocab.anc[r["value_term"]])
            if allowed:      # at least one stated value must be compatible with the allowed set
                opt.add(z3.Or([v == term_ix(t) for v, _ in vars_f for t in allowed]))
            for r in excl:
                if r["value_term"]:
                    for v, _ in vars_f:
                        opt.add(z3.And([v != term_ix(t) for t in vocab.desc[r["value_term"]]]))
        else:
            def within(v, r):
                parts = []
                if r["value_min"] is not None: parts.append(v >= float(r["value_min"]))
                if r["value_max"] is not None: parts.append(v <= float(r["value_max"]))
                return z3.And(parts) if parts else z3.BoolVal(True)
            ranged = [r for r in only if r["value_min"] is not None or r["value_max"] is not None]
            for v, _ in vars_f:
                if ranged:
                    opt.add(z3.Or([within(v, r) for r in ranged]))
                for r in excl:
                    if r["value_min"] is not None or r["value_max"] is not None:
                        opt.add(z3.Not(within(v, r)))
    if opt.check() != z3.sat:
        return list(range(len(facts))), True
    m = opt.model()
    violated = []
    for i, f in enumerate(facts):
        val = m.eval(fact_vars[i], model_completion=True)
        if f["field"] in SET_FIELDS:
            ok = val.as_long() == term_ix(f["value_term"])
        else:
            lo = f["value_min"] if f["value_min"] is not None else f["value_max"]
            hi = f["value_max"] if f["value_max"] is not None else f["value_min"]
            x = float(val.numerator_as_long()) / float(val.denominator_as_long())
            ok = float(lo) - 1e-9 <= x <= float(hi) + 1e-9
        if not ok:
            violated.append(i)
    return violated, False


def _pivot_text(fact, restrictions, vocab):
    rs = [r for r in restrictions if r["field"] == fact["field"]]
    only = [r for r in rs if r["polarity"] == "only"]
    excl = [r for r in rs if r["polarity"] == "excludes"]
    label = FIELD_LABEL[fact["field"]]
    if fact["field"] in SET_FIELDS:
        have = vocab.name(fact["value_term"])
        if only:
            return f"fits if the {label} were within {', '.join(sorted({describe(r, vocab) for r in only}))} (the deal says {have})"
        return f"fits if the {label} were not {', '.join(sorted({describe(r, vocab) for r in excl}))} (the deal says {have})"
    have = fmt_range(fact["field"], fact["value_min"], fact["value_max"])
    if only:
        return f"fits if the {label} were {' or '.join(sorted({describe(r, vocab) for r in only}))} (the deal says {have})"
    return f"fits if the {label} were outside {' or '.join(sorted({describe(r, vocab) for r in excl}))} (the deal says {have})"


def decide(clauses, facts, slot, vocab, config=None):
    """clauses: this provider's current clauses (dicts). facts: deal facts for this slot, incl. the instrument fact.
    Returns verdict, score, assumptions, pivotal, per-field status and evidence."""
    config = config or {}
    def scope_applies(c):
        scope_type = c.get("scope_type", "institution")
        if scope_type == "institution":
            return True
        if scope_type != "branch" or not c.get("country_scope"):
            return False
        return any(f["field"] == "geography" and f.get("value_term") and
                   vocab.name(f["value_term"]).casefold() == c["country_scope"].casefold()
                   for f in facts)
    cls = [c for c in clauses if clause_applies(c, slot, vocab) and scope_applies(c)]
    fields, assumptions, score_parts = {}, [], []
    if any(not scope_applies(c) for c in clauses):
        assumptions.append({"field":"scope","kind":"scoped_evidence",
                            "text":"Additional mandate evidence belongs to a different branch, programme or facility; confirm that scope before applying it."})
    for field in FIELDS:
        ff = [f for f in facts if f["field"] == field]
        cf = [c for c in cls if c["field"] == field]
        restr = [c for c in cf if c["polarity"] in ("only", "excludes") and c["state"] == "observed"]
        if field in RANGE_FIELDS and len({(c["value_min"], c["value_max"]) for c in restr if c["polarity"] == "only"}) > 1:
            assumptions.append({"field": field, "kind": "several_limits",
                                "text": f"Several different {FIELD_LABEL[field]} limits are recorded for this provider; they are read as alternatives "
                                        f"(for example different products), so the deal only has to fit one of them."})
        if not ff:
            st = {"status": "deal_unresolved"}
            if restr:
                txt = "; ".join(f"{c['polarity']} {describe(c, vocab)}" for c in restr)
                assumptions.append({"field": field, "kind": "deal_unresolved",
                                    "text": f"The brief does not state the {FIELD_LABEL[field]}; this provider's mandate says: {txt}."})
            fields[field] = st
            continue
        best, best_w = None, 0.0
        for c in cf:
            if c["polarity"] == "excludes":
                continue
            for f in ff:
                if field in SET_FIELDS:
                    if not c["value_term"]:
                        continue
                    d = vocab.covers(c["value_term"], f["value_term"])
                    if d is None:
                        if vocab.covers(f["value_term"], c["value_term"]) is None:
                            continue
                        d = 1          # the deal value is broader than the clause: compatible, weaker
                    w = clause_weight(c) * max(0.6, 1 - 0.1 * d)
                else:
                    if c["value_min"] is None and c["value_max"] is None:
                        continue
                    lo = f["value_min"] if f["value_min"] is not None else f["value_max"]
                    hi = f["value_max"] if f["value_max"] is not None else f["value_min"]
                    if (c["value_min"] is not None and float(lo) < float(c["value_min"])) or \
                       (c["value_max"] is not None and float(hi) > float(c["value_max"])):
                        continue
                    w = clause_weight(c)
                if w > best_w:
                    best, best_w = c, w
        if best is None:
            status = "missing"
            near = [c for c in cf if c["polarity"] == "allows" and c["state"] == "observed"]
            extra = ""
            if near and field in RANGE_FIELDS:
                extra = f" Its recorded {FIELD_LABEL[field]} is {', '.join(sorted({describe(c, vocab) for c in near})[:3])}, which the deal falls outside; that is an observed range, not a limit."
            elif near:
                extra = f" Recorded: {', '.join(sorted({describe(c, vocab) for c in near})[:5])}."
            assumptions.append({"field": field, "kind": "missing",
                                "text": f"No evidence on whether this provider does the deal's {FIELD_LABEL[field]}.{extra}"})
            if config.get("no_missing_policy"):
                score_parts.append(0.0)
        elif best["state"] == "imputed":
            status = "imputed"
            assumptions.append({"field": field, "kind": "imputed",
                                "text": f"{FIELD_LABEL[field].capitalize()} fit is a default for the provider's category, not a fact about this provider."})
        else:
            status = "supported"
        score_parts.append(best_w)
        fields[field] = {"status": status, "evidence": evidence(best, vocab) if best else None, "weight": round(best_w, 3)}

    for c in cls:
        if c["field"] == "exclusion" or (c["value_term"] is None and c["value_min"] is None and c["value_max"] is None):
            assumptions.append({"field": c["field"], "kind": "free_text",
                                "text": f"Check by hand ({c['polarity']}): {c['value_text'] or c['evidence_quote']}"})

    restr_all = [c for c in cls if c["polarity"] in ("only", "excludes") and c["state"] == "observed" and c["field"] in FIELDS]
    restr_valid = [c for c in restr_all if c["validated_at"] is not None]
    hard, contra = _solve(restr_valid, facts, vocab)
    soft, contra2 = ([], False) if hard else _solve(restr_all, facts, vocab)
    pivotal = []
    if hard or (soft and config.get("trust_unvalidated")):
        verdict = "ineligible"
        used, viol = (restr_valid, hard) if hard else (restr_all, soft)
        pivotal = [{"field": facts[i]["field"], "text": _pivot_text(facts[i], used, vocab)} for i in viol]
    elif soft:
        verdict = "inconclusive"
        pivotal = [{"field": facts[i]["field"], "text": _pivot_text(facts[i], restr_all, vocab)} for i in soft]
        assumptions.append({"field": None, "kind": "unvalidated_restriction",
                            "text": "A restriction that no one has validated yet says this deal does not fit; validate it to settle the verdict."})
    else:
        verdict = "eligible"
    if (contra or contra2) and verdict != "eligible":
        assumptions.append({"field": None, "kind": "contradiction", "text": "This provider's recorded restrictions contradict each other."})
    if config.get("no_missing_policy") and any(fields[f]["status"] in ("missing", "imputed") for f in fields if "weight" in fields[f]):
        verdict = "ineligible"      # ablation: treat missing information as a conflict

    n_assume = sum(1 for a in assumptions if a["kind"] in ("missing", "imputed"))
    # Assumption burden: each stated deal field costs its weight times how unproven the fit is
    # (1 = nothing known, 0.85 = category default, 0.65 / 0.4 / 0.2 = low / medium / high confidence evidence,
    # 0 = validated by a human). Fewer and lighter assumptions rank first.
    fw = field_weights(config)
    assume_w = round(sum(fw[f] * (1 - v["weight"]) for f, v in fields.items() if "weight" in v), 4)
    score = round(sum(score_parts) / len(score_parts), 4) if score_parts else 0.0
    restrictions = [evidence(c, vocab) for c in restr_all]
    return {"verdict": verdict, "score": score, "n_assumptions": n_assume, "assumption_weight": assume_w,
            "assumptions": assumptions,
            "pivotal": pivotal, "fields": fields, "restrictions": restrictions}


VERDICT_ORDER = {"eligible": 0, "inconclusive": 1, "ineligible": 2}
# How much an unknown costs in the ranking. Not knowing whether a provider works in the country or uses the
# instrument matters more than not knowing its tenor.
ASSUME_W = {"geography": 2.0, "instrument": 2.0, "sector": 1.5, "ticket_usd": 1.0, "tenor_years": 0.5, "currency": 0.5}


# Bonus for evidence volume: each doubling of the provider's recorded deals in the deal's country with a compatible
# instrument takes this much off its unproven-fit score. Chosen on the dev half of the held-out test (docs/evaluation.md).
DEAL_COUNT_W = 1.6


def field_weights(config=None):
    """The ranking weights in use: the defaults, overridden by config["weights"] (name -> number >= 0).
    Names are the six deal fields plus "deal_count"."""
    w = dict(ASSUME_W, deal_count=DEAL_COUNT_W)
    for f, v in ((config or {}).get("weights") or {}).items():
        if f not in w:
            raise ValueError(f"unknown ranking weight field {f!r}")
        if float(v) < 0:
            raise ValueError("ranking weights cannot be negative")
        w[f] = float(v)
    return w


def rank_key(r):
    """Eligible first; then fewest (weighted) assumptions; then evidence strength."""
    return (VERDICT_ORDER[r["verdict"]], r.get("rank_burden", r["assumption_weight"]), -r["score"], r["canonical_id"])


def rank_burden(assumption_weight, n_deals, weights):
    """Unproven fit less the deal-count bonus. This is what the ranking sorts on within a verdict."""
    import math
    return round(assumption_weight - weights.get("deal_count", 0.0) * math.log2(1 + (n_deals or 0)), 4)
