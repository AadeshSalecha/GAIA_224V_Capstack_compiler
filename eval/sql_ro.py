"""Read-only SQL for offline agent workers: the agent baseline's run_sql tool (eval/baselines.run_sql) as a command.

  .venv/bin/python eval/sql_ro.py --db eval --task "<task_id>" "select ..."
  .venv/bin/python eval/sql_ro.py --db main --task "<task_id>" --hide "name1|name2" "select ..."

Same rules as the API agent: a READ ONLY transaction, a 10-second timeout, at most 200 rows, the BLOCKED tables, and rows
naming a hidden company withheld. Prints the result as JSON, cut at 15,000 characters as the agent's tool result was.
With --task (as the task's printed command has), each query and its result are logged to
data/private/llm_tasks/sql_log/<task>.jsonl, at most 12 queries per task are run, and the task's own database and hidden
names are enforced. --db eval asserts the evaluation copy (gaia224v_eval).
"""
import argparse, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", choices=["eval", "main"], required=True)
    ap.add_argument("--hide", default="", help="'|'-separated names; result rows mentioning one are withheld")
    ap.add_argument("--task", help="task_id: log the query and enforce the task's budget, database and hidden names")
    ap.add_argument("query")
    a = ap.parse_args()
    if a.db == "main":
        os.environ["EVAL_USE_MAIN"] = "1"
    else:
        os.environ.pop("EVAL_USE_MAIN", None)
    sys.path.insert(0, HERE)
    import evaldb  # noqa: F401  (points capstack.db at the right database)
    import offline
    hide = [h.strip().lower() for h in a.hide.split("|") if h.strip()]
    log = None
    if a.task:
        stage = a.task.split("/")[0]
        p = os.path.join(offline.stage_dir(stage), "tasks.jsonl")
        task = next((t for t in offline.load_tasks(p) if t["task_id"] == a.task), None) if os.path.exists(p) else None
        if task is None:
            raise SystemExit(f"ERROR: unknown task {a.task!r}")
        if task.get("db") and task["db"].endswith("_eval") != (a.db == "eval"):
            raise SystemExit(f"ERROR: this task uses the database {task['db']}; use the task's SQL COMMAND as printed")
        hide = list(dict.fromkeys(hide + [h.lower() for h in task.get("hide") or []]))
        log = os.path.join(offline.SQL_LOG, offline.safe(a.task) + ".jsonl")
        used = sum(1 for l in open(log) if l.strip()) if os.path.exists(log) else 0
        if used >= offline.AGENT_QUERY_BUDGET:
            print(json.dumps({"error": f"Query budget used up: {used} of {offline.AGENT_QUERY_BUDGET} queries for this task. Give your final answer."}))
            return
    import baselines as bl
    from capstack.db import connect
    with connect() as c:
        name = c.info.dbname
    if a.db == "eval":
        assert name.endswith("_eval"), f"--db eval but connected to {name}"
    else:
        assert not name.endswith("_eval"), f"--db main but connected to {name}"
    bl.HIDE = hide
    res = bl.run_sql(a.query)
    if log:
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "a") as f:
            f.write(json.dumps({"query": a.query, "result": res, "db": name, "at": time.strftime("%Y-%m-%dT%H:%M:%S")}, default=str) + "\n")
    print(json.dumps(res, default=str)[:15000])


if __name__ == "__main__":
    main()
