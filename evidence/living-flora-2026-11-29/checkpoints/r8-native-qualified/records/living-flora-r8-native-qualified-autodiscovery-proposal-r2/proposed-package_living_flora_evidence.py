#!/usr/bin/env python3
"""Stage one immutable, topic-only Living Flora evidence checkpoint.

This tool reads local evidence and Git objects. It does not run a gate, browser,
network operation, Git mutation, ticket command, or evidence-repository write.
An explicit NEW --output directory is required. See the accompanying notes.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys


SCOPE = "evidence/living-flora-2026-11-29"
PHASES = ("progress", "native-qualified", "pushed", "premerge", "merged", "served")
SUFFIXES = {".json", ".jsonl", ".log", ".timings", ".md", ".patch", ".diff", ".diff3", ".txt",
            ".py", ".js", ".mjs", ".yaml", ".yml", ".zip", ".jpg", ".jpeg", ".png", ".webm", ".mp4"}
ARTIFACT_WORDS = {"native", "ci", "visual", "visuals", "review", "reviews", "diagnostic", "diagnostics",
                  "preliminary", "gallery", "stock", "reports", "release", "qa", "preflight", "merge",
                  "canonical", "handoff"}
CHECK = "chicago/4d/tools/check.sh"


def scoped_tmp(path: Path, *, reported: bool = False) -> bool:
    """Only named visual/report capture roots, never a publication or /tmp itself."""
    if not under(path, Path("/tmp")) or path == Path("/tmp"):
        return False
    root = path.relative_to("/tmp").parts[0]
    pattern = (r"living-flora-reported-shrub-(?:candidate|final)-[A-Za-z0-9_-]+"
               if reported else r"living-flora-final-visual-[A-Za-z0-9_-]+")
    return bool(re.fullmatch(pattern, root))


@contextmanager
def local_readers_only():
    """Keep existing read-only Git proof helpers from lazy-fetching a blob."""
    changes = {"GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
               "GH_TOKEN": None, "GITHUB_TOKEN": None, "CHICAGO_TICKETS_DIR": None}
    prior = {key: os.environ.get(key) for key in changes}
    try:
        for key, value in changes.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        yield
    finally:
        for key, value in prior.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path) -> dict:
    doc = json.loads(path.read_bytes())
    if not isinstance(doc, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return doc


def tree_of(doc: dict) -> str | None:
    for key in ("source_tree", "candidate_tree", "tree"):
        if doc.get(key):
            return doc[key]
    source = doc.get("source")
    return tree_of(source) if isinstance(source, dict) else None


def head_of(doc: dict) -> str | None:
    for key in ("head", "source_head", "release_head", "head_sha"):
        if doc.get(key):
            return doc[key]
    return None  # head_before_commit is a base, never a final committed head.


def object_id(value: str | None, what: str) -> str:
    if not isinstance(value, str) or len(value) != 40 or any(c not in "0123456789abcdef" for c in value):
        raise ValueError(f"{what} must be an actual 40-character Git object ID")
    return value


def bound(doc: dict, tree: str, head: str | None, label: str) -> None:
    if tree_of(doc) != tree or (head is not None and head_of(doc) != head):
        raise ValueError(f"{label} is not bound to current source head/tree")


def successful(doc: dict, label: str, *, complete: bool = True) -> None:
    if complete and doc.get("complete") is not True:
        raise ValueError(f"{label} has no explicit complete=true verdict")
    if doc.get("passed") is False or doc.get("failed", 0) or doc.get("failed_assertions", 0):
        raise ValueError(f"{label} contains a negative verdict")


def under(path: Path, root: Path) -> bool:
    return path == root or root in path.parents


def relative_name(value: str) -> Path:
    p = Path(value)
    if p.is_absolute() or ".." in p.parts or not p.parts:
        raise ValueError(f"Unsafe archive name: {value}")
    return p


def candidate_catalog(work: Path) -> tuple[dict[str, dict], dict[str, str]]:
    """Read every known candidate pin and independently bind its Native family.

    A filename supplies only a family name. The original plan/progress/verdict
    supplies its actual tree; a disagreement is refused rather than relabelled.
    No coverage is combined across families or source trees.
    """
    candidates, families = {}, {}
    for path in sorted(work.glob("living-flora-candidate*-source.json")):
        match = re.fullmatch(r"living-flora-candidate(?P<tag>(?:-[A-Za-z0-9]+)*)-source\.json", path.name)
        if not match:
            raise ValueError(f"Unrecognized candidate pin name: {path.name}")
        pin = read_json(path)
        tree = object_id(tree_of(pin), path.name)
        family = "living-flora-native" + match["tag"]
        if family in families and families[family] != tree:
            raise ValueError(f"Candidate family has conflicting trees: {family}")
        families[family] = tree
        candidates[path.name] = {"path": path, "pin": pin, "tree": tree, "native_family": family,
                                 "patch_name": path.name.removesuffix("-source.json") + ".patch"}
    for plan in sorted(work.glob("living-flora-native*-plan.json")):
        family = plan.name.removesuffix("-plan.json")
        actual = object_id(tree_of(read_json(plan)), plan.name)
        known_trees = {row["tree"] for row in candidates.values()}
        if actual not in known_trees:
            raise ValueError(f"Native plan names no discovered candidate tree: {plan}")
        if family in families and families[family] != actual:
            raise ValueError(f"Native plan differs from its candidate pin: {plan}")
        # Recovery is another controller of the original candidate, not a new
        # candidate inferred from the '-recovery' spelling in its filename.
        families[family] = actual
    for family, tree in families.items():
        for suffix in ("progress.json", "qualification.json", "superseded.json"):
            path = work / f"{family}-{suffix}"
            if path.exists() and tree_of(read_json(path)) != tree:
                raise ValueError(f"Native record differs from its actual candidate tree: {path}")
    candidates = dict(sorted(candidates.items(), key=lambda item: (item[1]["pin"].get("created_utc", ""), item[0])))
    return candidates, families


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--phase", choices=PHASES, required=True)
    ap.add_argument("--work", type=Path, default=Path("/workspace/work"))
    ap.add_argument("--repo", type=Path, default=Path("/workspace/work/living-flora"))
    ap.add_argument("--request", type=Path, default=Path("living-flora-request.json"))
    ap.add_argument("--source-pin", type=Path, required=True)
    ap.add_argument("--release-index", type=Path, help="Explicit qualification/receipt map; required beyond progress")
    ap.add_argument("--output", type=Path, required=True, help="NEW staging checkpoint directory outside any Git checkout")
    ap.add_argument("--include", type=Path, action="append", default=[], help="Additional exact local artifact file/directory")
    ap.add_argument("--artifact-dir", type=Path, action="append", default=[],
                    help="Explicit living-flora task artifact directory; never a checkout, mirror or cache")
    ap.add_argument("--max-bytes", type=int, default=512 * 1024 * 1024)
    args = ap.parse_args()
    work, repo, output = args.work.resolve(), args.repo.resolve(), args.output.resolve()
    locate = lambda p: (p if p.is_absolute() else work / p).resolve()
    pin_path, request_path = locate(args.source_pin), locate(args.request)
    pin, request = read_json(pin_path), read_json(request_path)
    current_tree = object_id(tree_of(pin), "Source tree")
    candidates, native_families = candidate_catalog(work)
    current_head = head_of(pin)
    if current_head is not None:
        object_id(current_head, "Source head")
    if output.exists() or output.is_symlink():
        raise ValueError("Output already exists; checkpoints are immutable, so choose a new path")
    # Even an explicitly named existing scope cannot be edited by this helper.
    if under(output, repo) or under(output, work / "chicago-evidence"):
        raise ValueError("Output must be a separate staging destination, outside the app and evidence repositories")
    for ancestor in [output.parent, *output.parent.parents]:
        if (ancestor / ".git").exists():
            raise ValueError(f"Output lies inside a Git checkout: {ancestor}")
    if args.max_bytes <= 0:
        raise ValueError("--max-bytes must be positive")

    env = dict(os.environ)
    for key in ("GH_TOKEN", "GITHUB_TOKEN", "CHICAGO_TICKETS_DIR"):
        env.pop(key, None)
    env.update(GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")
    git = lambda *cmd: subprocess.check_output(["git", "--no-optional-locks", *cmd], cwd=repo, env=env)
    if git("cat-file", "-t", current_tree).strip() != b"tree":
        raise ValueError("Pinned source tree is not available in the app's object store")
    if current_head and git("rev-parse", current_head + "^{tree}").decode().strip() != current_tree:
        raise ValueError("Pinned committed head does not own its claimed source tree")

    index_path = locate(args.release_index) if args.release_index else None
    index = read_json(index_path) if index_path else {}
    if args.phase != "progress" and not index_path:
        raise ValueError("This phase requires an explicit --release-index; missing qualifications are never assumed")
    references: dict[str, tuple[Path, dict]] = {}
    validated_bytes: dict[Path, bytes] = {}
    images: list[tuple[Path, str]] = []
    proof_files: dict[Path, dict] = {}
    canonical_source_exports: dict[tuple[str, str], str] = {}
    source_relationship = None
    final_native_proof = None
    reported_shrubs_proof = None

    def freeze_json(path: Path, doc: dict) -> None:
        data = path.read_bytes()
        if json.loads(data) != doc:
            raise ValueError(f"JSON record changed while being validated: {path}")
        validated_bytes[path] = data

    freeze_json(pin_path, pin)
    freeze_json(request_path, request)
    if index_path:
        freeze_json(index_path, index)

    def record(label: str) -> dict:
        if label in references:
            return references[label][1]
        path = locate(Path(index[label]))
        doc = read_json(path)
        references[label] = (path, doc)
        freeze_json(path, doc)
        return doc

    def need(condition: bool, message: str) -> None:
        if not condition:
            raise ValueError(message)

    def artifact(binding: dict, kind: str, *, visual_tmp: bool = False, reported_tmp: bool = False) -> bytes:
        """Freeze a verified ORIGINAL dependency, not a mutable historical pointer."""
        need(isinstance(binding, dict) and {"path", "sha256"} <= set(binding), f"Missing {kind} binding")
        path = locate(Path(binding["path"]))
        digest = binding["sha256"]
        need(isinstance(digest, str) and bool(re.fullmatch(r"[0-9a-f]{64}", digest)), f"Invalid {kind} hash")
        allowed_tmp = visual_tmp and scoped_tmp(path) or reported_tmp and scoped_tmp(path, reported=True)
        need((under(path, work) or allowed_tmp) and not under(path, repo),
             f"{kind} must be a retained task artifact outside the app or an explicit scoped capture output")
        need(path.is_file() and not path.is_symlink(), f"Missing original {kind}: {path}")
        need(path.stat().st_size <= args.max_bytes, f"{kind} exceeds the explicit checkpoint budget")
        data = path.read_bytes()
        need(sha(data) == digest, f"Original {kind} missing/changed: {path}")
        if path in validated_bytes:
            need(validated_bytes[path] == data, f"Previously validated artifact changed: {path}")
        validated_bytes[path] = data
        row = proof_files.setdefault(path, {"sha256": digest, "bytes": len(data), "kinds": []})
        need(row["sha256"] == digest, f"Conflicting dependency hashes: {path}")
        if kind not in row["kinds"]:
            row["kinds"].append(kind)
        return data

    def file_binding(path: Path) -> dict:
        path = locate(path)
        return {"path": str(path), "sha256": sha(path.read_bytes())}

    def gate(ref: str) -> tuple[dict, list[bool], bytes]:
        from living_flora_canonical_refresh import counts, declarations
        data = git("show", f"{ref}:{CHECK}")
        declared = declarations(data)
        flags = [call.startswith("every_part ") for call in declared]
        result = counts(data)
        need(result == {"runtime_steps": len(flags), "every_part_steps": sum(flags),
                        "declared_steps": len(flags) - sum(flags)}, "Gate declaration parser disagreed")
        return result, flags, data

    def official_folds(before_tree: str, after_tree: str) -> dict:
        from vegetation_exact_note_folds import verify_folds
        with local_readers_only():
            return verify_folds(repo, before_tree, after_tree)

    def manual_native(native: dict, tree: str) -> dict:
        """Independently re-read exact before-manual coverage and original logs."""
        successful(native, "Before-manual Native")
        need(tree_of(native) == tree, "Before-manual Native names a different actual manual tree")
        origin = native["source"]
        need(origin["candidate_tree"] == tree and origin["manual_commit_created"] is False,
             "Native was not recorded on the uncommitted manual candidate")
        parent = object_id(origin["head_before_commit"], "Native original manual parent")
        need(origin["base"] == parent, "Native original policy baseline differs from manual parent")
        need(any(row["pin"] == origin for row in candidates.values()), "Native source has no exact discovered candidate pin")
        parsed, flags, check = gate(tree)
        need(parsed == {"runtime_steps": 1475, "every_part_steps": 3, "declared_steps": 1472},
             "This manual flora batch must retain its actual original 1475-step gate")
        need(origin["runtime_steps"] == parsed["runtime_steps"] and origin["every_part_steps"] == parsed["every_part_steps"],
             "Manual source metadata disagrees with its actual gate")
        need(native["original_check_sha256"] == sha(check) == sha(git("show", f"{parent}:{CHECK}")),
             "Manual Native did not use the unchanged original gate")
        need(native["unique_runtime_steps"] == parsed["runtime_steps"], "Manual Native logical step count differs")
        need(native["complete_before_manual_commit"] is True and native["coverage32"] == [1] * 32
             and native["all32_residues_exactly_once"] is True, "Manual Native partition coverage is incomplete")
        need(native["outer_cap_seconds_per_original_part"] == 590 and native["jobs"] == 4,
             "Manual Native original cap/CPU policy differs")
        owned = origin["owned_files"]
        need(owned and len(owned) == len(set(owned)), "Manual owned-file set is absent/ambiguous")
        delta = git("diff", "--no-ext-diff", "--no-renames", "--name-only", "-z", parent, tree).split(b"\0")
        need(set(owned) == {p.decode() for p in delta if p}, "Manual candidate contains an unexplained owned delta")
        for name, digest in origin["source_sha256"].items():
            relative_name(name)
            need(sha(git("show", f"{tree}:{name}")) == digest, f"Manual original source bytes differ: {name}")
        completed = dt.datetime.fromisoformat(native["utc"].replace("Z", "+00:00"))
        need(completed.tzinfo is not None, "Manual Native completion is not timezone-bearing")
        positive = []
        for row in native["parts"]:
            need(row["source_tree"] == tree and row["original_check_sha256"] == sha(check), "Manual part source differs")
            raw = artifact({"path": row["log"], "sha256": row["log_sha256"]}, "manual-native-original-log")
            need(dt.datetime.fromisoformat(row["utc"].replace("Z", "+00:00")) <= completed, "Manual part completes after qualification")
            need(type(row["passed"]) is bool, "Manual part has no explicit verdict")
            if not row["passed"]:
                continue  # Retained original negative contributes no coverage.
            need(row["exit_code"] == 0 and row["timed_out"] is False and row["jobs"] == 4,
                 "Manual positive part is not a successful original run")
            need(row["strict_real_readers"] is True and row["strict_base"] is True and row["seconds"] > 0,
                 "Manual part lacks original reader/base policy")
            part = re.fullmatch(r"(\d+)/(4|8|16|32)", row["part"])
            need(part is not None, "Unsupported manual Native partition")
            k, n = map(int, part.groups())
            need(1 <= k <= n, "Invalid manual Native residue")
            expected = sum(every or i % n == k - 1 for i, every in enumerate(flags))
            text = re.sub(r"\x1b\[[0-9;]*m", "", raw.decode(errors="replace"))
            footer = re.findall(r"^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$", text, re.M)
            need(row["steps"] == expected and footer == [(row["part"], str(expected))] and "CHECK FAIL —" not in text,
                 "Manual Native original footer/step coverage does not match actual source")
            positive.append((k, n, expected))
        need(positive and [sum(i % n == k - 1 for k, n, _ in positive) for i in range(32)] == [1] * 32,
             "Manual Native positives do not cover every supported residue exactly once")
        need(sum(steps for _, _, steps in positive) - (len(positive) - 1) * parsed["every_part_steps"] == parsed["runtime_steps"],
             "Manual Native complete step coverage differs")
        return parsed

    def final_ci_native(native: dict, push: dict) -> dict:
        """Re-read all eight ORIGINAL current-head jobs, summary and checkout."""
        successful(native, "Final CI Native")
        bound(native, current_tree, current_head, "Final CI Native")
        need(native["all8_stock_native_parts_complete"] is True, "Final CI Native lacks the original eight parts")
        parsed, flags, check = gate(current_head)
        need({key: pin[key] for key in parsed} == parsed, "Final source pin counts differ from actual Hout gate")
        need(native["unique_runtime_steps"] == parsed["runtime_steps"] and native["every_part_steps"] == parsed["every_part_steps"]
             and native["declared_steps"] == parsed["declared_steps"], "Final CI counts were relabelled from another source")
        run_id = native["run_id"]
        need(type(run_id) is int and run_id > 0 and push["ci_runs"]["native"] == run_id, "Final Native run differs from actual current push/index")
        ci = record("ci_index")
        need(ci["head"] == current_head and tree_of(ci) == current_tree and ci["pr"] == pin["pr"], "Final CI index belongs to another source")
        run = ci["runs"]["native"]
        need(run["id"] == run_id and run["head_sha"] == current_head and run["head_branch"] == pin["branch"]
             and run["path"] == ".github/workflows/chicago-4d-check.yml" and run["event"] in ("pull_request", "push")
             and run["status"] == "completed" and run["conclusion"] == "success", "Fresh final Native workflow is not proven")
        checkout = object_id(native["actual_checkout"], "Actual final CI Native checkout")
        tested_tree = object_id(native["actual_checkout_tree"], "Actual final CI Native tree")
        need(git("rev-parse", checkout + "^{tree}").decode().strip() == tested_tree, "CI checkout/tree differs")
        parents = git("show", "-s", "--format=%P", checkout).decode().split()
        need(parents == native["actual_checkout_parents"] and len(parents) == 2 and parents[1] == current_head,
             "Final CI did not test the actual current PR head")
        folds = official_folds(current_tree, tested_tree)
        tested_counts, _, tested_check = gate(checkout)
        need(tested_counts == parsed and tested_check == check, "Final CI checkout gate differs functionally from Hout")
        parts = native["parts"]
        need(len(parts) == 8, "Final CI Native requires exactly eight original parts")
        jobs, logs = set(), []
        canonical_parent = None
        for k, row in enumerate(sorted(parts, key=lambda r: int(r["part"].split("/")[0])), 1):
            need(row["part"] == f"{k}/8" and row["job_id"] not in jobs, "Final CI parts/job IDs are missing or duplicated")
            log_path = locate(Path(row["log"]))
            raw = artifact({"path": str(log_path), "sha256": row["log_sha256"]}, "final-ci-native-original-log")
            job_path = log_path.with_name("job.json")
            job_raw = artifact(file_binding(job_path), "final-ci-native-original-job")
            job = json.loads(job_raw)
            need(job["id"] == row["job_id"] and job["run_id"] == run_id and job["head_sha"] == current_head
                 and job["head_branch"] == pin["branch"] and job["name"] == f"gate part {k}/8"
                 and job["status"] == "completed" and job["conclusion"] == "success", "Final Native job identity/verdict differs")
            text = re.sub(r"\x1b\[[0-9;]*m", "", raw.decode(errors="replace"))
            text = "\n".join(re.sub(r"^.*?\d{4}-\d\d-\d\dT[\d:.]+Z\s", "", line) for line in text.splitlines())
            observed = re.findall(r"\[command\].*git log -1 --format=%H\n([0-9a-f]{40})\s*\n", text)
            need(observed == [checkout], "Final Native original log checkout is missing/ambiguous")
            expected = sum(every or i % 8 == k - 1 for i, every in enumerate(flags))
            footers = re.findall(r"^CHECK PASS — part (\d+)/8: (\d+) steps, none red\.$", text, re.M)
            omitted = re.findall(r"This is part " + str(k) + r" of 8; the other (\d+) steps", text)
            need(footers == [(str(k), str(expected))] and row["steps"] == expected and len(omitted) == 1
                 and expected + int(omitted[0]) == parsed["runtime_steps"] and "CHECK FAIL —" not in text,
                 "Final Native original footer does not cover actual final gate")
            steps = [s for s in job["steps"] if s["name"] == "Run the gate"]
            need(len(steps) == 1 and steps[0]["conclusion"] == "success", "Final Native gate step did not succeed")
            started = dt.datetime.fromisoformat(steps[0]["started_at"].replace("Z", "+00:00"))
            ended = dt.datetime.fromisoformat(steps[0]["completed_at"].replace("Z", "+00:00"))
            need(started.tzinfo is not None and ended.tzinfo is not None and 0 < (ended - started).total_seconds() < 930,
                 "Final Native original CI duration policy differs")
            need(row["seconds"] == (ended - started).total_seconds(), "Final Native duration receipt differs from original job")
            jobs.add(job["id"])
            logs.append({"part": row["part"], "job_id": job["id"], "log": str(log_path), "log_sha256": row["log_sha256"]})
            need(canonical_parent is None or canonical_parent == log_path.parent.parent, "Final Native original part folders disagree")
            canonical_parent = log_path.parent.parent
        summary = native["required_summary"]
        summary_dir = canonical_parent / "gate"
        summary_job = json.loads(artifact({"path": str(summary_dir / "job.json"), "sha256": summary["job_metadata_sha256"]},
                                          "final-ci-native-original-summary-job"))
        artifact({"path": str(summary_dir / "job.log"), "sha256": summary["log_sha256"]}, "final-ci-native-original-summary-log")
        need(summary_job["id"] == summary["job_id"] and summary_job["id"] not in jobs and summary_job["run_id"] == run_id
             and summary_job["head_sha"] == current_head and summary_job["head_branch"] == pin["branch"]
             and summary_job["name"] == "gate" and summary_job["status"] == "completed" and summary_job["conclusion"] == "success",
             "Final Native required summary is not the actual current run")
        require_steps = [s for s in summary_job["steps"] if s["name"] == "Require every native part to pass"]
        need(len(require_steps) == 1 and require_steps[0]["conclusion"] == "success", "Original Native summary step failed")
        return {"complete": True, "head": current_head, "tree": current_tree, "counts": parsed,
                "run_id": run_id, "actual_checkout": checkout, "actual_checkout_tree": tested_tree,
                "official_folds_to_tested_merge": folds, "parts": logs,
                "claim": "fresh original CI Native coverage only; manual R5 coverage remains at its own tree"}

    if args.phase == "native-qualified":
        native = record("native")
        parsed = manual_native(native, current_tree)
        source_relationship = {"kind": "before-manual-candidate", "manual_candidate_tree": current_tree,
                               "manual_counts": parsed, "scope": "original local Native at its actual candidate only"}
        if "execution_layout" in native["source"] or native.get("execution_root", str(repo)) != str(repo):
            need(native["source"] == pin, "Execution Native must use this exact current candidate pin")
            reader = pin["execution_post_verifier"]
            artifact(reader, "manual-native-execution-proof-reader")
            reader_path = locate(Path(reader["path"]))
            if reader_path == work / "living_flora_native_execution_post_r8.py":
                from living_flora_native_execution_post_r8 import verify
            else:
                need(reader_path == work / "living_flora_native_execution_post.py", "Unapproved Native execution reader")
                from living_flora_native_execution_post import verify
            post = record("native_execution_post")
            post_binding = file_binding(references["native_execution_post"][0])
            native_path = references["native"][0]
            with local_readers_only():
                execution = verify(pin, native_path, post_binding)
            need(execution["complete"] is True and execution["tree"] == current_tree
                 and execution["manual_root"] == str(repo) and execution["execution_root"] == pin["native_execution_root"]
                 and execution["execution_post_verifier"] == reader and execution["post"] == post_binding
                 and execution["native_qualification"] == file_binding(native_path)
                 and execution["no_local_primary_native_claim"] is True, "Native execution/post proof differs")
            for row in execution["retained_dependencies"]:
                artifact(row, "manual-native-execution-retained-dependency")
            cache = record("manual_data_cache_post_native")
            cache_path = references["manual_data_cache_post_native"][0]
            need(cache_path == locate(Path(pin["required_data_cache_post_native"])), "Wrong primary DATA post receipt")
            need(cache["schema"] == "living-flora-data-cache-layout/v1" and cache["complete"] is True
                 and cache["phase"] == "post-native" and cache["tree"] == current_tree and cache["head"] == pin["base"]
                 and cache["primary_layout_scope"] == "manual-checkout-only"
                 and cache["source_data_bytes_modes_Git_tree_verified"] is True
                 and cache["Native_or_release_qualification_claimed"] is False
                 and cache["baseline"] == pin["data_cache_layout"], "Primary DATA post proof differs")
            nb = cache["native_binding"]
            need(nb["qualification"] == file_binding(native_path) and nb["candidate"] == file_binding(pin_path)
                 and nb["execution_post"] == post_binding and nb["execution_root"] == execution["execution_root"]
                 and nb["Native_uses_this_manual_cache"] is False, "Primary DATA receipt relabels Native execution")
            baseline = json.loads(artifact(cache["baseline"], "manual-native-execution-primary-cache-baseline"))
            need(cache["mount"] == baseline["mount"] and cache["data_merkle_sha256"] == baseline["data_merkle_sha256"],
                 "Primary DATA epoch/bytes changed")
            for row in (cache["inventory"], cache["helper"], baseline["inventory"]):
                artifact(row, "manual-native-execution-primary-cache-dependency")
            need(dt.datetime.fromisoformat(native["utc"].replace("Z", "+00:00")) <=
                 dt.datetime.fromisoformat(cache["utc"].replace("Z", "+00:00")), "Primary DATA proof predates complete Native")
            source_relationship.update(native_execution_proof=execution,
                                       manual_data_cache_post_native=file_binding(cache_path))
    if args.phase in ("pushed", "premerge", "merged", "served"):
        object_id(current_head, "A committed source head for this phase")
        before, commit, push = record("manual_native"), record("manual_commit"), record("push")
        successful(before, "Before-commit Native")
        if before.get("coverage32") != [1] * 32 or before.get("complete_before_manual_commit") is not True:
            raise ValueError("Before-commit Native is incomplete")
        if tree_of(commit) != tree_of(before) or commit.get("complete_native_before_commit") is not True:
            raise ValueError("Manual commit is not tied to its complete before-commit Native tree")
        successful(commit, "Manual commit receipt")
        native_path = references["manual_native"][0]
        if locate(Path(commit["native_qualification"])) != native_path:
            raise ValueError("Manual receipt names a different Native qualification")
        if commit["native_qualification_sha256"] != sha(validated_bytes[native_path]):
            raise ValueError("Manual receipt's Native qualification hash differs")
        commit_head = object_id(head_of(commit), "Actual manual commit SHA")
        parent = object_id(commit["parent"], "Actual single manual parent SHA")
        if git("rev-parse", commit_head + "^{tree}").decode().strip() != tree_of(commit):
            raise ValueError("Manual commit's actual tree differs from its receipt")
        if git("show", "-s", "--format=%P", commit_head).decode().split() != [parent]:
            raise ValueError("Manual commit's actual parent differs from its receipt")
        if before["source"]["head_before_commit"] != parent:
            raise ValueError("Native source base differs from the actual manual parent")
        manual_tree = object_id(tree_of(commit), "Actual manual tree")
        manual_counts = manual_native(before, manual_tree)
        need(before["source"]["base"] == pin["base"] == parent,
             "Final pin must preserve the original manual policy baseline separately from canonical Dev")
        completed = dt.datetime.fromisoformat(before["utc"].replace("Z", "+00:00"))
        committed = dt.datetime.fromisoformat(commit["committed_at"].replace("Z", "+00:00"))
        if completed.tzinfo is None or committed.tzinfo is None or completed > committed:
            raise ValueError("Native/commit receipt timestamps are absent or out of order")
        commit_second = int(git("show", "-s", "--format=%ct", commit_head).decode())
        if not int(completed.timestamp()) <= commit_second <= int(committed.timestamp()):
            raise ValueError("Native completion does not precede the actual Git commit second")
        subprocess.run(["git", "--no-optional-locks", "merge-base", "--is-ancestor", commit_head, current_head],
                       cwd=repo, env=env, check=True, stdout=subprocess.DEVNULL)
        for field, path in (("native_qualification", native_path),
                            ("manual_commit_receipt", references["manual_commit"][0])):
            if field in pin and locate(Path(pin[field])) != path:
                raise ValueError(f"Final source pin names a different {field}")
            if field + "_sha256" in pin and pin[field + "_sha256"] != sha(validated_bytes[path]):
                raise ValueError(f"Final source pin hash differs for {field}")

        final_counts, _, _ = gate(current_head)
        need({key: pin[key] for key in final_counts} == final_counts, "Final counts must be parsed independently from actual Hout")
        folds, canonical = None, None
        try:
            folds = official_folds(manual_tree, current_tree)
        except AssertionError:
            pass  # Functional changes need a separately verified actual canonical edge.
        has_certificate = "canonical_refresh_certificate" in pin or "canonical_refresh_certificate" in index
        if has_certificate:
            need("canonical_refresh_certificate" in pin and "canonical_refresh_certificate" in index,
                 "Name the actual canonical certificate explicitly in both final pin and release index")
            certificate = record("canonical_refresh_certificate")
            cert_path = references["canonical_refresh_certificate"][0]
            cert_hash = pin["canonical_refresh_certificate_sha256"]
            need(locate(Path(pin["canonical_refresh_certificate"])) == cert_path
                 and cert_hash == sha(validated_bytes[cert_path]), "Final pin canonical certificate path/hash differs")
            from living_flora_canonical_refresh import PIPELINE_FILES, STOCK_FILES, verify
            with local_readers_only():
                canonical = verify(repo, work, cert_path, commit, final_head=current_head)
            need(sha(cert_path.read_bytes()) == cert_hash, "Canonical certificate changed while validating")
            expected = {"head": current_head, "tree": current_tree, "pr": pin["pr"], "branch": pin["branch"],
                        "base": pin["canonical_refresh"]["base"], "manual_base": parent,
                        "manual_head": commit_head, "manual_tree": manual_tree,
                        "manual_counts": manual_counts, "final_counts": final_counts}
            need(canonical["complete"] is True and bool(canonical["chain"]), "No complete actual canonical chain")
            need(all(canonical[key] == value for key, value in expected.items()), "Canonical proof identity/base/counts differ")
            need(canonical["no_local_before_automation_commit_pass_claimed"] is True
                 and canonical["no_local_native_pass_for_automation_head"] is True
                 and canonical["release_qualification_claimed"] is False, "Canonical source proof overclaims qualification")
            artifact({"path": str(cert_path), "sha256": cert_hash}, "canonical-certificate")
            # Follow only dependencies the verifier actually read. A completed
            # control retains original snapshots in records[]; its historical
            # source_pin pointer may legitimately name a now-refreshed live file.
            artifact(certificate["manual_commit_receipt"], "canonical-manual-receipt")
            artifact({"path": commit["native_qualification"], "sha256": commit["native_qualification_sha256"]},
                     "canonical-original-manual-native")
            for edge in certificate["links"]:
                for key in ("run_record", "job_record", "job_log", "handoff_record"):
                    raw = artifact(edge[key], "canonical-" + key)
                    if key == "handoff_record":
                        control = json.loads(raw)
                        need(control["control_complete"] is True and control["artifact_retention_complete"] is True
                             and control["outcome"] == "head_changed_reclaimed" and control["run_scope_proven"] is True,
                             "Canonical control witness is not a finalized actual scoped handoff")
                        for row in control["records"]:
                            artifact(row, "canonical-original-control-artifact")
                for group in ("protocol_sources", "driver_sources", "derivation_sources"):
                    for name, binding in edge[group].items():
                        ref = object_id(binding["ref"], "Actual canonical source ref")
                        relative_name(name)
                        digest = binding["sha256"]
                        need(sha(git("show", f"{ref}:{name}")) == digest, "Canonical source bytes differ: " + name)
                        old = canonical_source_exports.setdefault((ref, name), digest)
                        need(old == digest, "Conflicting canonical source-byte bindings")
                        if "retained" in binding:
                            artifact(binding["retained"], "canonical-retained-" + group)
                for ref in {parent, commit_head, edge["base"], edge["head"]}:
                    for name in (CHECK, *STOCK_FILES, *PIPELINE_FILES):
                        canonical_source_exports[(ref, name)] = sha(git("show", f"{ref}:{name}"))
        need(folds is not None or canonical is not None,
             "Arbitrary functional ancestry cannot reuse manual Native: verified actual canonical refresh required")
        if folds is not None:
            need(manual_counts == final_counts, "An official fold changed functional gate counts")
        source_relationship = {"kind": "canonical-refresh" if canonical is not None else
                               "same-tree" if manual_tree == current_tree else "exact-official-folds",
                               "manual": {"head": commit_head, "tree": manual_tree, "counts": manual_counts,
                                          "native_qualification": str(native_path),
                                          "native_qualification_sha256": sha(validated_bytes[native_path]),
                                          "scope": "complete original local Native BEFORE this manual commit only"},
                               "current": {"head": current_head, "tree": current_tree, "counts": final_counts},
                               "official_folds": folds, "canonical_refresh": canonical,
                               "functional_refresh_requires_fresh_final_ci_native": folds is None,
                               "manual_native_relabelled_as_automation_coverage": False}
        if push.get("pushed") is not True:
            raise ValueError("Push receipt has no explicit pushed=true verdict")
        # The CI dispatch receipt names its actual pushed head/branch/PR. Its
        # tree is already resolved from that commit above; it need not invent a
        # second raw field just for this packager.
        if head_of(push) != current_head or (tree_of(push) is not None and tree_of(push) != current_tree):
            raise ValueError("Push receipt differs from the committed final source")
        for field in ("branch", "pr"):
            if field in pin and push.get(field) != pin[field]:
                raise ValueError(f"Push receipt differs from the final source {field}")
        if folds is None:
            # A functional automation-created Hout needs its OWN original CI
            # Native even for a qualified final-head pushed checkpoint. Until
            # that exists, progress is the honest durable preservation phase.
            final_native_proof = final_ci_native(record("native"), push)
    if "reported_shrubs" in index:
        # Optional preservation in earlier phases is never FINAL qualification.
        doc = json.loads(artifact(index["reported_shrubs"], "reported-shrubs-supplied-receipt", reported_tmp=True))
        references["reported-shrubs"] = (locate(Path(index["reported_shrubs"]["path"])), doc)
    if args.phase in ("premerge", "merged", "served"):
        for label in ("native", "smoke", "stock-grid", "auxiliary", "visual"):
            doc = record(label)
            successful(doc, label)
            bound(doc, current_tree, current_head, label)
        if final_native_proof is None:
            final_native_proof = final_ci_native(references["native"][1], references["push"][1])
        preflight = record("preflight")
        if preflight.get("passed") is not True:
            raise ValueError("Preflight has no explicit passed=true verdict")
        bound(preflight, current_tree, current_head, "Preflight")
        ledgers = index.get("visual_ledgers", [])
        if not ledgers:
            raise ValueError("No actual image-review ledgers were supplied")
        visual = references["visual"][1]
        need(visual["schema"] == "living-flora-final-visual-qualification/v1"
             and visual["all_images_actually_viewed"] is True, "Actual visual qualification schema/view result differs")
        expected_ledgers = {locate(Path(row["path"])): row for row in visual["view_ledgers"]}
        need(expected_ledgers and len(expected_ledgers) == len(visual["view_ledgers"]), "Visual ledger proofs are missing/duplicated")
        supplied = [locate(Path(row["path"] if isinstance(row, dict) else row)) for row in ledgers]
        need(len(supplied) == len(set(supplied)) and set(supplied) == set(expected_ledgers),
             "Supplied raw ledgers differ from the actual visual qualification's ledger bindings")

        def visual_image(value: str) -> Path:
            image = Path(value)
            need(image.is_absolute(), "Actual visual image path must be absolute")
            image = image.resolve(strict=True)
            scoped_tmp = (under(image, Path("/tmp")) and bool(re.fullmatch(
                r"living-flora-final-visual-[A-Za-z0-9_-]+", image.relative_to("/tmp").parts[0])))
            need((under(image, work) or scoped_tmp) and image.is_file()
                 and image.suffix.lower() in {".jpg", ".jpeg", ".png"}, "Visual image outside qualified artifact scope")
            return image

        expected_images = {visual_image(row["path"]): row for row in visual["images"]}
        need(expected_images and len(expected_images) == len(visual["images"])
             and visual["viewed_image_count"] == len(expected_images), "Actual viewed-image inventory differs")
        viewed = set()
        for i, (name, path) in enumerate(zip(ledgers, supplied)):
            expected = expected_ledgers[path]
            if isinstance(name, dict):
                need(name["sha256"] == expected["sha256"], "Supplied raw ledger hash differs from visual qualification")
            doc = json.loads(artifact(expected, "visual-actual-view-ledger", visual_tmp=True))
            bound(doc, current_tree, current_head, f"Visual ledger {i}")
            need(doc["schema"] == "living-flora-visual-view-ledger/v1"
                 and doc["method"] == "functions.view_image" and isinstance(doc["reviewer"], str) and doc["reviewer"].strip()
                 and doc["snapshot_receipt_sha256"] == visual["snapshot_receipt"]["sha256"]
                 and bool(doc["images"]) and len(doc["images"]) == expected["image_count"], "Raw visual ledger schema/reviewer/snapshot differs")
            references[f"visual-ledger-{i}"] = (path, doc)
            freeze_json(path, doc)
            for row in doc["images"]:
                image = visual_image(row["path"])
                need(image in expected_images and image not in viewed, "Raw viewed image is unqualified or duplicated")
                data = image.read_bytes()
                need(row["sha256"] == expected_images[image]["sha256"] == sha(data), "Actually viewed image bytes differ")
                need(row["viewed"] is True and row["acceptable_for_this_batch"] is True,
                     "Raw ledger does not record an actual acceptable view")
                need(isinstance(row["observations"], list) and bool(row["observations"])
                     and all(isinstance(s, str) and s.strip() for s in row["observations"]), "Actual view observations are absent")
                seen_at = dt.datetime.fromisoformat(row["viewed_at_utc"].replace("Z", "+00:00"))
                need(seen_at.tzinfo is not None, "Actual view timestamp is not timezone-bearing")
                need(expected_images[image]["actual_view"]["ledger_path"] == str(path)
                     and expected_images[image]["actual_view"]["viewed_at_utc"] == row["viewed_at_utc"], "Qualified actual-view linkage differs")
                validated_bytes[image] = data
                images.append((image, row["sha256"]))
                viewed.add(image)
        need(viewed == set(expected_images), "Raw ledgers do not cover every qualified image exactly once")
        for field in ("source_proof", "snapshot_receipt", "input_index"):
            artifact(visual[field], "visual-" + field, visual_tmp=True)
        for case in visual["cases"]:
            for part in case.get("parts", [case]):
                for prefix in ("report", "invocation", "log", "helper", "driver"):
                    if prefix + "_path" in part:
                        artifact({"path": part[prefix + "_path"], "sha256": part[prefix + "_sha256"]},
                                 "visual-" + prefix, visual_tmp=True)
        for field in ("camera_source_proofs", "camera_proof_dependencies"):
            for row in visual[field]:
                artifact(row, "visual-" + field, visual_tmp=True)
        need("reported_shrubs" in index, "Current-source FINAL reported-shrub qualification is also required")
        from living_flora_reported_shrub_guard import verify_reported_shrubs
        with local_readers_only():
            reported = verify_reported_shrubs(pin, references["reported-shrubs"][0], source_pin_path=pin_path)
        need(reported["complete"] is True and reported["head"] == current_head
             and reported["tree"] == current_tree and reported["pr"] == pin["pr"],
             "Reported-shrub proof is not complete at the actual current source")
        need(locate(Path(reported["receipt"]["path"])) == references["reported-shrubs"][0]
             and reported["receipt"]["sha256"] == index["reported_shrubs"]["sha256"]
             and reported["document"] == references["reported-shrubs"][1], "Reported-shrub receipt changed/differs")
        need(len(reported["images"]) == 27 and len({row["path"] for row in reported["images"]}) == 27
             and reported["view_ledgers"], "All 27 actual FINAL images and their raw ledgers are required")
        for row in reported["dependencies"]:
            artifact(row, "reported-shrubs-original-dependency", reported_tmp=True)
        for row in reported["view_ledgers"]:
            artifact(row, "reported-shrubs-actual-view-ledger", reported_tmp=True)
        for row in reported["images"]:
            path = locate(Path(row["path"]))
            need(scoped_tmp(path, reported=True)
                 and re.fullmatch(r"living-flora-reported-shrub-final-[A-Za-z0-9_-]+", path.relative_to("/tmp").parts[0])
                 and path.suffix.lower() in {".jpg", ".jpeg", ".png"}, "A diagnostic image cannot qualify as FINAL")
            artifact(row, "reported-shrubs-actual-image", reported_tmp=True)
        artifact(file_binding(Path(__file__).resolve().parent / "living_flora_reported_shrub_guard.py"),
                 "qualification-proof-reader")
        reported_shrubs_proof = {key: reported[key] for key in
                                 ("complete", "head", "tree", "pr", "receipt", "source_bindings", "snapshot_bindings")}
        reported_shrubs_proof.update(image_count=27, view_ledger_count=len(reported["view_ledgers"]),
                                     supplements_main138=True, original_release_checks_replaced=False)
    if args.phase in ("merged", "served"):
        merged, settled = record("merge"), record("settlement")
        successful(merged, "Merge receipt")
        successful(settled, "Settlement receipt")
        bound(merged, current_tree, current_head, "Merge receipt")
        if merged.get("merged") is not True or not merged.get("merge_sha"):
            raise ValueError("Merge receipt does not establish an actual merge")
        object_id(merged["merge_sha"], "Actual merge SHA")
        if settled.get("merge_sha") != merged["merge_sha"] or settled.get("own_lap_absent_after") is not True:
            raise ValueError("Settlement/lap release is not established for the actual merge")
        ticket_ids = request.get("tickets", [request.get("ticket", "T-3866")])
        done = settled.get("tickets_done", [])
        if not set(ticket_ids).issubset(set(done)):
            raise ValueError("Settlement receipt does not explicitly name all requested tickets as done")
    if args.phase == "served":
        served = record("served")
        successful(served, "Served Dev receipt")
        if served.get("merge_sha") != references["merge"][1]["merge_sha"]:
            raise ValueError("Served Dev receipt is not tied to the actual merge")
        bound(served, current_tree, current_head, "Served Dev receipt")
        object_id(served.get("served_commit"), "Actual served Dev commit")

    if source_relationship is not None:
        for name in (Path(__file__).name, "living_flora_canonical_refresh.py", "vegetation_exact_note_folds.py"):
            artifact(file_binding(Path(__file__).resolve().parent / name), "qualification-proof-reader")

    # Only these known artifact directories are automatic; app/worktree/mirror
    # directories are never traversed. Arbitrary raw artifacts need --include.
    selected: dict[str, Path] = {}

    def add(path: Path, archive: str) -> None:
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Only ordinary artifact files can be archived: {path}")
        name = str(relative_name(archive))
        if name in selected and selected[name] != path:
            raise ValueError(f"Archive collision: {name}")
        selected[name] = path

    def add_artifact_directory(path: Path, archive: str) -> None:
        """A named task evidence bundle cannot smuggle a checkout/publication/cache."""
        need(path.is_dir() and not path.is_symlink(), f"Not an ordinary task artifact directory: {path}")
        need(path.name.startswith("living-flora-"), f"Explicit directory is not scoped to this task: {path}")
        if under(path.resolve(), Path("/tmp")):
            need(scoped_tmp(path.resolve()) or scoped_tmp(path.resolve(), reported=True),
                 f"Temporary artifact directory is outside the explicit visual/reported capture scopes: {path}")
        need(not under(path.resolve(), repo) and not under(path.resolve(), work / "chicago-evidence"),
             "Do not copy app or evidence checkouts as artifacts")
        need("tree-refinement" not in str(path) and "vegetation-published" not in str(path),
             "Prior-topic/publication duplicates are outside this checkpoint")
        forbidden = {"published", "publication", "mirror", "cache", "caches", "tmp", "worktree"}
        need(not (set(path.name.split("-")) & forbidden), f"Publication/cache/worktree is not an artifact bundle: {path}")
        for ancestor in [path, *path.parents]:
            need(not (ancestor / ".git").exists(), f"Artifact directory lies in a Git checkout: {path}")
        def entries(directory: Path):
            yield directory  # Refuse a nested checkout/cache before traversing it.
            for child in sorted(directory.iterdir()):
                if child.is_dir() and not child.is_symlink():
                    yield from entries(child)
                else:
                    yield child

        for entry in entries(path):
            need(not entry.is_symlink(), f"Artifact bundle contains a symlink: {entry}")
            relative = entry.relative_to(path)
            need(not any(part in {".git", "__pycache__", "node_modules", ".venv", "venv", ".cache", "cache", "caches",
                                  ".pytest_cache", ".mypy_cache", ".ruff_cache"}
                         or part.startswith(".git") for part in relative.parts), f"Checkout/cache content: {entry}")
            if entry.is_dir():
                need(not (entry / "chicago" / "4d").is_dir()
                     and not ((entry / "build.json").exists() and (entry / "data" / "gltf").is_dir()),
                     f"App checkout/publication inside artifact bundle: {entry}")
                need(not (set(entry.name.split("-")) & forbidden), f"Nested publication/cache directory: {entry}")
            elif entry.is_file():
                add(entry, f"{archive}/{relative}")

    def candidate_folder(tree: str) -> str:
        return f"candidates/{tree}" if tree == current_tree else f"history/candidates/{tree}"

    preliminary = work / "living-flora-preliminary-doctor-review"
    preliminary_tree = None
    preliminary_guard = preliminary / "post-exit-source-guard.json"
    if preliminary_guard.exists():
        preliminary_tree = object_id(tree_of(read_json(preliminary_guard)), str(preliminary_guard))

    known_trees = {row["tree"] for row in candidates.values()}
    native_artifact_bindings = {}
    for path in sorted(work.glob("living-flora-native*.json")):
        actual = tree_of(read_json(path))
        if actual in known_trees:
            native_artifact_bindings[path.name] = {"source_tree": actual, "basis": "original JSON source tree"}
            companion = path.with_suffix(".log")
            if companion.is_file():
                native_artifact_bindings[companion.name] = {"source_tree": actual, "basis": path.name}
    controller_paths = sorted({*work.glob("*living_flora*.py"),
                               *work.glob("living-flora-*-controller.py")})
    controller_hashes = {path: sha(path.read_bytes()) for path in controller_paths if path.is_file()}
    for plan in sorted(work.glob("living-flora-native*-plan.json")):
        doc = read_json(plan)
        actual = object_id(tree_of(doc), plan.name)
        if actual not in known_trees:
            raise ValueError(f"Native controller plan has no discovered candidate tree: {plan}")
        # The plan's original source tree determines the candidate. A matching
        # original recorded digest determines the retained controller bytes;
        # neither a runner filename nor its current contents invents launch proof.
        for field in ("controller_sha256", "native_controller_sha256", "recovery_controller_sha256"):
            controller_sha = doc.get(field)
            if controller_sha is None:
                continue
            if not isinstance(controller_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", controller_sha):
                raise ValueError(f"Invalid {field} in {plan}")
            matches = [path for path, digest in controller_hashes.items() if digest == controller_sha]
            if not matches:
                raise ValueError(f"Native controller bytes recorded by {plan.name}:{field} are not retained")
            for path in matches:
                prior_binding = native_artifact_bindings.get(path.name)
                if prior_binding and prior_binding["source_tree"] != actual:
                    raise ValueError(f"Native controller is ambiguously bound to multiple candidates: {path}")
                native_artifact_bindings[path.name] = {"source_tree": actual, "basis": plan.name,
                                                      "digest_field": field, "sha256": controller_sha}

    def category(name: str) -> str:
        for row in candidates.values():
            if name in (row["path"].name, row["patch_name"]):
                return f"{candidate_folder(row['tree'])}/source-records"
        if name in native_artifact_bindings:
            return f"{candidate_folder(native_artifact_bindings[name]['source_tree'])}/native"
        # Exact known record tails keep unrelated future Native CI names from
        # being mistaken for the untagged first local attempt.
        tails = {"-driver.log", "-plan.json", "-progress.json", "-qualification.json",
                 "-superseded.json", "-initial-controller.py"}
        for family in sorted(native_families, key=len, reverse=True):
            if name == family or (name.startswith(family) and name[len(family):] in tails):
                return f"{candidate_folder(native_families[family])}/native"
        if name.startswith("living-flora-preliminary-doctor-review"):
            if preliminary_tree is None:
                raise ValueError("Preliminary diagnostic has no actual source-tree guard")
            return f"{candidate_folder(preliminary_tree)}/negative-preliminary-doctor"
        if "old-negative" in name or "first" in name:
            return "diagnostics/negative-controls"
        if any(w in name for w in ("gallery", "gpu", "diagnostic")):
            return "diagnostics/supporting"
        return "records"

    for path in sorted(work.iterdir()):
        name = path.name
        if path.is_file() and not path.is_symlink():
            if (name.startswith("living-flora-") or "living_flora" in name) and path.suffix.lower() in SUFFIXES:
                add(path, f"{category(name)}/{name}")
        elif path.is_dir() and not path.is_symlink() and name.startswith("living-flora-"):
            words = set(name.split("-"))
            if not (words & ARTIFACT_WORDS) or (words & {"published", "publication", "mirror", "tmp", "cache", "caches", "worktree"}) or (path / ".git").exists():
                continue
            add_artifact_directory(path, f"{category(name)}/{name}")
    for label, (path, _) in references.items():
        add(path, f"qualifications/{label}/{path.name}")
    for path, row in proof_files.items():
        parent_id = sha(str(path.parent).encode())[:12]
        if "qualification-proof-reader" in row["kinds"]:
            folder = "qualifications/proof-readers"
        elif "manual-native-original-log" in row["kinds"]:
            tree = source_relationship.get("manual", {}).get("tree", current_tree)
            folder = f"{candidate_folder(tree)}/native/qualified-original-dependencies"
        elif any(kind.startswith("manual-native-execution-") for kind in row["kinds"]):
            folder = f"{candidate_folder(current_tree)}/native/qualified-execution-dependencies"
        elif any(kind.startswith("final-ci-native-") for kind in row["kinds"]):
            folder = f"final-source/{current_head}/native/original-dependencies"
        elif any(kind.startswith("reported-shrubs-") for kind in row["kinds"]):
            folder = "reported-shrubs/verified-dependencies"
        else:
            folder = f"canonical/{current_head}/verified-dependencies"
        add(path, f"{folder}/{parent_id}/{path.name}")
    for image, digest in images:
        add(image, f"reviewed-images/{digest}/{image.name}")
    add(pin_path, f"source-pins/current/{pin_path.name}")
    add(request_path, f"request/{request_path.name}")
    if index_path:
        add(index_path, f"qualifications/{index_path.name}")
    for extra in [*args.include, *map(Path, index.get("extra_files", []))]:
        path = locate(extra)
        if "tree-refinement" in str(path) or "vegetation-published" in str(path) or path.is_symlink():
            raise ValueError(f"Prior-topic/publication duplicates are outside this package: {path}")
        if path.is_dir():
            add_artifact_directory(path, f"extra/{path.name}")
        else:
            add(path, f"extra/{sha(str(path.parent).encode())[:12]}/{path.name}")
    for extra in [*args.artifact_dir, *map(Path, index.get("artifact_directories", []))]:
        path = locate(extra)
        add_artifact_directory(path, f"explicit-task-artifacts/{path.name}")

    total = sum(p.stat().st_size for p in selected.values())
    if total > args.max_bytes:
        raise ValueError(f"Selected artifacts total {total} bytes, over explicit budget {args.max_bytes}")
    output.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(output.parent).free < total + 32 * 1024 * 1024:
        raise ValueError("Insufficient staging space for selected exact evidence plus margin")
    stage = output.with_name(output.name + f".partial-{os.getpid()}")
    stage.mkdir(exist_ok=False)
    files: dict[str, dict] = {}

    def save(data: bytes, name: str, *, original: str, mode: int = 0o644, capture: str = "stable") -> None:
        if sum(row["bytes"] for row in files.values()) + len(data) > args.max_bytes:
            raise ValueError("Exact source snapshots push this checkpoint over --max-bytes")
        dst = stage / relative_name(name)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        dst.chmod(mode)
        files[name] = {"sha256": sha(data), "bytes": len(data), "mode": oct(mode),
                       "original_path": original, "capture": capture}

    for name, path in selected.items():
        # A progress checkpoint may retain the exact prefix of an active log.
        # It is marked as a partial capture, never a complete gate transcript.
        with path.open("rb") as stream:
            before = os.fstat(stream.fileno())
            data = stream.read(before.st_size)
            after = os.fstat(stream.fileno())
        changing = (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns)
        if len(data) != before.st_size or (changing and args.phase != "progress"):
            raise ValueError(f"Artifact changed while packaging; choose a quiet checkpoint: {path}")
        if path in validated_bytes and data != validated_bytes[path]:
            raise ValueError(f"A validated source/qualification record changed before capture: {path}")
        save(data, name, original=str(path), mode=stat.S_IMODE(before.st_mode),
             capture="running-prefix; not a complete verdict" if changing else "stable")

    # Small exact source snapshots come from immutable Git trees, not a mutable
    # publication or an old whole evidence scope. Preserve every discovered candidate.
    pins = [pin_path, *[row["path"] for row in candidates.values() if row["path"] != pin_path]]
    exported_trees = []
    source_absence_proofs = []
    for source_path in pins:
        doc = read_json(source_path)
        source_tree = object_id(tree_of(doc), str(source_path))
        if source_tree in exported_trees:
            continue
        exported_trees.append(source_tree)
        hashes = doc.get("source_sha256", {})
        owned = doc.get("owned_files", [])
        absent = doc.get("source_absent", [])
        if (not isinstance(hashes, dict) or not hashes or not isinstance(absent, list)
                or len(absent) != len(set(absent)) or set(hashes) & set(absent)
                or any(name not in hashes and name not in absent for name in owned)):
            raise ValueError(f"Source pin lacks exact owned-file hashes: {source_path}")
        for name, digest in sorted(hashes.items()):
            relative_name(name)
            data = git("show", f"{source_tree}:{name}")
            if sha(data) != digest:
                raise ValueError(f"Pinned tree/hash mismatch: {source_path.name}: {name}")
            mode = git("ls-tree", source_tree, "--", name).decode().split()[0]
            save(data, f"sources/{source_tree}/{name}", original=f"git:{source_tree}:{name}",
                 mode=0o755 if mode == "100755" else 0o644)
        for name in absent:
            relative_name(name)
            need(not git("ls-tree", source_tree, "--", name).strip(), "Explicitly absent source exists in actual Git tree: " + name)
            source_absence_proofs.append({"source_tree": source_tree, "path": name,
                                          "source_pin": str(source_path), "basis": "exact Git tree absence, explicitly declared by pin"})
    for (ref, name), digest in sorted(canonical_source_exports.items()):
        data = git("show", f"{ref}:{name}")
        need(sha(data) == digest, "Canonical immutable source changed/missing: " + name)
        mode = git("ls-tree", ref, "--", name).decode().split()[0]
        save(data, f"canonical/sources/{ref}/{name}", original=f"git:{ref}:{name}",
             mode=0o755 if mode == "100755" else 0o644)

    phase_claims = {
        "progress": "Progress snapshot only. No complete Native, release, merge, ticket settlement or served-preview claim.",
        "native-qualified": "Complete before-commit Native is supplied for the pinned candidate. No push, published-release or merge claim.",
        "pushed": "Pushed source and its manual before-commit proof are supplied. Full release qualification and merge remain separate.",
        "premerge": "All supplied current-source release qualifications and actual image-review ledgers are complete. Merge remains pending.",
        "merged": "Current-source release qualification, actual merge and canonical settlement/lap release are supplied. Served Dev remains separate.",
        "served": "Current-source qualification, actual merge, canonical settlement/lap release and served Dev verification are supplied.",
    }
    if source_relationship and source_relationship.get("functional_refresh_requires_fresh_final_ci_native"):
        phase_claims["pushed"] = ("Actual canonical source chain and fresh complete original final CI Native are supplied. "
                                  "Local before-manual Native remains bound only to its actual manual tree. "
                                  "Full published release qualification and merge remain separate.")
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    candidate_summary = "\n".join(
        f"- `{row['tree']}` / `{row['native_family']}`: "
        + ("current candidate" if row["tree"] == current_tree else "earlier-source support only")
        + (f"; {row['pin']['reason']}" if row["pin"].get("reason") else "")
        for row in candidates.values())
    relationship_text = (json.dumps(source_relationship, indent=2) if source_relationship is not None else
                         "No manual-to-final qualification claim is made by this progress snapshot.")
    readme = f"""# Living Flora — T-3866 evidence checkpoint

Phase: **{args.phase}**. Current source head: `{current_head or 'not committed; candidate tree only'}`.
Current source tree: `{current_tree}`. Captured at {now}.

{phase_claims[args.phase]}

The requested destination is `{SCOPE}`. This checkpoint was prepared separately;
the parent run owns copying it into a NEW checkpoint path, committing and pushing.
Prior evidence checkpoints are immutable and are never rewritten by this helper.

- `sources/`: exact topic/guard source files read from their pinned Git trees.
- `history/candidates/<actual-tree>/`: each earlier source's own Native records,
  kept separately. A successful old part never supplies current-tree coverage.
  The preliminary doctor-garden invocation exited 1 with an interrupted
  publication; its one actually viewed still is supporting evidence only.
- `candidates/<actual-current-tree>/`: current-candidate Native records, with each
  original status retained. Their existence is not a complete-gate verdict.
- `diagnostics/`: negative controls, shader/material diagnostics and gallery media.
  These do not establish physical-device performance or final published release.
- `records/`, `qualifications/`: raw plans, source/push/run/job/ZIP/log/merge/ticket/
  served receipts as available. Only the phase-validated records make claims above.
- `reviewed-images/`: images explicitly bound by supplied actual-review ledgers.

Original evidence bytes, including terminal newlines and original ZIP containers,
are copied without rewriting. `manifest.json` hashes every packaged file except
itself. Source paths are retained as a lookup map. A progress capture of a growing
log is labelled as a prefix; no interrupted/negative/earlier-source result becomes
positive current-source coverage. This helper checks bindings and copies evidence;
it does not run or substitute for the project's original qualifiers.

Manual local Native, verified canonical source provenance and fresh final CI
Native are separate claims. A functional automation-created head cannot reuse
the manual tree's coverage. Qualified final-head phases require the independent
actual canonical certificate and fresh original final Native logs/counts; all
published smoke/performance/visual/review/merge gates remain mandatory.
Premerge and later phases additionally require the separate current-source FINAL
27-image reported-shrub review and its fresh generic core proof. Candidate cases
remain diagnostics; the original main 138-image review is unchanged. App/snapshot
payload bindings below are verified provenance, not copied publications.

## Actual manual-to-current source relationship

```json
{relationship_text}
```

Production promotion is not part of this work. Tree forms remain stylized, the
historical placement audit remains partial, and the inventory of later flora work
is not presented as completed implementation.

## Discovered candidate sources

{candidate_summary}
"""
    save(readme.encode(), "README.md", original="generated checkpoint explanation")
    manifest = {"scope": SCOPE, "ticket": "T-3866", "phase": args.phase, "captured_utc": now,
                "head": current_head, "source_tree": current_tree, "source_pin": str(pin_path),
                "request": str(request_path), "exported_source_trees": exported_trees,
                "candidate_sources": [{"tree": row["tree"], "source_pin": str(row["path"]),
                                       "native_family": row["native_family"], "current": row["tree"] == current_tree,
                                       "supersedes": row["pin"].get("supersedes"), "reason": row["pin"].get("reason")}
                                      for row in candidates.values()],
                "native_controller_families": native_families,
                "native_artifact_source_bindings": native_artifact_bindings,
                "manual_to_current_source_relationship": source_relationship,
                "fresh_final_ci_native_proof": final_native_proof,
                "reported_shrubs_final_proof": reported_shrubs_proof,
                "verified_dependency_files": [{"path": str(path), **row} for path, row in proof_files.items()],
                "canonical_source_exports": [{"ref": ref, "path": name, "sha256": digest}
                                              for (ref, name), digest in sorted(canonical_source_exports.items())],
                "explicit_source_absence_proofs": source_absence_proofs,
                "capture_complete": True, "release_qualification_claimed": args.phase in ("premerge", "merged", "served"),
                "merged_claimed": args.phase in ("merged", "served"), "served_claimed": args.phase == "served",
                "production_promoted": False, "prior_checkpoints_rewritten": False,
                "partial_file_captures": sum(row["capture"] != "stable" for row in files.values()),
                "files": files}
    (stage / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    # Detect accidental archive corruption before declaring the stage ready.
    for name, row in files.items():
        data = (stage / name).read_bytes()
        if len(data) != row["bytes"] or sha(data) != row["sha256"]:
            raise ValueError(f"Packaged byte verification failed: {name}")
    if output.exists():
        raise ValueError("Output appeared concurrently; refusing to replace any checkpoint")
    stage.rename(output)
    print(json.dumps({"staged": True, "folder": str(output), "phase": args.phase, "head": current_head,
                      "source_tree": current_tree, "files": len(files), "bytes": sum(v["bytes"] for v in files.values()),
                      "partial_files": manifest["partial_file_captures"], "evidence_repository_written": False}))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"Evidence packaging refused: {exc}")
