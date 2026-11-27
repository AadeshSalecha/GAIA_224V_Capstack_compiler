# Compact human review and poster verification — 2026-11-27

## Active design and preserved work

The active study is `human-rationale-224v-compact-v2`, protocol `2.0`: 12 unique rationales, three masked methods, four matched briefs/financing slots, two required ratings per rationale, optional notes and no repeats. Usefulness and source support are collected; contradiction, uncertainty-handling and repeat consistency are not inferred.

One already completed original item's case/slot/rank was retained across all three methods using completion metadata only. Three other briefs were sampled with the frozen seed without viewing rating values. This is a convenience-preserving, exploratory author spot-check, not a representative validation or ranking study. Analysis is descriptive, with four paired brief values and assessable denominators; no confidence intervals or significance tests are generated for compact v2.

All original v1 study files remain byte-identical and its private R2 state remains unchanged. A server-side migration copied only the actual overlapping item's usefulness, source-support rating, evidence-opened flag and optional notes into v2. One complete item was preserved, leaving 11 at migration. No score was invented, altered or committed. Original raw ratings were not returned to the model context or supplied to implementation/testing agents. Post-release metadata confirmed the original state revision still matched the migration source revision.

Later source-code inspection identified a historical capture limitation: exact matching to an exported grounding task establishes preservation of that archived packet, not correspondence to every input actually seen during generation. Shared/truncated research logs, reconstructed or expanded context, and possible inclusion of generated reasons affect interpretation. The review remains a spot-check of archived-material support; it cannot establish clean input-only grounding or primary-source correctness. The frozen study and existing ratings are preserved. [Capture limitations](README.md) and [planned correction](../ROADMAP.md#matching-quality) document the scope; no affected benchmark or grade was recomputed.

Compact source/study hash: `60cbf9be7b335887852aaa9c98e593b8b51303324e0c3529a34bcd42ddbc54b9`. The new hash binds the archived source identity, selection and two-question rubric. All 12 items preserve their original IDs, rationale text and unchanged evidence from the original grading export. Existing machine-grading keys/answers/grades and the live database were not consulted.

## Verification

- Full combined edge/auth Node suite: **121 passed**, including 17 review API tests. Coverage includes partial saves, source inspection, rubric bounds, atomic R2 concurrent writes, complete locking, unavailable mappings, four-case paired aggregation, not-assessable denominators and missing/wrong study/protocol mutation guards. A stale v1 request cannot write into v2, including with shared item IDs and a coincident revision.
- Audit preparation/analysis suite: **eight passed**, preserving original v1 analysis and adding compact sampling, exact two-field completion, progress-anchor retention, balanced matching, unchanged-source assertions and descriptive graph behavior.
- Full Python compiler/analyst/audit suite: **103 passed, one skipped**. The unchanged skipped test requires an explicitly configured isolated analyst scratch database; the review makes no database calls.
- Compact browser QA: **50 baseline plus 22 focused assertions passed**, zero JavaScript errors or external requests. Phone, tablet and desktop checks cover exactly two rating groups, optional notes, evidence order, mobile stage shortcuts, partial autosave, resume, export, failed saves, conflict recovery, stale-v1 draft isolation, failed locking without reveal and complete two-field locking with four brief markers per method.
- The actual 198 KB compact masked packet also rendered read-only at 390/820/1440px, all local fixture ratings unset and GET-only transport. No source screenshots, source logs or private mapping were used in browser QA.
- JavaScript syntax and the production Worker build passed. The deployed Worker bytes/hash match the frozen tested source.

QA artifacts are under `/workspace/artifacts/human-review-compact-qa/`. Synthetic fixture grades were never written to production or analyzed as human outcomes.

## Deployment and access

The compact review is deployed at <https://gaia-capital-stack.pages.dev/review>, with 100% traffic on Worker version `20980c99-f248-412c-b8a7-3222942909ea` (2026-11-27 08:31 UTC), deployment event `446bd08c-58f7-4613-b49a-4a8468f7831a`. `release.json` records immutable hashes, frozen object sizes and migration counts.

Active private R2 objects use `human-review/v2/`; original `human-review/v1/` objects remain untouched. Saves and finalization bind study ID, protocol version and revision. Browser drafts remain separated by study ID. The reviewer should refresh the existing page to receive the short form.

The existing compute image/instance, runtime bindings, secrets and authentication policies are preserved. Workers.dev and previews remain disabled; R2 remains private. Six unsigned review/UI/API/export requests returned Access redirects (302), and the independent public demo returned 200. No recording identity, temporary token or authentication bypass was introduced. These checks do not claim an independent normal-user login or new live model/database workflow.

## Poster

The editable 36×24 poster, print PDF and preview were regenerated: 415 visible words, 344 native shapes, no picture objects or shape-bounds issues. The human panels are empty and marked pending, showing 12 rationales/two ratings/four briefs/four slots. The separate frozen benchmark remains seven briefs/11 slots and all quantitative charts are unchanged. Rendered PDF/PNG were visually inspected. The supplied report remains unchanged.
