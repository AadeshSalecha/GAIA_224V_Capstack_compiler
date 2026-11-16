# Grading guide for Codex (a non-Claude judge)

**Who this is for:** an OpenAI Codex agent, pointed at this repository by the project owner.

**Why a GPT judge.** Every system under test uses Claude models: the pipeline's intake and explanations, the `llm_judge` baseline, and the new web, RAG and agent baselines. Until now the grader was also Claude (Sonnet 5.5). A grader from the same family may share the systems' blind spots, or prefer text written in its own style. Your job is to re-grade the same items with a GPT model, so that the results in `docs/REPORT.md` sections 8.5 and 8.6 (and the new graded held-out test) do not depend on Claude grading Claude.

You only grade. Do not run, change or "improve" any system, and do not edit anything outside `data/private/grading/`.

## What to read

- `docs/REPORT.md` sections 1, 2 and 8: what the project is and how it is evaluated. Optional, for context.
- `eval/gpt_grading.py`: the script that wrote your tasks and will score your answers. Read its docstring.
- Your input: `data/private/grading/*_tasks.jsonl`.

**Do not open `data/private/grading/_key.json`.** It records which system proposed each item, and the grading is meant to be blind. For the same reason, do not open these:

- `eval/results/*grades*.csv`
- `eval/results/grounding.csv`
- `data/private/eval_datarooms/casestudy_run_*.json`

## The three task files

Each line is one self-contained JSON task with a `task_id` and an `instructions` field. **Follow `instructions` exactly; they are the rubric.** It is the same rubric the Claude grader used, so the two graders can be compared.

| File | Task | What you write per task |
|---|---|---|
| `relevance_tasks.jsonl` | A data-room deal brief, the capital-stack slot to fill, and one provider's record and recorded mandate evidence. How plausible is it that this provider would fill the slot? | `{"task_id", "grade": 0-3, "reason": "<one sentence>"}` |
| `grounding_tasks.jsonl` | A short written rationale, the deal, and the evidence the rationale's writer was given. Is every claim supported by that evidence? | `{"task_id", "n_claims", "n_supported", "n_contradicted", "unsupported_examples": [<up to 3 verbatim claims>]}` |
| `heldout_tasks.jsonl` | Same as relevance, but the "deal" is a one-line description of a real past financing (country, instrument, amount). | `{"task_id", "grade": 0-3, "reason": "<one sentence>"}` |

`heldout_tasks.jsonl` may be empty if the held-out top-10 lists have not been saved yet. Grade whatever is there.

## How to grade

**Write answers** to `data/private/grading/<type>_answers.jsonl` (`relevance_answers.jsonl`, `grounding_answers.jsonl`, `heldout_answers.jsonl`). Write one JSON object per line, one line per task, keeping the `task_id`. The files must be valid JSONL. `n_supported + n_contradicted` must not exceed `n_claims`.

**Preferred route:** write a small script that sends each task to a GPT model through the OpenAI API, with structured output matching the schema above.

- Use the task's `instructions` as the system message and the rest of the task as the user message.
- Use the same model and settings for every task. Use the strongest GPT model the project owner has access to, with medium reasoning effort if the model supports it.
- Record the model name and settings in `data/private/grading/README.txt`.
- Run with modest parallelism and retry on errors.
- Make it resumable: skip task_ids already present in the answers file.

**Fallback, if no API access:** grade the tasks yourself in batches of about 20, appending to the answers file after each batch.

**Rules for both routes:**

- **No web search or browsing while grading.** The Claude grader used only the task text plus its own knowledge of the institutions. Using the web would change the test.
- **Grade each task on its own.** Do not compare providers within a slot, and do not try to guess which system proposed one.
- **Grounding counts claims against the evidence given, not against the world.** A claim that is true but absent from the evidence is unsupported. A claim the evidence contradicts is contradicted.
- **Providers with `"note": "not in the database"`** were named by a web-search baseline and have no record. Grade them on what you know about the institution.
- **Keep data local.** The content is proprietary deal data. Send it only to the OpenAI model doing the grading, and to nothing else: no gists, no uploads, no logs outside this folder.

## Check and hand back

Run this from the repository root (the database must be running: `./scripts/run.sh` or `docker compose up -d`):

```bash
.venv/bin/python eval/gpt_grading.py score
```

It writes the following and prints a summary:

- `eval/results/gpt_casestudy_grades.csv`
- `eval/results/gpt_casestudy_metrics.csv`
- `eval/results/gpt_grounding.csv`
- `eval/results/gpt_heldout_graded.csv`

The summary covers mean grade, precision@10 and nDCG@10 per system, grounding per system, agreement with the earlier Claude grader (exact match, within one grade, quadratic-weighted kappa), and for held-out deals a sanity check: how often the true historical investor was graded 2 or higher.

When done, report three things to the project owner:

1. The model and settings used.
2. The task counts, and any task you could not grade, with the reason.
3. The printed summary.

Do not edit the report; the owner will.

## Order of operations, for the project owner

1. Run the systems first, so every system's output is in the pool: the new baselines and the re-run of `llm_judge` (`eval/heldout.py --save-top 20 ...`, `eval/casestudy.py` for the missing systems).
2. `.venv/bin/python eval/gpt_grading.py export`. This rewrites the task files and the key. Answers from an earlier export do not carry over, because task_ids are renumbered.
3. Point Codex at this file.
4. `.venv/bin/python eval/gpt_grading.py score`.
