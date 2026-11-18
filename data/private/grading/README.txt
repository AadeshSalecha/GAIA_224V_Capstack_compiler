GPT grading run
Repository revision: 1f0c669 (origin/claude/trusting-hamilton-n8rqf1).
Inputs: 360 relevance, 440 grounding, 835 heldout; existing exported tasks only.
Grading model: gpt-6-luna. Reasoning effort: medium, for every grading worker.
Other generation settings: platform defaults; no custom temperature or seed.
No OpenAI API key is available. Uses the guide's local-agent fallback in
batches of at most 20 tasks, with a fresh agent/history for every batch.
Task instructions are the controlling rubric in the fallback worker prompt;
the subagent interface cannot set a literal per-task API system-role message.
Workers evaluate each task independently; no browsing, keys, old grade files,
system identities, or prior batches are provided. No cross-task ranking.
Coordinator agents only dispatch and validate; they do not grade.
grading_runner.py provides next/accept/status, schema validation, verbatim
grounding-example validation, duplicate protection, durable append and resume.
Failed workers/batches are retried with fresh agents for still-pending IDs.
All task data and grading artifacts stay in this directory.
Scoring/chart/coverage scripts run only after every answer passes validation.

Completed: 360 relevance + 440 grounding + 835 heldout = 1635; ungraded: 0.
All input hashes remained unchanged; final answer hashes are in run_manifest.json.
Setup: Docker Postgres16 restored dump; rebuilt gaia224v_eval; tests: 13 passed.
Maximum parallel grading workers: 6. Fresh history for each batch; retries on incomplete/failed batches.
The exported mandate evidence strings intentionally cap at7000 characters; supplied text graded as-is.
One out-of-range extra answer was excluded, then graded by its assigned independent worker.
score, charts and coverage commands all exited0 after grading was complete.
Logs: score_summary.txt, charts_summary.txt, coverage_summary.txt.
No system code or documentation prose edited; requested scripts regenerated image/CSV outputs.
Coverage diagnostic flagged possible counterparty-name leakage in22/161 heldout dataset records; data not modified.
