# 06 — Online pipeline

Read this when building intake, the solver step and the front end. Do not start it before phases 1–3 of [PLAN.md](../PLAN.md) are done.

> Built on 2026-11-12. The verdict tiers, ranking formula, baselines and flags as implemented are in [08_as_built.md](08_as_built.md).

## Background

The design maps two papers from clinical-trial matching onto capital-provider matching. Provider = trial; deal = patient.

- **SatIR** (retrieval): <https://arxiv.org/abs/2604.08849>. Constraints stored in a database; a SQL pass keeps every candidate that is not contradicted; untranslatable constraints are dropped, so recall is preserved.
- **VERDICT** (decision): <https://arxiv.org/abs/2609.03366>, code <https://github.com/stanford-oval/clinical-trial-matching>. An LLM only translates; Z3 decides; each condition is observed, imputed or unresolved; MaxSMT finds the fewest facts that would flip the decision.

## Steps

1. **Intake.** An analyst pastes a brief. An LLM fills a fixed schema into `run.deal_fact`: country, sector, and per capital-stack slot the instrument, size in USD, tenor and currency. Each fact keeps the span of the brief it came from. Anything the brief does not say is `unresolved`; do not let the model guess.
2. **Shortlist.** The SQL pass in [04_mandate_layer.md](04_mandate_layer.md), once per slot. Output: `run.match_result` rows with `stage = 'shortlist'`.
3. **Verdict.** For each shortlisted provider and slot, build an SMT problem: current mandate clauses are hard constraints; deal facts are soft. Z3 returns eligible or ineligible. Every clause that was `imputed`, unvalidated or missing is listed in `assumptions`. MaxSMT gives `pivotal`: the smallest set of deal facts whose change flips the verdict (for example "fits if the ticket is at least $5M").
4. **Rank.** Eligible first, ordered by fewest assumptions, then by evidence strength (confidence and recency of supporting clauses).
5. **Explain.** An LLM turns the solver trace into two or three sentences per provider. It may not add facts that are not in the trace or the cited quotes.

Stack: Python, `psycopg`, `z3-solver`, Claude for the LLM steps. Front end: a single page that takes a brief and shows the ranked list per slot with assumptions and pivotal conditions.

## Baselines the evaluator will run

Evaluation is out of scope here; another agent owns it. The pipeline only has to make these possible, all writing to `run.match_result` with a distinct `run.match_run.system`:

- rules only (SQL filters, no LLM);
- LLM judge per provider on the same shortlist;
- ours, plus ablations: no missing-data policy, no shortlist step.

Benchmarks will use Asian deals only.
