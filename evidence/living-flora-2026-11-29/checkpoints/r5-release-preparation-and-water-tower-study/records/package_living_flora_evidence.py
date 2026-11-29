#!/usr/bin/env python3
"""Stage one immutable, topic-only Living Flora evidence checkpoint.

This tool reads local evidence and Git objects. It does not run a gate, browser,
network operation, Git mutation, ticket command, or evidence-repository write.
An explicit NEW --output directory is required. See the accompanying notes.
"""
from __future__ import annotations

import argparse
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
SUFFIXES = {".json", ".log", ".timings", ".md", ".patch", ".diff", ".diff3", ".txt",
            ".py", ".js", ".mjs", ".yaml", ".yml", ".zip", ".jpg", ".jpeg", ".png", ".webm", ".mp4"}
ARTIFACT_WORDS = {"native", "ci", "visual", "visuals", "review", "reviews", "diagnostic", "diagnostics",
                  "preliminary", "gallery", "stock", "reports", "release", "qa", "preflight", "merge"}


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
    git = lambda *cmd: subprocess.check_output(["git", *cmd], cwd=repo, env=env)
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
        path = locate(Path(index[label]))
        doc = read_json(path)
        references[label] = (path, doc)
        freeze_json(path, doc)
        return doc

    if args.phase == "native-qualified":
        native = record("native")
        successful(native, "Native")
        bound(native, current_tree, None, "Native")
        if native.get("coverage32") != [1] * 32 or native.get("complete_before_manual_commit") is not True:
            raise ValueError("Native lacks exact supported partition coverage and a before-manual-commit verdict")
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
    if args.phase in ("premerge", "merged", "served"):
        for label in ("native", "smoke", "stock-grid", "auxiliary", "visual"):
            doc = record(label)
            successful(doc, label)
            bound(doc, current_tree, current_head, label)
        preflight = record("preflight")
        if preflight.get("passed") is not True:
            raise ValueError("Preflight has no explicit passed=true verdict")
        bound(preflight, current_tree, current_head, "Preflight")
        ledgers = index.get("visual_ledgers", [])
        if not ledgers:
            raise ValueError("No actual image-review ledgers were supplied")
        for i, name in enumerate(ledgers):
            path = locate(Path(name))
            doc = read_json(path)
            successful(doc, f"Visual ledger {i}")
            bound(doc, current_tree, current_head, f"Visual ledger {i}")
            references[f"visual-ledger-{i}"] = (path, doc)
            freeze_json(path, doc)
            if not doc.get("images"):
                raise ValueError(f"No images in visual ledger: {path}")
            for row in doc["images"]:
                if row.get("actually_viewed") is not True:
                    raise ValueError("A saved image is not proof of actual inspection")
                image = Path(row["path"])
                image = image.resolve() if image.is_absolute() else (path.parent / image).resolve()
                if image.suffix.lower() not in {".jpg", ".jpeg", ".png"} or sha(image.read_bytes()) != row["sha256"]:
                    raise ValueError(f"Reviewed image missing or changed: {image}")
                images.append((image, row["sha256"]))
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
            if not (words & ARTIFACT_WORDS) or (words & {"published", "publication", "mirror", "tmp"}) or (path / ".git").exists():
                continue
            for f in sorted(path.rglob("*")):
                if f.is_file():
                    if any(part.startswith(".git") or part == "__pycache__" for part in f.relative_to(path).parts):
                        raise ValueError(f"Unexpected repository/cache content in artifact directory: {f}")
                    add(f, f"{category(name)}/{name}/{f.relative_to(path)}")
    for label, (path, _) in references.items():
        add(path, f"qualifications/{label}/{path.name}")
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
            if under(path, repo) or (path / ".git").exists() or any(w in path.name for w in ("published", "publication", "mirror")):
                raise ValueError(f"Do not copy application checkouts or published trees: {path}")
            for f in sorted(path.rglob("*")):
                if f.is_file():
                    add(f, f"extra/{path.name}/{f.relative_to(path)}")
        else:
            add(path, f"extra/{sha(str(path.parent).encode())[:12]}/{path.name}")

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
    for source_path in pins:
        doc = read_json(source_path)
        source_tree = object_id(tree_of(doc), str(source_path))
        if source_tree in exported_trees:
            continue
        exported_trees.append(source_tree)
        hashes = doc.get("source_sha256", {})
        owned = doc.get("owned_files", [])
        if not isinstance(hashes, dict) or not hashes or any(name not in hashes for name in owned):
            raise ValueError(f"Source pin lacks exact owned-file hashes: {source_path}")
        for name, digest in sorted(hashes.items()):
            relative_name(name)
            data = git("show", f"{source_tree}:{name}")
            if sha(data) != digest:
                raise ValueError(f"Pinned tree/hash mismatch: {source_path.name}: {name}")
            mode = git("ls-tree", source_tree, "--", name).decode().split()[0]
            save(data, f"sources/{source_tree}/{name}", original=f"git:{source_tree}:{name}",
                 mode=0o755 if mode == "100755" else 0o644)

    phase_claims = {
        "progress": "Progress snapshot only. No complete Native, release, merge, ticket settlement or served-preview claim.",
        "native-qualified": "Complete before-commit Native is supplied for the pinned candidate. No push, published-release or merge claim.",
        "pushed": "Pushed source and its manual before-commit proof are supplied. Full release qualification and merge remain separate.",
        "premerge": "All supplied current-source release qualifications and actual image-review ledgers are complete. Merge remains pending.",
        "merged": "Current-source release qualification, actual merge and canonical settlement/lap release are supplied. Served Dev remains separate.",
        "served": "Current-source qualification, actual merge, canonical settlement/lap release and served Dev verification are supplied.",
    }
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    candidate_summary = "\n".join(
        f"- `{row['tree']}` / `{row['native_family']}`: "
        + ("current candidate" if row["tree"] == current_tree else "earlier-source support only")
        + (f"; {row['pin']['reason']}" if row["pin"].get("reason") else "")
        for row in candidates.values())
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
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"Evidence packaging refused: {exc}")
