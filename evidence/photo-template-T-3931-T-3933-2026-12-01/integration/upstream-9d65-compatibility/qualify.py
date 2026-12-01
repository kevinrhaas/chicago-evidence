#!/usr/bin/env python3
"""Read immutable Git objects and saved API data; write only this audit folder."""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess

HERE = Path(__file__).resolve().parent
BASE = "9c52e519ae3605aaf9ed625ee455783d9ce59992"
B = "70e176790a14a444c061dad7c6b3d8fc48d23cf0"
C = "d170ca113531c9a9fba20673ddee185f420bfa2f"
DEV = "9d65b71702f78633f3590c8e30d1f338c8801883"
MAIN = "chicago/4d/renderers/web/js/main.js"
ENV = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0"}


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", "/workspace/chicago", *args], env=ENV)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def hunks(text):
    return [{"baseStart": int(a), "baseLength": int(n or 1),
             "resultStart": int(b), "resultLength": int(m or 1)}
            for a, n, b, m in re.findall(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", text, re.M)]


api = json.loads((HERE / "upstream-snapshot.json").read_text())
assert api["freshDevAfterReview"] == DEV
assert api["ahead"] == 4 and api["behind"] == 0 and len(api["files"]) == 35
frozen = json.loads(Path("/workspace/scratch/photo-template-base-refresh/frozen-integrated-candidate.json").read_text())
feature_paths = set(frozen["files"])
overlap = sorted(feature_paths & {row["path"] for row in api["files"]})
assert overlap == [MAIN]
incoming_human = [row["path"] for row in api["files"] if (
    row["path"].startswith(("chicago/4d/assets/humans/", "chicago/4d/data/humans/")) or
    re.search(r"/js/(?:human|driver|livery|driven|visitor-person|person-|photo-template|photo-town)", row["path"]) or
    "avatar" in row["path"].lower())]
assert not incoming_human
base = git("show", BASE + ":" + MAIN)
body = git("show", B + ":" + MAIN)
checkpoint = git("show", C + ":" + MAIN)
assert body == checkpoint
assert git("rev-parse", C + "^{tree}").decode().strip() == B
patch = git("diff", "--no-ext-diff", BASE, B, "--", MAIN).decode()
(HERE / "feature-main.patch").write_text(patch)
added = sum(line.startswith("+") and not line.startswith("+++") for line in patch.splitlines())
removed = sum(line.startswith("-") and not line.startswith("---") for line in patch.splitlines())
assert (added, removed) == (10, 2)
ours, incoming = hunks(patch), hunks(api["main"]["patch"])
assert len(ours) == 4 and len(incoming) == 1
intersections = []
for a in ours:
    for b in incoming:
        if max(a["baseStart"], b["baseStart"]) <= min(a["baseStart"] + a["baseLength"] - 1, b["baseStart"] + b["baseLength"] - 1):
            intersections.append({"feature": a, "incoming": b})
assert not intersections
hooks = {
    "photoTownTierRetirement": ("void api.personSettings?.photoTownTierChanged?.();", 2),
    "activePhotoTierPreparation": ("void api.person?.preparePhotoTemplate?.(level);", 2),
    "visitorCurrentTierGetter": ("tier: () => api.humans?.tier ?? detailLevel", 1),
    "photoTownProvider": ("photoTown: { humans: () => api.humans, position: () => walker.state, year: YEAR, storage: safeStorage() }", 1),
    "settingsDispose": ("void api.personSettings?.dispose();", 1),
    "portraitDispose": ("void Promise.resolve(api.personPortrait?.dispose?.()).catch(() => {});", 1),
    "vaultPersonDispose": ("void Promise.resolve(api.person?.dispose?.()).catch(() => {});", 1),
}
text = body.decode()
hook_rows = {}
for name, (source, expected) in hooks.items():
    assert text.count(source) == expected
    hook_rows[name] = {"source": source, "occurrences": expected, "checkpointIdentical": True}
old_gesture = git("show", BASE + ":chicago/4d/renderers/web/js/gesture-gate.js").decode()
assert "{ capture: true, passive: true }" in old_gesture
bundle = HERE.parent / "bundle"
manifest_sha = sha((bundle / "manifest.json").read_bytes())
expected_manifest = "4f26d75108774f67abe2571157c2332636d302dccb56c7dbd650092c9d653f91"
assert manifest_sha == expected_manifest
record = {
    "format": "chicago4d_photo_template_upstream_main_compatibility_v1",
    "status": "narrow_readonly_source_compatibility_no_concrete_photo_defect_found",
    "apiReadAt": api["readAt"],
    "priorBase": BASE, "currentDevAtFinalApiRead": DEV,
    "newDevCommits": 4, "completeReturnedFileCount": 35,
    "featureOverlap": overlap, "changedHumanAvatarRuntimeAssetsOrData": incoming_human,
    "laterUpstreamChangesAfter9d65Observed": False,
    "candidateBTree": B, "checkpointCCommit": C, "checkpointCTree": B,
    "candidateBAndCheckpointCMainByteEqual": True,
    "mainObjects": {
        "baseBlob": git("rev-parse", BASE + ":" + MAIN).decode().strip(),
        "baseSha256": sha(base),
        "candidateAndCheckpointBlob": git("rev-parse", B + ":" + MAIN).decode().strip(),
        "candidateAndCheckpointSha256": sha(body),
        "incomingDevBlobFromApi": api["main"]["blob"],
    },
    "upstreamMainChange": {
        "baseHunks": incoming,
        "scope": "createGestureGate options at base1975: preserve onGesture; add onRenew(sound.sync,narration.renew) and onWake(sound.wake)",
        "patch": "upstream-main.api.patch",
    },
    "featureMainChange": {
        "baseHunks": ours, "addedLines": added, "removedLines": removed,
        "editedLineSequenceCount": added + removed,
        "note": "The feature's twelve edited lines are ten additions and two removals, not twelve added hooks.",
        "hooks": hook_rows, "patch": "feature-main.patch",
    },
    "textMergeAssessment": {
        "overlappingBaseHunks": intersections,
        "expected": "No main.js textual conflict expected from these disjoint hunks",
        "actualMergeAttempted": False,
        "notAGuaranteeForLaterUpstreamCommits": True,
    },
    "semanticAssessment": {
        "orthogonalState": "Incoming callbacks operate on api.sound/api.narration; feature hooks operate on person settings, local photo/vault lifetime, portraits and human tier/provider wiring.",
        "bootTierProviderOrDisposalOrderTouchedUpstream": False,
        "photoInputsRecordFieldsOrVaultOwnershipTouchedUpstream": False,
        "audioInteraction": "After the initial gesture, creator taps/keys can also wake audio. The existing window capture listener remains passive, and new onWake/onRenew calls are protected by try/catch; these changes add no preventDefault/stopPropagation or photo-state writes.",
        "concreteNewPhotoFlowRiskFound": [],
        "remainingRuntimeLimit": "Source audit cannot prove combined runtime behavior. Audio wake is new global behavior and final merged-source CI remains required.",
    },
    "qualificationBoundary": {
        "currentCiSource": "Checkpoint C has exact candidate B tree, based on9c52",
        "currentDevMainIsNewFile": True,
        "blanketCurrentDevOrFutureMergeByteEquivalenceClaimed": False,
        "finalMergeCommit": None, "finalMergeTree": None,
        "freshRequiredPrCiOnActualMerge": "pending root integration and qualification",
    },
    "frozenEvidenceBundle": {"files": 175, "manifestSha256": manifest_sha, "unchanged": True},
    "execution": {"sourceIndexHeadOrRefsMutated": False, "fetch": False, "merge": False,
                  "testsBuildBrowserDispatchCancel": False, "publicPublication": False,
                  "writeScope": str(HERE)},
}
(HERE / "qualification.json").write_text(json.dumps(record, indent=2) + "\n")
artifacts = [p for p in sorted(HERE.iterdir()) if p.is_file() and p.name != "artifact-manifest.json"]
(HERE / "artifact-manifest.json").write_text(json.dumps({"files": [
    {"path": p.name, "bytes": p.stat().st_size, "sha256": sha(p.read_bytes())} for p in artifacts
]}, indent=2) + "\n")
print(json.dumps({"qualification": str(HERE / "qualification.json"),
                  "qualificationSha256": sha((HERE / "qualification.json").read_bytes()),
                  "manifestSha256": sha((HERE / "artifact-manifest.json").read_bytes()),
                  "featureHunks": ours, "upstreamHunks": incoming,
                  "frozenBundleManifestUnchanged": manifest_sha}, indent=2))
