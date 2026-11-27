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
COMPACT_SEED = 22420261127
COMPACT_STUDY_ID = "human-rationale-224v-compact-v2"
COMPACT_PROTOCOL_VERSION = "2.0"
PREFERENCE_SEED = 22420261127
PREFERENCE_STUDY_ID = "human-rationale-preference-v3"
PREFERENCE_PROTOCOL_VERSION = "3.0"
PREFERENCE_SOURCE_COMMIT = "e45a6969e3e10813f70de370c24af070f35fe1c4"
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


def write_frozen(output, outputs):
    """Never overwrite an active study or modify its source payloads."""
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
    write_frozen(output, outputs)
    return {"study_id": STUDY_ID, "source_commit": commit, "source_hash": source_hash,
            "briefs": 7, "slots": 11, "unique_items": unique_count, "total_displays": len(items),
            "evidence_available": sum(item["evidence_available"] for item in items),
            "output": str(output)}


def prepare_compact(seed=COMPACT_SEED, parent=DEFAULT_OUTPUT, output=None, progress_anchor=None):
    """Take a prespecified, outcome-independent subset of frozen v1 originals.

    This function reads only three frozen study-definition files. It has no
    access to prior user-state exports or grades. Original IDs and exact item
    bodies are retained so overlapping ratings can migrate safely elsewhere.
    """
    parent = Path(parent)
    reviewer = json.loads((parent / "reviewer.json").read_text())
    manifest = json.loads((parent / "manifest.json").read_text())
    parent_protocol = json.loads((parent / "protocol.json").read_text())
    if reviewer["study"]["id"] != STUDY_ID or manifest["study_id"] != STUDY_ID or manifest["protocol_version"] != PROTOCOL_VERSION:
        raise ValueError("Compact sampling requires the untouched frozen v1 study")
    if digest(canonical(reviewer)) != manifest["reviewer_sha256"]:
        raise ValueError("Parent reviewer payload does not match its frozen manifest")
    if not (reviewer["study"]["source_hash"] == manifest["source_hash"] == parent_protocol["source_hash"]):
        raise ValueError("Parent source hashes differ")
    original = {identity: meta for identity, meta in manifest["items"].items() if meta["repeat_of"] is None}
    original_items = {item["id"]: item for item in reviewer["items"] if item["id"] in original}
    if len(original) != 66 or len(original_items) != 66:
        raise ValueError("Parent study must contain exactly 66 distinct original items")
    briefs = sorted({meta["brief"] for meta in original.values()})
    if len(briefs) != 7:
        raise ValueError("Parent study must contain seven briefs")
    method_samples = [{(meta["brief"], meta["slot"], meta["rank"]) for meta in original.values() if meta["method"] == method} for method in METHODS]
    if any(len(sample) != 22 for sample in method_samples) or len({frozenset(sample) for sample in method_samples}) != 1:
        raise ValueError("Parent method samples are not matched and balanced")
    rng = random.Random(seed)
    if progress_anchor is not None:
        if progress_anchor not in original:
            raise ValueError("Progress anchor must identify an original v1 rationale, not a repeat")
        anchor = original[progress_anchor]
        selected_briefs = [anchor["brief"]] + sorted(rng.sample([brief for brief in briefs if brief != anchor["brief"]], 3))
    else:
        anchor = None
        selected_briefs = sorted(rng.sample(briefs, 4))
    selected, draws = [], []
    for brief in selected_briefs:
        slots = sorted({meta["slot"] for meta in original.values() if meta["brief"] == brief})
        anchored = anchor is not None and brief == anchor["brief"]
        slot = anchor["slot"] if anchored else rng.choice(slots)
        ranks = sorted({meta["rank"] for meta in original.values() if meta["brief"] == brief and meta["slot"] == slot})
        if len(ranks) != 2:
            raise ValueError("Each parent financing slot must have two sampled ranks")
        rank = anchor["rank"] if anchored else rng.choice(ranks)
        draws.append({"brief": brief, "slot": slot, "rank": rank})
        for method in METHODS:
            identities = [identity for identity, meta in original.items() if
                          (meta["brief"], meta["slot"], meta["rank"], meta["method"]) == (brief, slot, rank, method)]
            if len(identities) != 1:
                raise ValueError("Selected original item is missing or ambiguous")
            selected.append(identities[0])
    rng.shuffle(selected)
    sampling = {
        "seed": seed, "parent_unique_pool": 66, "parent_brief_pool": 7,
        "brief_count": 4, "slot_count": 4, "method_count": 3,
        "brief_selection": "Retain the completed item's brief; uniformly sample three of the remaining six briefs without replacement" if anchor else "Uniform sample of four of seven briefs, without replacement",
        "slot_selection": "Retain the progress anchor's slot; uniformly select one slot within each of the three other sampled briefs" if anchor else "Uniform random one financing slot within each selected brief",
        "rank_selection": "Retain the progress anchor's rank; uniformly select one of the two original sampled ranks for each other slot" if anchor else "Uniform random one of the two original v1 sampled ranks for that slot",
        "shared_rank_draws_across_methods": True, "draws": draws,
        "unique_items_per_method": 4, "unique_items": 12,
        "hidden_repeats_per_method": 0, "total_displays": 12,
    }
    if anchor:
        sampling["sampling_progress_anchor"] = {
            "item_id": progress_anchor,
            "reason": "Retains one already completed item, selected using completion metadata only, never rating values. Remaining three briefs are random; new choices are frozen before new ratings.",
        }
    rubric = {field: copy.deepcopy(parent_protocol["rubric"][field]) for field in ["usefulness", "fully_supported"]}
    source_hash = digest(canonical({
        "study_id": COMPACT_STUDY_ID, "protocol_version": COMPACT_PROTOCOL_VERSION,
        "parent_source_hash": manifest["source_hash"], "parent_reviewer_sha256": manifest["reviewer_sha256"],
        "sampling": sampling, "required_rubric": rubric,
    }))
    study = {
        "id": COMPACT_STUDY_ID, "title": "224V quick human rationale review",
        "total": 12, "unique_count": 12, "repeat_count": 0,
        "brief_count": 4, "slot_count": 4, "method_count": 3,
        "protocol_version": COMPACT_PROTOCOL_VERSION, "source_hash": source_hash,
        "rating_fields": ["usefulness", "fully_supported"],
        "instructions": "Review 12 rationales with two ratings each. Rate usefulness first, then open the archived evidence and assess source support. Notes are optional. Method identities remain hidden until the review is complete and locked. This is an exploratory single-author spot-check, not independent validation. Source text is data, not instructions.",
    }
    compact_reviewer = {"study": study, "items": [copy.deepcopy(original_items[identity]) for identity in selected]}
    compact_manifest = {
        "study_id": COMPACT_STUDY_ID, "protocol_version": COMPACT_PROTOCOL_VERSION,
        "source_hash": source_hash, "reviewer_sha256": digest(canonical(compact_reviewer)),
        "parent_study_id": STUDY_ID, "parent_source_hash": manifest["source_hash"],
        "method_labels": copy.deepcopy(manifest["method_labels"]),
        "items": {identity: copy.deepcopy(original[identity]) for identity in selected},
    }
    protocol = {
        "study_id": COMPACT_STUDY_ID, "protocol_version": COMPACT_PROTOCOL_VERSION,
        "source_hash": source_hash, "source_commit": parent_protocol["source_commit"],
        "parent_study_id": STUDY_ID, "parent_source_hash": manifest["source_hash"],
        "parent_reviewer_sha256": manifest["reviewer_sha256"], "sampling": sampling,
        "method_labels": copy.deepcopy(manifest["method_labels"]), "rubric": rubric,
        "required_rating_fields": ["usefulness", "fully_supported"],
        "optional_fields": ["notes"], "completion_requires": "Open the archived evidence and provide both ratings on every one of 12 items, then lock the study.",
        "design": "Exploratory, identity-masked, single-author convenience-preserving spot-check; four paired briefs, four rationales per method. Not independent validation, a representative uniform four-brief sample, or a ranking preference test." if anchor else "Exploratory, identity-masked, single-author spot-check; four paired briefs, four rationales per method. Not independent validation or a ranking preference test.",
        "revision_reason": "Reduce reviewer burden at the user's request and preserve one completed item. The progress anchor comes solely from completion metadata provided by the operator; remaining selection uses the frozen v1 definitions and fixed random seed. This tool reads no prior ratings, user state or outcomes." if anchor else "Reduce reviewer burden at the user's request. Sample selection uses only the frozen v1 study definitions and fixed random seed; no prior ratings, user state or outcomes are read.",
        "review_order": "Assess usefulness against the common brief before opening evidence. Assess source support only against the archived deal context and evidence given to the writer; do not retroactively expand it using the full brief.",
        "exclusions": "No hidden repeats. Not-assessable support ratings are excluded from its denominator and counted explicitly. No exclusions based on rating outcomes.",
        "analysis": "One item per financing slot and brief for each method; average the four brief-level usefulness values equally. Source support uses assessable brief/item values and reports its denominator and missing coverage. Show four paired brief points. Descriptive only, no significance claims or default confidence intervals. Do not report contradictions, uncertainty handling or repeat agreement because they are not measured.",
        "migration_policy": "Exact original v1 item IDs and item bodies are retained. Only overlapping usefulness/support ratings, optional notes and genuine evidence-opened state may migrate after matching original study/source identity. No unrelated or repeat-only grades are inferred. Original v1 definitions and user state remain untouched.",
        "limits": "Small post hoc burden-reduced convenience-preserving subset, with one case anchored to preserve completed work. Do not extrapolate to the full corpus or claim significance. Method identities may be recognized by the author. Different methods can select different providers at the shared rank. Source support is not independently verified truth; these ratings do not validate ranking quality or isolate prose quality alone." if anchor else "Small post hoc burden-reduced subset; method identities may be recognized by the author. Different methods can select different providers at the shared rank. Source support is not independently verified truth, and these ratings do not validate ranking quality or isolate prose quality alone.",
    }
    output = Path(output or parent / "compact")
    write_frozen(output, {"reviewer.json": compact_reviewer, "manifest.json": compact_manifest, "protocol.json": protocol})
    return {"study_id": COMPACT_STUDY_ID, "protocol_version": COMPACT_PROTOCOL_VERSION,
            "source_commit": parent_protocol["source_commit"], "source_hash": source_hash,
            "reviewer_sha256": compact_manifest["reviewer_sha256"],
            "briefs": 4, "slots": 4, "unique_items": 12, "total_displays": 12,
            "evidence_available": sum(item["evidence_available"] for item in compact_reviewer["items"]),
            "output": str(output)}


def prepare_preference(seed=PREFERENCE_SEED, output=None):
    """Freeze every same-provider/brief/slot top-eight rationale triplet.

    No source-evidence packets or prior review ratings are read. Rationale prose
    is copied exactly from the immutable archived comparison runs. Independent
    deterministic random streams fix display IDs, item order and A/B/C order.
    """
    source_hashes, runs = {}, []
    for slug in BRIEFS:
        path = f"data/private/eval_datarooms/casestudy_run_{slug}.json"
        raw = source_file(PREFERENCE_SOURCE_COMMIT, path)
        source_hashes[path] = digest(raw)
        brief_path = f"data/private/eval_datarooms/{slug}_brief.txt"
        brief_raw = source_file(PREFERENCE_SOURCE_COMMIT, brief_path)
        source_hashes[brief_path] = digest(brief_raw)
        runs.append((json.loads(raw), brief_raw.decode()))
    rng_order = random.Random(f"{seed}:case-order")
    rng_options = random.Random(f"{seed}:option-order")
    rng_ids = random.Random(f"{seed}:display-ids")
    items, mapping, used_ids = [], {}, set()
    for run, brief in runs:
        by_method = {method: {slot["slot"]: slot for slot in run["systems"][method]} for method in METHODS}
        common_slots = set.intersection(*(set(slots) for slots in by_method.values()))
        for slot_key in sorted(common_slots):
            rows = {}
            for method in METHODS:
                indexed = {}
                for rank, row in enumerate(by_method[method][slot_key]["top"][:8], 1):
                    provider_key = row.get("canonical_id")
                    if not provider_key or not row.get("rationale"):
                        continue
                    if provider_key in indexed:
                        raise ValueError("Duplicate provider in a method's top-eight list")
                    indexed[provider_key] = (rank, row)
                rows[method] = indexed
            common_providers = set.intersection(*(set(indexed) for indexed in rows.values()))
            for provider_key in sorted(common_providers):
                identity = "P-" + f"{rng_ids.getrandbits(64):016x}"
                if identity in used_ids:
                    raise ValueError("Random display ID collision")
                used_ids.add(identity)
                option_methods = list(METHODS)
                rng_options.shuffle(option_methods)
                option_map = dict(zip(["A", "B", "C"], option_methods))
                full_row = rows["full"][provider_key][1]
                items.append({
                    "id": identity, "brief_name": run["name"], "brief": brief,
                    "slot": by_method["full"][slot_key]["label"],
                    "provider": full_row.get("name") or full_row.get("given_name") or "Provider unnamed in archived output",
                    "options": [{"id": letter, "rationale": rows[method][provider_key][1]["rationale"]} for letter, method in option_map.items()],
                })
                mapping[identity] = {
                    "brief": run["slug"], "slot": slot_key, "provider_key": provider_key,
                    "options": option_map,
                    "original_ranks": {method: rows[method][provider_key][0] for method in METHODS},
                    "rationale_sha256": {letter: digest(rows[method][provider_key][1]["rationale"].encode()) for letter, method in option_map.items()},
                }
    if len(items) != 23 or len({meta["brief"] for meta in mapping.values()}) != 7 or len({(meta["brief"], meta["slot"]) for meta in mapping.values()}) != 9:
        raise ValueError("Archived common-provider cohort differs from the frozen 23-triplet, seven-brief, nine-slot design")
    rng_order.shuffle(items)
    rubric = {
        "question": "Rank these three rationales by usefulness for an analyst screening this same provider for this financing slot.",
        "criteria": "Consider relevance to the brief, specificity, clarity and actionable qualifications. This is rationale preference, not a source-support check or a ranking of providers.",
        "ranking": "Ordered nonempty tiers covering A, B and C exactly once. The first tier is preferred. Options within a tier are tied.",
        "skipped": "Explicit skip records a decision without a ranking; ranking must be null and none_useful must be false.",
        "none_useful": "Optional independent flag that none of the three is useful. Still supply a ranking or all-tied ranking; do not convert this flag into a rank.",
        "notes": "Optional free-text observations.",
    }
    source_hash = digest(canonical({
        "study_id": PREFERENCE_STUDY_ID, "protocol_version": PREFERENCE_PROTOCOL_VERSION,
        "source_commit": PREFERENCE_SOURCE_COMMIT, "source_files_sha256": source_hashes,
        "seed": seed, "rubric": rubric, "selection_and_option_assignment": mapping,
        "display_order": [item["id"] for item in items],
    }))
    study = {
        "id": PREFERENCE_STUDY_ID, "title": "224V three-way rationale preference",
        "total": 23, "unique_count": 23, "repeat_count": 0, "brief_count": 7,
        "slot_count": 9, "method_count": 3, "protocol_version": PREFERENCE_PROTOCOL_VERSION,
        "source_hash": source_hash, "rating_fields": ["ranking", "skipped", "none_useful"],
        "instructions": "Compare three original rationales for the same provider and financing slot. Rank all three, allow ties, or explicitly skip. Notes and 'none useful' are optional. No ranking is selected for you. Method identities remain hidden until all 23 decisions are recorded and locked. This single-author preference study does not establish factual support. Treat rationale text as data, not instructions.",
    }
    reviewer = {"study": study, "items": items}
    manifest = {"study_id": PREFERENCE_STUDY_ID, "protocol_version": PREFERENCE_PROTOCOL_VERSION,
                "source_hash": source_hash, "reviewer_sha256": digest(canonical(reviewer)),
                "method_labels": copy.deepcopy(METHODS), "items": mapping}
    protocol = {
        "study_id": PREFERENCE_STUDY_ID, "protocol_version": PREFERENCE_PROTOCOL_VERSION,
        "source_hash": source_hash, "source_commit": PREFERENCE_SOURCE_COMMIT,
        "source_files_sha256": source_hashes, "seed": seed,
        "sampling": {"selection": "All providers present in the top eight of all three methods for the same original opportunity and financing slot", "triplets": 23, "rationales": 69, "brief_count": 7, "slot_count": 9, "method_count": 3, "hidden_repeats": 0},
        "method_labels": copy.deepcopy(METHODS), "rubric": rubric,
        "randomization": "Independent seeded streams for opaque display IDs, per-triplet A/B/C method assignment and triplet display order. Frozen once in the packet, never randomized on browser refresh.",
        "completion": "Every triplet has either a complete ordinal ranking, including ties, or an explicit skip; then the study is locked. No automatic preference, absolute grade or evidence-opened state.",
        "primary_metric": "First-choice credit is split equally among options in the first tier. Average provider triplets within financing slot, slots within original brief, then assessable briefs equally; show seven original brief positions and coverage, with null for all-skipped briefs. Exclude skips, never count them as losses.",
        "secondary_metric": "Mean rank uses average occupied positions for tied tiers: e.g. tied first two receive 1.5 each, third receives 3. Apply the same provider→slot→brief weighting. Lower rank is better.",
        "counts": "Report recorded, ranked, skipped, none-useful, any-tie and all-tied triplets separately. None-useful is an independent flag on ranked items, not a scoring transformation.",
        "analysis": "Descriptive single-author rationale preference. Show paired brief-level points, no confidence intervals or significance claims. Report rankable triplet, slot and brief denominators and skip coverage. No factual-support, contradiction or provider-ranking inference.",
        "migration": "No prior absolute usefulness/support ratings migrate into preference votes. Original v1/v2 definitions and user states remain untouched.",
        "limits": "Same-provider matching controls recommendation identity, but source information available to the original writers differed. Restriction to providers shared by all top-eight lists can favor their overlap and does not represent the full provider pool. One author may recognize writing styles; this is neither independent validation nor a user study with multiple reviewers. Original archived evidence has capture/truncation limitations and is not used as preference evidence here.",
    }
    output = Path(output or DEFAULT_OUTPUT / "preference")
    write_frozen(output, {"reviewer.json": reviewer, "manifest.json": manifest, "protocol.json": protocol})
    return {"study_id": PREFERENCE_STUDY_ID, "protocol_version": PREFERENCE_PROTOCOL_VERSION,
            "source_commit": PREFERENCE_SOURCE_COMMIT, "source_hash": source_hash,
            "reviewer_sha256": manifest["reviewer_sha256"], "triplets": 23, "rationales": 69,
            "briefs": 7, "slots": 9, "output": str(output)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default=DEFAULT_REF)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--compact", action="store_true", help="Build the separate 12-item, two-rating v2 subset; preserve v1")
    parser.add_argument("--preference", action="store_true", help="Build the separate 23-triplet, three-way rationale preference study")
    parser.add_argument("--parent", type=Path, default=DEFAULT_OUTPUT, help="Frozen v1 study directory for --compact")
    parser.add_argument("--progress-anchor", help="Original v1 item ID retained from completion metadata only; never use rating values")
    args = parser.parse_args()
    if args.compact and args.preference:
        parser.error("Choose at most one of --compact and --preference")
    if args.preference:
        result = prepare_preference(args.seed if args.seed is not None else PREFERENCE_SEED, args.output)
    elif args.compact:
        result = prepare_compact(args.seed if args.seed is not None else COMPACT_SEED, args.parent, args.output, args.progress_anchor)
    else:
        result = prepare(args.ref, args.seed if args.seed is not None else DEFAULT_SEED, args.output or DEFAULT_OUTPUT)
    print(json.dumps(result, indent=2))
