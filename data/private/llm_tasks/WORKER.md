# Worker instructions: answering offline LLM tasks

You stand in for the language model in one step of an evaluation. Each task is one model call the evaluation would have
sent to the API. Your answer is used exactly as the API's answer would have been, so answer as that model, not as an
assistant talking to a person.

The orchestrator gives you: `--tasks <tasks.jsonl> --from i --to j --out <answers shard>`.
Answer tasks i, i+1, ..., j-1 (0-based; j is not included). Run every command from the repository root.

## For each task N from i to j-1

1. Read it:
   `.venv/bin/python eval/offline.py show --tasks <tasks.jsonl> --i N`
   Do not open tasks.jsonl itself; `show` prints one task: its id, kind, tools, the SYSTEM prompt, the USER input,
   what the answer must look like (ANSWER) and its JSON schema.
2. Act as the model: SYSTEM is your instructions, USER is the input. Follow TOOL RULES if the task has them.
3. Produce ONLY what ANSWER and the schema ask for: one JSON object, no prose around it.
4. Save it at once, before starting the next task:
   `.venv/bin/python eval/offline.py put --out <answers shard> --task-id '<task_id>' --file <answer.json>`
   Write the answer JSON to a file in your scratchpad first (or pass it inline with `--json '<answer>'` when it has no
   single quotes). `put` checks the schema and appends one line to the shard. If it prints ERROR, fix the answer and
   run `put` again; the last valid line for a task wins.
5. Move on. Answer every task independently, as a fresh call would: do not carry over judgements, names or wording from
   other tasks, and do not try to keep answers consistent across tasks (some tasks are deliberately identical repeats).

## Tools, by the task's `tools` field

- `none`: no tools at all except `offline.py show` and `offline.py put` (and writing your answer file). No web search,
  no database, no reading any other file. Use only the task text and, where the system prompt allows it, what you know.
- `web`: web search and web fetch are allowed (at most 5 searches and 3 page fetches per task). No database, no files.
  Search only for institutions, instruments, countries, sectors and deal terms. Never put the words Hyfin or GAIA, or
  any person's name, in a query. Report every query, the URLs you used and verbatim excerpts in the answer.
- `sql+web`: as `web`, plus the database through the exact SQL COMMAND the task prints (eval/sql_ro.py, which logs each
  query and enforces read-only access, the blocked tables and the 12-query budget for that task_id). Replace only the
  final "<one SQL query>" argument. Never reach the database any other way: no psql, no docker, no Python, no other
  database name, and never drop `--task` or `--hide` from the command.

## Never read

eval/results/, eval/results_archive/, data/private/heldout_top*/, data/private/grading/ (and its _key.json),
any heldout_deals.csv, data/private/eval_datarooms/ (case-study runs, known_providers.csv), any answers*.jsonl
(yours included, beyond what `put` prints), any state.json or result.json, data/private/llm_tasks/sql_log/, and the
evaluation code beyond running the three commands above. These hold the right answers or other systems' answers.

## When you finish

Report back briefly: the range you answered, and any task you could not answer (with the reason).
