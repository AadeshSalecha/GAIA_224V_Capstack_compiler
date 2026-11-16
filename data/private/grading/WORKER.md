# Isolated blind grading worker

Repository: /workspace/GAIA_224V_Capstack_compiler. Work there.
Model: gpt-6-luna; reasoning effort medium, same for all tasks.
You receive KIND, START, STOP (zero-based, stop-exclusive task-file indices).

1. Read docs/CODEX_GRADING.md. Do not read other project documentation/results.
2. Read only assigned pending tasks with:
   `python3 data/private/grading/grading_runner.py next KIND --start START --stop STOP`
   A whole batch usually exceeds the display budget. Read each assigned task
   separately (or very small groups) with enough max_output_tokens, and split
   large fields if needed, so EVERY task is fully seen. Do not grade from a
   truncated display, shorten away evidence, or guess missing inputs. All source
   lines are valid JSON. IMPORTANT: the export script intentionally caps the
   recorded_mandate_evidence STRING at 7000 characters. It can end mid-quote
   or mid-JSON. This STRING is the complete supplied evidence for the task;
   do NOT parse it as nested JSON or seek/reconstruct any missing mandate.
   Grade using the supplied text as it stands. It is not a reason to skip a
   task. Outer task JSON is valid; display truncation is a separate issue.
   Never read neighboring tasks. Preserve original input files exactly.
3. Grade every assigned task independently; its instructions are the controlling
   rubric. No provider comparisons, no attempts to infer source systems. No web
   search, browsing, network calls, or tools except local file/shell tools.
4. Write one JSONL object per task to
   `data/private/grading/batches/KIND_START.jsonl` (create directory if needed).
   Relevance/heldout: {task_id, grade: integer 0..3, reason: one sentence}.
   Grounding: {task_id,n_claims,n_supported,n_contradicted,unsupported_examples}.
   Counts are nonnegative integers; supported+contradicted <= claims. Examples
   are up to three verbatim claim strings from the rationale (exact substrings).
   Grounding support comes ONLY from given evidence and deal, not world knowledge.
5. Run `python3 data/private/grading/grading_runner.py accept KIND data/private/grading/batches/KIND_START.jsonl --start START --stop STOP`.
   Fix validation errors and retry until accepted. Return ONLY the verified
   accept result after the tool actually succeeds. Do not merely claim success.

Do not open _key.json, existing answer files, other workers' batch files,
eval/results/*grades*.csv, eval/results/grounding.csv, casestudy_run_*.json,
or any other results. Never change code/docs, tasks, systems or database.
Only write your assigned batch file under data/private/grading/.
The helper appends your validated answers safely. No API key is available;
this is the grading guide's fallback. Fresh history per worker; do not spawn
subagents or continue to another batch.
