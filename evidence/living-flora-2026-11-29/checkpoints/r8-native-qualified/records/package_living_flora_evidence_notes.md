# Living Flora evidence packaging

Helper: `/workspace/work/package_living_flora_evidence.py`.
Target repository scope: `kevinrhaas/chicago-evidence`, `evidence/living-flora-2026-11-29`.

The initial helper was syntax-checked before use. Two authorized **progress** packaging runs have completed: the R3 recovery checkpoint at `/dev/shm/living-flora-evidence-progress-r3-recovery-v2-20261129T162139Z`, and the R5 checkpoint at `/dev/shm/living-flora-evidence-progress-r5-20261129T165000Z`. Their inspected manifests and hashes are recorded in `living-flora-package-progress-r3-recovery-v2-receipt.json` and `living-flora-package-progress-r5-receipt.json` beside this helper. No qualified/final phase has been executed and the helper has written nothing into the evidence repository. The parent owns evidence copying/publication and all qualification verdicts. This paragraph postdates both immutable stages; the earlier notes archived inside each retain their original pre-execution status.

The R5 progress stage contains 358 files and 111,192,592 logical bytes, all independently rechecked against manifest sizes and SHA-256. Manifest SHA-256 is `8df574847b8229f42d78f026ca58ef744ba5678877ed5efb9df0f92612153536`. It names current candidate tree `277a9e0d96d3338a59a98e2e4fe1a7df8de58070`, no committed head and no release/merge/served claim. Its original R5 plan binds the retained controller by SHA-256 `4c3f54dc4896630b39a8f590951e791a7a16c6a7c03c05db123a43a48db61565`. R4 and older Native history remain separate. The later camera-source V2 refinement is not retroactively inserted into this checkpoint.

## Progress checkpoint

Use an explicit new staging directory outside every Git checkout:

```bash
python3 /workspace/work/package_living_flora_evidence.py \
  --phase progress \
  --source-pin living-flora-candidate-r5-source.json \
  --output /tmp/living-flora-evidence-progress-YYYYMMDD-HHMMSS
```

`progress` archives the available records without making a complete Native, release, merge, settlement or served-preview claim. An actively changing log is saved as an explicitly marked prefix. Validated JSON records must remain unchanged while copied. A failed staging attempt leaves a `.partial-<pid>` directory and never replaces an existing checkpoint.

Automatic selection is limited to topic-named files and recognized Native/CI/visual/diagnostic artifact directories. App worktrees, published mirrors, prior Better Trees evidence and caches are excluded. `--include <exact-file-or-artifact-directory>` or `extra_files` in the release index adds raw future artifacts whose names the automatic selection does not recognize. The default total budget is512MiB; choose a measured explicit `--max-bytes` only when this topic's actual original reports/media require more. No source/publication tree is copied wholesale.

After inspecting the stage and verifying its manifest, the parent may copy the entire directory into a **new** `checkpoints/<timestamp>-<phase>-<source-prefix>/` path within the evidence scope. Verify every earlier checkpoint's files/hashes before and after, then commit only this scope and push normally. The helper refuses any output inside the app or evidence checkout and refuses an existing destination; it does not create/update the scope's top-level index, touch earlier checkpoints, or commit/push. Keep the existing precommit checkpoint and its original manifest unchanged.

## Source labels and negatives

- Candidate discovery reads every `living-flora-candidate*-source.json`. Each Native family's original plan/progress/qualification must name that pin's actual tree. A disagreement refuses packaging. There is no hardcoded corrected-tree alias.
- Every Native plan/controller is mapped by its original `source.candidate_tree`, which must match a discovered candidate. A filename such as `living-flora-native-r3-recovery-plan.json` adds a controller family for the same R3 tree. Its driver, the controller matching its recorded SHA-256, the storage-repair receipt, and source-bound before-recovery progress remain under that same tree. No new candidate or coverage is inferred from the word `recovery`; retained negatives and exact-source resumed positives keep their original statuses.
- Original plans may record `controller_sha256`, `native_controller_sha256` or `recovery_controller_sha256`. The packager binds matching retained topic controller bytes to the plan's actual candidate tree, validates the SHA-256 format and refuses missing or ambiguous bytes. It never edits a plan or infers launch-time proof from a runner filename. A historic plan with no controller digest still preserves its runner raw in `records/`; a later plan must record the digest at launch if exact candidate-specific controller proof is wanted.
- `history/candidates/b05a50277c492cff664d753d4c4a7354b92906c6/` retains the interrupted first Native attempt, initial candidate pin/patch and negative preliminary doctor-garden invocation. Its106.53s browser invocation exited1 because the publication was interrupted. The single actually reviewed still is a diagnostic, never a full published-release pass.
- `history/candidates/7f6dd1f225d7fc9002c804659b907fec6be78dee/native/` retains R2's successful1/16 and failed9/16, separately bound to R2. The failure found the source-use coverage report's stale liberties count. Neither part supplies R3 coverage.
- R3 tree `8631fe73ffb19fe7728b39a942de7068ed278932` regenerated the source-use coverage Markdown from 1,301 to 1,304 liberties. Its ENOSPC failure, resumed exact-source positives and later supersession remain earlier-source history whenever another tree is current. R4 tree `41ec5936a6664fc99fe01e3032baa5bb07c51aa2` integrated new Dev and corrected the conservatory shelter description, restarting Native in full. Neither R2 nor R3 parts qualify R4. Future candidates automatically get their own actual-tree folder, including a new candidate for any subsequent K13 fix; no pre-fix diagnostic becomes a post-fix pass. A later committed/canonical source has its own pin and keeps these local candidate histories separate.
- `diagnostics/negative-controls/` and `diagnostics/supporting/` keep old-function refusals and corrected shader/material results distinct. GPU diagnostics do not establish physical-device frame time.
- `sources/<tree>/` exports the exact topic source and guard files named by the known source pins, read from immutable Git tree objects. File SHA-256 and executable mode are checked. The first candidate, corrected candidate and a future final pin remain separately named; guard sources are included without the rest of a checkout.
- `records/` and future artifact folders retain raw job metadata, original log bytes, original ZIP containers, push/review/preflight/merge/ticket/served receipts and helpers. Raw records are never rewritten or normalized. Actual reviewed images are also copied from explicit review ledgers into `reviewed-images/<sha256>/`.

## Explicit phase gates

All phases require `--source-pin`; committed phases require that its `head` owns its claimed tree in Git. A source pin uses `candidate_tree` or `source_tree`/`tree`, plus `source_sha256` and `owned_files`. `head_before_commit` is never treated as a final committed head.

Beyond `progress`, pass `--release-index <JSON-file>`. This map points to the original or separately generated qualification receipts; it does not replace the project's qualifiers. Example keys, filled with actual existing files when ready:

```json
{
  "manual_native": "living-flora-native-r5-qualification.json",
  "manual_commit": "living-flora-manual-commit-receipt.json",
  "push": "living-flora-push-receipt.json",
  "native": "living-flora-final-native-qualification.json",
  "smoke": "living-flora-final-smoke-qualification.json",
  "stock-grid": "living-flora-final-stock-grid-qualification.json",
  "auxiliary": "living-flora-final-auxiliary-qualification.json",
  "visual": "living-flora-final-visual-qualification.json",
  "preflight": "living-flora-final-preflight.json",
  "visual_ledgers": ["living-flora-final-manual-visual-review.json"],
  "merge": "living-flora-final-merge-receipt.json",
  "settlement": "living-flora-final-settlement-receipt.json",
  "served": "living-flora-final-dev-preview-verification.json",
  "extra_files": []
}
```

| Phase | Required evidence |
|---|---|
| `native-qualified` | `native`: complete, exact32-residue coverage, matching candidate tree, explicit complete-before-manual-commit verdict. No pushed/final-head claim. |
| `pushed` | `manual_native`, `manual_commit`, `push`: exact manual tree and actual single-parent commit object, complete before-commit proof with timestamp ordering, explicit pushed verdict bound to current committed head. Its tree is resolved from actual Git; an existing CI push/dispatch receipt need not invent a second raw tree field. A later canonical final head needs its own truthful push receipt; it does not invent a manual precommit Native run for that automation. |
| `premerge` | Above plus current-source complete `native`, `smoke`, `stock-grid`, `auxiliary`, `visual`, passed `preflight`, and nonempty actual image-review ledgers. Each ledger/image must name the qualified head/tree, `actually_viewed:true`, local image path and exact SHA-256. This helper validates supplied completion/bindings; original section/report counts and performance policy are the qualifiers' responsibility. |
| `merged` | Above plus complete actual merge and settlement receipts. Merge is true and has a real SHA; settlement names all requested `tickets_done`, same merge SHA, and `own_lap_absent_after:true`. |
| `served` | Above plus complete served Dev receipt, same actual merge and source head/tree, and actual `served_commit`. Production is never promoted by this helper. |

The manual commit receipt uses the same interface as `living_flora_source.py`: `complete:true`, actual `head`, `tree`, single `parent`, `native_qualification`, exact `native_qualification_sha256`, and timezone-bearing `committed_at`. The parent also supplies `complete_native_before_commit:true`. This packager verifies the real commit/tree/parent, manual ancestry in final head, the exact qualification path/hash, and completion before the actual Git commit second and finer receipt timestamp. Final source pin references/hashes, when present, must agree. Original strict Native footers/step coverage and temporal proof remain the source guard's responsibility; this helper never substitutes another candidate's part.

For an early Native-only checkpoint, the release index can contain only the `native` key pointing to the active candidate's complete qualification. Add the later keys as actual evidence appears. Future receipt schemas should be examined and the helper adapted explicitly if necessary; do not edit raw receipts merely to satisfy its field names. Missing or mismatched evidence causes refusal. Use `progress` for honest durable preservation while anything remains incomplete.

Every stage carries a standalone README and `manifest.json` with original-path lookup, source IDs, capture states, exact hashes, sizes and modes. `capture_complete` means packaging finished; it never means tests passed. `release_qualification_claimed`, `merged_claimed` and `served_claimed` are separate and phase-bound. The final evidence scope should link the completed checkpoint and retain every earlier one unchanged.
