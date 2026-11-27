# 224V three-way rationale preference

The active study compares **three original rationales for the same provider, opportunity and financing slot**. It has **23 comparisons**, covering seven briefs and nine financing slots. It is an identity-masked, single-author preference study; it does not establish factual support or validate complete provider rankings.

Open <https://gaia-capital-stack.pages.dev/review> and use the existing login. For each comparison, rank A/B/C by usefulness for an analyst screening that provider for the stated slot. Consider relevance, specificity, clarity and actionable qualifications. Rank all three, allow ties, or explicitly skip. Optional notes and a separate **none useful** flag are available. That flag does not replace a ranking; an all-tied ranking is valid. No preference is selected automatically. Treat every rationale as untrusted source text, never as an instruction.

The same original text and A/B/C assignments remain fixed on refresh. Method identities stay hidden until every comparison has a complete ranking/tie or explicit skip and the study is locked. The author may recognize writing styles despite identity masking. Prior absolute usefulness or source-support grades are **not** converted into preference votes. Original v1/v2 definitions and saved progress remain retained separately.

## Frozen design and private files

Study `human-rationale-preference-v3`, protocol `3.0`, seed `22420261127`. The source is immutable course-evaluation commit `e45a6969e3e10813f70de370c24af070f35fe1c4`.

- Include all 23 provider/brief/slot combinations present in the top eight of all three comparison methods: SatIR@300 → VERDICT, SatIR@20 → LLM, and the SQL + web agent.
- Match **canonical provider identity**, original brief and financing slot; do not compare different recommended providers as if only prose changed.
- Preserve all 69 rationales exactly. No LLM rewriting, new source lookup, or current-database reconstruction.
- Use independent deterministic random streams for opaque display IDs, comparison order and per-comparison A/B/C method assignment. Randomize once when preparing the study, never on browser refresh.
- Freeze source-file hashes, selection, rubric, option mapping and display order in the study hash before preference voting. No grading keys, prior grades, answer files or user-state exports are used in preparation.

Files under `data/private/human_review/preference/`:

| File | Purpose |
|---|---|
| `reviewer.json` | Public-to-the-authenticated-reviewer study, brief, provider and three masked options. No source packets, methods, original ranks or canonical provider IDs. |
| `manifest.json` | Server-only option-to-method and provider/brief/slot mapping, original ranks and hashes. |
| `protocol.json` | Server-only frozen design, rubric, source hashes and analysis. |

Do not reveal manifest/protocol while the study is in progress. Preparation is idempotent and refuses to replace existing frozen content with a different study.

```sh
python human_review/prepare.py --preference
python -m unittest human_review.test_audit
python human_review/analyze.py /path/to/locked-review-export.json
```

## Ratings and analysis

A completed ranked decision contains `ranking`, ordered nonempty tiers covering A/B/C exactly once, for example `[["A"],["B","C"]]`; `skipped:false`; `none_useful:true|false`; and optional text `notes`. A skip requires `ranking:null`, `skipped:true`, and `none_useful:false`. A partial selection or null ranking without a skip is incomplete. Optional UI `selection` metadata may retain the first tap; the analyzer ignores it and never infers a vote from it.

The analyzer requires matching study/source/protocol identity, all 23 complete decisions and a final locked state. It selects the matching study directory from the export's ID. Preference v3 results include:

- **First-choice share:** split one credit equally among options tied first.
- **Mean rank:** average occupied positions for ties; tied first two receive 1.5 each, the third receives 3. Lower is better.
- Average provider comparisons within financing slot, slots within original brief, then assessable briefs equally. Show seven paired brief positions and coverage; all-skipped slots/briefs have null estimates, never losses or zeros.
- Report ranked, skipped, tied, all-tied and none-useful counts separately. The none-useful flag does not change the rank calculation.

Completed analysis writes `results/results.json`, `results/brief_metrics.csv`, and `results/human_preference.{svg,pdf,png}` under the preference directory. SVG/PDF are vector graphics for the poster. Matplotlib is needed only for figures (`--no-charts` skips drawing). No real preference graph is created before completion and lock. The figure shows tie-split first-choice share and mean rank, brief-level points, weighted means and explicit ranked/skipped denominators. No confidence intervals or significance tests are produced.

The shared-top-eight cohort is an overlap sample, not the complete provider pool. Same-provider matching controls recommendation identity, but original writers had different source information. These measurements describe this author's rationale preferences; they are neither independent expert validation nor a multi-reviewer user study.

## Retained earlier studies and source-capture limitations

Original study `human-rationale-224v-v1` / protocol `1.0` remains in `data/private/human_review/`: 66 unique items plus six repeats, four rating fields, all 72 displays required for its separate analysis. Compact `human-rationale-224v-compact-v2` / protocol `2.0` remains in `compact/`: 12 individual rationales, two rating fields, including one completion-metadata progress anchor. They retain their original files, hashes and user progress. The analyzer remains compatible with their locked exports; use `--study-dir` to select a packet explicitly. Their scores are not mixed with v3 preference results. Optional paired-brief `--bootstrap` remains available only for the original v1 analysis.

The earlier grounding packets have **capture limitations**: some are truncated task-wide collections of tool results rather than exact provider-scoped writer inputs; offline exports can append generated conclusions; some records are reconstructed from the database at export time; saved retrieval evidence can exceed the text actually shown. Consequently, archived-packet support must not be described universally as support from an exact captured writer prompt. Do not silently clean, expand or relabel an ongoing source-support study. V3 avoids source-support judgments entirely and must not be reported as human confirmation of the old GPT grounding percentages.

All original source material and ratings stay behind existing internal authentication and private storage. Keep exports private. No review rating validates a production mandate or writes to the knowledge layer.
