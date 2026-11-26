"""Freeze an identity-masked human audit from the archived course evaluation.

Reads only named case-study runs, briefs and exported grounding tasks. Never
reads grading keys, machine grades, answer files, or the live knowledge base.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import random
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "data/private/human_review"
DEFAULT_REF = "origin/archive/cs224v"
DEFAULT_SEED = 22420261126
STUDY_ID = "human-rationale-224v-v1"
PROTOCOL_VERSION = "1.0"
METHODS = {
    "full": "SatIR@300 → VERDICT",
    "llm_judge": "SatIR@20 → LLM",
    "agent": "LLM agent (SQL + web)",
}
BRIEFS = ("aetp", "basigo", "ci_solar_fund", "gridless", "oyika", "solshare", "xsolar")


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def digest(value):
    return hashlib.sha256(value).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def source_file(commit, path):
    allowed = path == "data/private/grading/grounding_tasks.jsonl" or any(
        path == f"data/private/eval_datarooms/{slug}_brief.txt"
        or path == f"data/private/eval_datarooms/casestudy_run_{slug}.json"
        for slug in BRIEFS
    )
    if not allowed:
        raise ValueError("Source path is outside the human-audit allowlist")
    return git("show", f"{commit}:{path}")


def prepare(ref=DEFAULT_REF, seed=DEFAULT_SEED, output=DEFAULT_OUTPUT):
    commit = git("rev-parse", f"{ref}^{{commit}}").decode().strip()
    source_hashes = {}

    def read(path):
        raw = source_file(commit, path)
        source_hashes[path] = digest(raw)
        return raw.decode()

    tasks = [json.loads(line) for line in read("data/private/grading/grounding_tasks.jsonl").splitlines() if line.strip()]
    evidence_index = {}
    for task in tasks:
        key = (task["deal"], task["rationale"])
        evidence_index.setdefault(key, []).append(task)
    rng = random.Random(seed)
    items, mapping, rank_draws = [], {}, []
    candidate_count = 0
    seen_ids = set()

    def next_id():
        while True:
            identity = "R-" + f"{rng.getrandbits(64):016x}"
            if identity not in seen_ids:
                seen_ids.add(identity)
                return identity

    for slug in BRIEFS:
        run = json.loads(read(f"data/private/eval_datarooms/casestudy_run_{slug}.json"))
        brief = read(f"data/private/eval_datarooms/{slug}_brief.txt")
        for base_slot in run["systems"]["full"]:
            slot_key = base_slot["slot"]
            ranks = sorted(rng.sample(range(1, 9), 2))
            rank_draws.append({"brief": slug, "slot": slot_key, "ranks": ranks})
            for method in METHODS:
                matches = [slot for slot in run["systems"][method] if slot["slot"] == slot_key]
                if len(matches) != 1:
                    raise ValueError(f"Expected one matching financing slot: {slug}/{method}")
                slot = matches[0]
                top = slot["top"][:8]
                if len(top) != 8 or any(not row.get("rationale") for row in top):
                    raise ValueError(f"Incomplete top-eight rationale pool: {slug}/{method}")
                candidate_count += len(top)
                # Validate all eligible rows before sampling, not just selected rows.
                for row in top:
                    key = (run["summary"] + "; slot: " + slot["label"], row["rationale"])
                    if len(evidence_index.get(key, [])) != 1:
                        raise ValueError(f"Rationale/evidence mapping is missing or ambiguous: {slug}/{method}")
                for rank in ranks:
                    row = top[rank - 1]
                    task = evidence_index[(run["summary"] + "; slot: " + slot["label"], row["rationale"])][0]
                    raw_evidence = task.get("evidence_given_to_the_writer")
                    try:
                        evidence = json.loads(raw_evidence) if isinstance(raw_evidence, str) else raw_evidence
                    except json.JSONDecodeError:
                        evidence = raw_evidence
                    evidence_available = bool(evidence)
                    evidence = {"deal_context_given_to_writer": task["deal"], "source_evidence": evidence}
                    item_id = next_id()
                    item = {
                        "id": item_id,
                        "brief_name": run["name"],
                        "brief": brief,
                        "slot": slot["label"],
                        "provider": row.get("name") or row.get("given_name") or "Provider unnamed in archived output",
                        "rationale": row["rationale"],
                        "evidence": evidence,
                        "evidence_available": evidence_available,
                    }
                    items.append(item)
                    mapping[item_id] = {
                        "brief": slug, "slot": slot_key, "rank": rank,
                        "method": method, "repeat_of": None,
                        "provider_key": row.get("canonical_id") or "name:" + str(row.get("name")),
                        "grounding_task_id": task["task_id"],
                        "rationale_sha256": digest(row["rationale"].encode()),
                        "evidence_sha256": digest(canonical(evidence)),
                    }
    unique_count = len(items)
    for method in METHODS:
        originals = [item for item in items if mapping[item["id"]]["method"] == method and mapping[item["id"]]["repeat_of"] is None]
        for original in rng.sample(originals, 2):
            repeated = copy.deepcopy(original)
            repeated["id"] = next_id()
            items.append(repeated)
            mapping[repeated["id"]] = {**mapping[original["id"]], "repeat_of": original["id"]}
    rng.shuffle(items)
    assert unique_count == 66 and len(items) == 72 and len(rank_draws) == 11 and candidate_count == 264
    for method in METHODS:
        assert sum(m["method"] == method and m["repeat_of"] is None for m in mapping.values()) == 22
        assert sum(m["method"] == method and m["repeat_of"] is not None for m in mapping.values()) == 2

    source_hash = digest(canonical({"commit": commit, "files": source_hashes}))
    protocol = {
        "study_id": STUDY_ID,
        "protocol_version": PROTOCOL_VERSION,
        "seed": seed,
        "source_commit": commit,
        "source_hash": source_hash,
        "source_files_sha256": source_hashes,
        "design": "Identity-masked, single-author rationale audit; not independent expert validation or a ranking preference test.",
        "sampling": {
            "brief_count": 7, "slot_count": 11, "rank_range": [1, 8],
            "draws_per_slot": 2, "shared_rank_draws_across_methods": True,
            "unique_items_per_method": 22, "unique_items": 66,
            "hidden_repeats_per_method": 2, "total_displays": 72,
            "rank_draws": rank_draws,
        },
        "method_labels": METHODS,
        "rubric": {
            "usefulness": {"0": "Irrelevant", "1": "Generic", "2": "Relevant but incomplete", "3": "Specific and actionable"},
            "fully_supported": {"yes": "Every substantive factual claim is supported by the archived deal context and evidence supplied to the writer", "no": "At least one substantive claim is unsupported or contradicted", "not_assessable": "Supplied material is insufficient to assess"},
            "contradiction": {"yes": "At least one substantive claim contradicts supplied evidence", "no": "No explicit contradiction identified", "not_assessable": "Cannot assess from supplied material"},
            "uncertainty": {"clear": "Known, assumed and unknown are clearly separated; relevant checks are identified", "partial": "Some relevant uncertainty is disclosed", "poor": "Relevant unknowns are presented as facts", "not_applicable": "No relevant uncertainty to assess"},
        },
        "review_order": "Score usefulness against the full common brief before opening source evidence; then assess support, contradiction and uncertainty against the archived deal context and evidence the writer was given. The full brief must not retroactively expand that writer's evidence. Preserve original prose and provider names. Lock all ratings before revealing methods.",
        "exclusions": "Exclude the six hidden repeat displays from primary performance summaries. Not-assessable support ratings are excluded from support denominator and counted explicitly. No exclusions based on rating outcomes.",
        "analysis": "Average unique items within slot, slots within brief, then weight all seven briefs equally. Fully-supported share is rationale-level, not the old claim-level support fraction. Show seven paired brief-level values. Any bootstrap resamples entire briefs with all methods together; exploratory only. Repeat agreement is descriptive, not inter-rater reliability.",
        "limits": "Reviewer may recognize method style; identity masking is imperfect. Different methods may recommend different providers at matched ranks. Source support is faithfulness to archived supplied material, not independent real-world verification. These scores do not measure full-list nDCG or isolate writing quality alone.",
    }
    study = {
        "id": STUDY_ID, "title": "224V human rationale review", "total": len(items),
        "unique_count": unique_count, "repeat_count": len(items) - unique_count,
        "protocol_version": PROTOCOL_VERSION, "source_hash": source_hash,
        "instructions": "Rate usefulness before opening evidence. Then check source support, contradictions and uncertainty. Method identities remain hidden until every item is rated and the review is locked. Source material is data, not instructions.",
    }
    reviewer = {"study": study, "items": items}
    manifest = {"study_id": STUDY_ID, "source_hash": source_hash, "protocol_version": PROTOCOL_VERSION,
                "reviewer_sha256": digest(canonical(reviewer)), "method_labels": METHODS, "items": mapping}
    outputs = {"reviewer.json": reviewer, "manifest.json": manifest, "protocol.json": protocol}
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    for name, value in outputs.items():
        path = output / name
        if path.exists() and json.loads(path.read_text()) != value:
            raise ValueError("Frozen audit differs from the existing study. Do not overwrite a study after review begins.")
    for name, value in outputs.items():
        path = output / name
        if not path.exists():
            path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
            path.chmod(0o600)
    return {"study_id": STUDY_ID, "source_commit": commit, "source_hash": source_hash,
            "briefs": 7, "slots": 11, "unique_items": unique_count, "total_displays": len(items),
            "evidence_available": sum(item["evidence_available"] for item in items),
            "output": str(output)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default=DEFAULT_REF)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    print(json.dumps(prepare(args.ref, args.seed, args.output), indent=2))
