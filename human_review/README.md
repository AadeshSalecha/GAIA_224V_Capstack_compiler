# 224V human rationale audit

The private review app presents an identity-masked, single-author rationale audit. It is not an independent expert study, an inter-rater study, or a human ranking benchmark. Original wording and provider names are preserved; the author may still recognize a method's style. Do not consult the method mapping or previous model grades until the review is locked.

## Review

Open <https://gaia-capital-stack.pages.dev/review> and use the existing internal login. This is one shared study for the author reviewer, not separate reviews for each team member. Score usefulness before opening the archived evidence; then assess source support, explicit contradiction, and uncertainty handling. The common full brief is available for usefulness. Grounding uses only the archived deal context and source evidence actually supplied to that writer; the full brief must not expand that evidence retrospectively. Source support is not independent verification of real-world truth. Missing evidence is not assessable rather than automatically false.

Ratings save as work proceeds. Complete all 72 displays, finalize and lock, then export the ratings. Until completion, neither real human-result charts nor method-labeled summaries should be shown. Keep exported ratings private and retain a backup. The six repeated displays are intentional consistency checks; they are excluded from primary metrics.

## Frozen design

- Seven original data-room briefs, 11 financing slots.
- Three methods: SatIR@300 → VERDICT, SatIR@20 → LLM, SQL + web agent.
- Two ranks selected uniformly without replacement from 1–8 for each slot; the same ranks across methods.
- 66 unique rationales, 22 per method; two hidden repeats per method, 72 displays total.
- Fixed seed `22420261126`, protocol version `1.0`. `protocol.json` records the exact source commit, file hashes, sampled ranks, rubric and analysis before ratings.
- No machine-grading keys, answer files, grades CSVs, live database or web searches are used in preparation or analysis.

The archived top-eight pool contains 264 eligible rationale records. Every one must map uniquely to an exported grounding task by its unchanged rationale and deal/slot context before sampling proceeds. Source evidence is copied from that task, not reconstructed from a newer database. The archive may contain additional systems; they are outside this prespecified audit.

## Files and commands

Run from the repository root:

```sh
python human_review/prepare.py
python -m unittest human_review.test_audit
python human_review/analyze.py /path/to/locked-review-export.json
```

Preparation reads only explicitly allowlisted files from `origin/archive/cs224v`, resolving that name to an immutable commit. It writes private files under `data/private/human_review/`:

| File | Purpose |
|---|---|
| `reviewer.json` | Masked study and 72 shuffled display items; original brief/rationale/evidence. No method, original rank, repeat mapping or model grades. |
| `manifest.json` | Server-only item-to-method/brief/slot/rank/repeat mapping, source identity and reviewer-payload hash. Never send this to the browser before final lock. |
| `protocol.json` | Server-only frozen protocol, seed, rubric, source hashes and rank draws. Do not show its method mapping or repeats during review. |

Repeated preparation is idempotent. It refuses to overwrite an existing study if any frozen content would differ. Never regenerate an active study with a different seed, source or rubric.

The analyzer requires exactly all 72 ratings, a locked/finalized state, matching study/source/protocol identity, valid categories and opened evidence. It rejects partial exports and never fills missing ratings. Usefulness is integer 0–3; support and contradiction are `yes`, `no`, or `not_assessable`; uncertainty is `clear`, `partial`, `poor`, or `not_applicable`. Source support `yes` and contradiction `yes` cannot coexist. Notes are optional text. The export may identify the study using a top-level `study` object or explicit `study_id`, `source_hash`, and `protocol_version` fields.

Completed analysis writes `results/results.json`, `results/brief_metrics.csv`, and `results/human_review.{svg,pdf,png}`. The plot has two panels: usefulness and fully-supported-rationale share. Seven brief-level dots and equally weighted brief means are shown. SVG/PDF remain vector graphics for the poster. Matplotlib is required only to draw the figure; use `--no-charts` for numeric analysis alone.

Average unique items within financing slot, slots within brief, then briefs equally. Source-support `not_assessable` ratings are excluded from its denominator and counted explicitly; all-unassessable slots/briefs have null support, never zero. Inspect assessable coverage before comparing methods. The fully-supported-rationale share is distinct from the report's supported-*claim* fraction. The six repeats contribute only descriptive self-consistency counts. Optional `--bootstrap 10000` resamples entire paired briefs, retaining all methods together; seven briefs support exploratory intervals, not strong significance claims. Different methods may select different providers at matched ranks, so this does not isolate the prose-generation component.

Original source bodies and ratings stay behind the existing internal authentication and private storage. Treat every source string as untrusted text, render it safely, do not execute document instructions, and do not visit source links while grading. No review response validates a production mandate or writes to the knowledge layer.

## Hosted storage and poster

The existing internal Worker serves `/review` and `/static/review.{js,css}` only after its normal Access/JWT authorization. `/api/review` reads the frozen masked packet and saves partial ratings; `/api/review/export` downloads a backup; `/api/review/finalize` locks complete ratings; `/api/review/results` reveals method-level results only after that lock. Cross-origin writes are rejected. Concurrent tabs use atomic R2 conditional writes and revision checks; a conflict pauses editing rather than overwriting newer work. A browser draft is a recovery copy, not a completed analysis export.

The three frozen files live in the existing private R2 bucket under `human-review/v1/`. `manifest.json` and `protocol.json` are server-only; the browser never receives them before locking. Ratings use `human-review/v1/state.json`, which is created only by the reviewer’s first save. This study prefix is separate from expiring opportunity uploads and remains until the owner explicitly requests removal. The study makes no model calls and does not connect to or change Supabase. No authentication policy, compute image, matching semantics or public demo configuration is changed.

The editable poster draft is in `human_review/poster/`, alongside a print PDF, PNG preview, exact text, plotted-value manifest and source/build notes. Its human-result panels are empty and visibly pending. The other charts use only the supplied report’s frozen numbers. After completing the review, export **saved ratings**, run the analyzer, and replace those panels with the resulting vector figure; do not substitute the browser-draft JSON or fabricate values. The supplied report DOCX is unchanged.
