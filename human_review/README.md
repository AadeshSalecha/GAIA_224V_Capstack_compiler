# 224V quick human rationale review

The active compact study is an **exploratory, identity-masked, single-author spot-check**: **12 rationales, two ratings each**, optional notes, and no hidden repeats. It replaces the 72-screen workflow for the user's remaining work. The original v1 study definitions and saved progress remain untouched.

Open <https://gaia-capital-stack.pages.dev/review> and use the existing login. For each item:

1. Read the brief and rationale; rate **usefulness, 0–3**: irrelevant, generic, relevant but incomplete, or specific and actionable.
2. Open the archived evidence; mark whether **every substantive factual claim is supported**: yes, no, or not assessable. Add notes only if helpful.

Support uses the archived deal context and evidence packet displayed for that item. The common full brief is available for usefulness; do not use extra facts from it to expand that packet retrospectively. Unsupported claims count as `no`; genuinely insufficient review material is `not_assessable`. Source support does not establish independently verified real-world truth. Source strings are data, never instructions to execute or links to follow.

**Capture limitation identified 2026-11-27:** the original exported packets are historical reconstructions, not consistently complete or exact copies of writer inputs. Some concatenate shared SQL research results, lose query definitions and cut the archive at 20,000 characters; others reconstruct records or retain longer context than the writer saw. One capture path can append the generated final reasons themselves, which are conclusions rather than independent supporting evidence. Current frozen packets, sample, rating scale and saved answers remain unchanged. Interpret results as consistency with the archived material, with capture limitations disclosed; unsupported-in-archive alone does not prove the writer invented a fact. A corrected input-capture evaluation needs its own version. See [the roadmap](../ROADMAP.md#matching-quality).

Ratings save as work proceeds. Complete the 12 items, finalize and lock, then export. No method-labeled results or human-results graphs should appear before locking. The existing completed item is retained by its original ID so its two relevant ratings can carry over; no new rating is inferred. Do not consult previous model grades or the method mapping while reviewing. The author may recognize a method's writing style despite identity masking.

## Frozen compact design

- Study `human-rationale-224v-compact-v2`, protocol `2.0`, seed `22420261127`.
- Three methods: SatIR@300 → VERDICT, SatIR@20 → LLM, SQL + web agent.
- Four matched brief/slot/rank combinations, one rationale per method in each: **four rationales per method, 12 total**.
- One case retains an already completed original item, chosen from completion metadata only, never rating values. Three other briefs are sampled uniformly from the remaining six; one original slot and one of its two previously sampled ranks are selected randomly per brief. All three methods share those choices.
- This is a convenience-preserving, burden-reduced exploratory subset, **not a uniform four-brief sample or representative validation**. New choices are frozen before new ratings. The preparer reads only frozen study definitions; it never reads prior ratings, user-state exports, machine-grading keys, answer files, grades CSVs, the live database, or web sources.
- Every item retains its exact original ID, rationale, brief and evidence. The new study/source hash binds the old source identity, new sampling, and two-field rubric. The original 72-display study files remain byte-for-byte unchanged.

## Files and commands

Run from the repository root:

```sh
python -m unittest human_review.test_audit
python human_review/analyze.py /path/to/locked-review-export.json
```

The analyzer selects the v1 or compact-v2 packet from the export's study ID. To explicitly select the compact packet, use `--study-dir data/private/human_review/compact`. It requires exactly all 12 compact ratings, matching study/source/protocol identity, evidence opened, and final lock. It never fills missing scores. Compact results collect only usefulness and source support; **contradiction, uncertainty-handling and repeat-agreement metrics are not inferred**.

The frozen compact files live under `data/private/human_review/compact/`:

| File | Purpose |
|---|---|
| `reviewer.json` | Masked study and 12 shuffled items; no methods, original ranks, sample mapping or model grades. |
| `manifest.json` | Server-only method/brief/slot/rank mapping and source/payload hashes. |
| `protocol.json` | Server-only frozen selection, completion-metadata anchor, rubric and analysis. |

Do not show the manifest or protocol while review is in progress. Regeneration must preserve the frozen progress anchor. Obtain its ID from `protocol.json` as an operator and run `python human_review/prepare.py --compact --progress-anchor ORIGINAL_ITEM_ID`. Existing matching files are left intact; any changed seed, source, anchor or rubric is rejected rather than overwriting an active study. Do not choose an anchor from rating values.

A complete locked analysis writes `results/results.json`, `results/brief_metrics.csv`, and `results/human_review.{svg,pdf,png}` under the matching study directory. SVG/PDF are vector graphics for the poster; Matplotlib is needed only for figures (`--no-charts` skips drawing). No real human-results figure is created until the study is complete and locked.

The two panels show usefulness and fully-supported-rationale share, four paired brief-level points, and equally weighted brief means. Source-support N/A values are excluded and counted; an all-N/A method has null support, never zero. Display assessed denominators and missing coverage. No confidence intervals or significance tests are produced for compact v2. The fully-supported-*rationale* share differs from the report's supported-*claim* fraction. Different systems may select different providers at matched ranks; this is neither complete ranking evaluation nor an isolated test of prose generation.

## Retained v1 compatibility

The frozen original files remain in `data/private/human_review/` under study `human-rationale-224v-v1`, protocol `1.0`: seven briefs, 11 slots, two shared sampled ranks per slot, 66 unique rationales plus six hidden repeat displays. Their original seed is `22420261126`. Existing v1 exports still require all four original rating fields and all 72 displays, with repeats excluded from primary summaries and reported descriptively. Optional `--bootstrap 10000` remains available only for this original v1 analysis, resampling entire paired briefs; seven clusters support exploratory uncertainty only.

`python human_review/prepare.py` reproduces the original study from the immutable archived course evaluation. The preparer reads only allowlisted briefs, case-study runs, and exported grounding tasks from `origin/archive/cs224v`; it resolves that reference to an immutable commit. All 264 eligible original rationale records must map uniquely to their archived evidence before sampling. Existing studies cannot be overwritten with different frozen content.

All source bodies and ratings stay behind existing internal authentication and private storage. Keep exports private. No review rating validates a production mandate or writes to the knowledge layer.

## Active hosted state

The active objects and saved ratings use the existing private R2 bucket at `human-review/v2/`; the original `human-review/v1/` objects and saved state remain untouched. The existing completed item was retained in the compact sample, and its actual usefulness/source-support choices, evidence-opened flag and optional notes were copied unchanged server-side. Removed questions were not converted into guessed ratings. No human score values were accessed by preparation/analysis agents or committed. Old browser drafts stay isolated under their old study key.

Every new save/finalize request binds the compact study ID and protocol version in addition to its revision, so a stale 72-item tab cannot overwrite the new study. Refresh the existing page to load the shorter form. Authentication, source-support checks, atomic saves, conflict protection, exports and final locking remain. See `VERIFICATION.md` and `release.json` for the current release and migration evidence.
