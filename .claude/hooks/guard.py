#!/usr/bin/env python3
"""PreToolUse guard. Denies edits to files that must never be hand-edited, and asks before any write to Supabase.

Supabase holds Hyfin's production data. Writes are allowed only as steps of the approved sync-back plan
(docs/07_sync_back.md), so each one is put to the person for confirmation. Read-only queries pass."""
import json, re, sys

WRITE_SQL = re.compile(r"\b(insert|update|delete|drop|alter|truncate|create|grant|revoke|comment\s+on|copy\s+\S+\s+from|pg_restore)\b", re.I)
SUPABASE = re.compile(r"SUPABASE_DB_URL|supabase\.(co|com)\b", re.I)
RISKY_MCP = ("apply_migration", "merge_branch", "delete_branch", "reset_branch", "rebase_branch", "restore_project",
             "pause_project", "create_project", "deploy_edge_function", "create_edge_function_secret")
PROTECTED = [
    (re.compile(r"(^|/)data/snapshot/"), "Raw GAIA snapshots are kept verbatim; the script that exported them is archived (archive/export_snapshot.py)."),
    (re.compile(r"(^|/)data/db/"), "The database dump is written by pg_dump (see the local-db skill), never edited by hand."),
    (re.compile(r"(^|/)eval/results/heldout_deals\.csv$"), "The held-out test set is frozen; changing it breaks comparison across engines. Ask the owner."),
    (re.compile(r"(^|/)\.env$"), "Secrets live in .env and the environment's settings; do not edit them. Ask the owner."),
]


def decide(decision, reason):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision,
                                             "permissionDecisionReason": reason}}))
    sys.exit(0)


ev = json.load(sys.stdin)
tool, inp = ev.get("tool_name", ""), ev.get("tool_input", {}) or {}

if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
    path = inp.get("file_path") or inp.get("notebook_path") or ""
    for pat, reason in PROTECTED:
        if pat.search(path):
            decide("deny", reason)

elif tool == "Bash":
    cmd = inp.get("command", "")
    if re.search(r"git\s+add\b.*(\s-f\b|--force).*\.env\b", cmd):
        decide("deny", "Never commit .env: it holds the Supabase and API credentials.")
    if SUPABASE.search(cmd) and WRITE_SQL.search(cmd):
        decide("ask", "This command looks like a write to Supabase (production). Confirm it is a step of the approved sync-back plan in docs/07_sync_back.md and that a backup exists.")

elif "upabase" in tool:
    name = tool.rsplit("__", 1)[-1]
    if name in RISKY_MCP:
        decide("ask", f"Supabase {name} changes the production project. Confirm it is part of the approved sync-back plan.")
    if name == "execute_sql" and WRITE_SQL.search(inp.get("query", "")):
        decide("ask", "This SQL writes to Supabase (production). Confirm it is a step of the approved sync-back plan and that a backup exists.")

sys.exit(0)
