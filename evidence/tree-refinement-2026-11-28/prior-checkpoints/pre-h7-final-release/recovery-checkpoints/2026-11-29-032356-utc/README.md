# Better Trees recovery checkpoint

Saved 2026-11-29T03:23:56.870659+00:00 for [PR #2443](https://github.com/kevinrhaas/chicago/pull/2443).
T-3740, T-3833, T-3834 and T-3835. User authorized merging to **Dev when green** and
explicitly requested this backup because GitHub Actions is unreliable. Production is out of scope.

## Exact source and current status

- GitHub feature head already pushed: `e16b16d95772db1b06b5a3346b63c0b7540a7466`, tree `cdb6c2403e042e17af7bde31fb476ad6a072e8dc`.
- Resolved, uncommitted integration tree: **`9f5d54b7edd6bc790053ffc76a0847e2b0606a3b`**, based on Dev `972d9bfbb3a6a09f1ece595659925252ff8de44c`.
- All functional tree changes and every upstream declaration are preserved. Original modes
  were restored; three gzip metadata-only differences have identical uncompressed data.
- This local 1,467-check Native gate is **in progress**: 6 successful calls cover
  10/32 residues at this snapshot. Timed-out calls are retained and do not count as passes.
  Active logs are partial snapshots. **There is no complete working-Native pass yet.**
- The prior feature head has complete green Native CI (1,466 checks), full published smoke
  (1,565 assertions), all 15 stock ZIPs and 40 seasonal/entrance views. Those remain separately
  source-labelled in the main evidence folder; they are not passes for this later working tree.
- **Not merged.** Fresh release checks on the final current-Dev head remain required.

## Recover and continue

1. First inspect the current PR head and the running local session. Work may have advanced
   after this checkpoint. In the original workspace, session 75026 is the Native supervisor;
   `tree-refinement-h5-working-native-driver.log` and the qualification JSON show its verdict.
   Do not start a duplicate supervisor while it is alive.
2. If the workspace is gone, run `bash restore-working-tree.sh /path/to/a-new-checkout`.
   It fetches the two source commits and imports the verified 19-object incremental pack,
   restoring the exact working tree and its real pending merge without creating a commit.
   Node 22 and the project's canonical Native dependencies/recovery inputs are still required.
3. Verify the exact tree and original input hashes. Validate completed transcript hashes before
   reusing any same-tree residues; finish every remaining residue using supported partitions
   and original strict readers/base/caps. A timeout or partial log is never positive coverage.
   When uncertain, run the whole original partitioned gate on the restored source.
4. Only after complete Native, use `commit_tree_refinement_h5_qualified_integration.py`
   with the original workspace layout, or follow its guarded steps, to commit and push the
   exact qualified manual merge. This checkpoint does not waive the before-commit gate.
5. Dev has since accepted email/visibility changes (last observed `e0eaeb883eba4efd58ada1b411ec63fabdcc344d`).
   The prepared `update_tree_refinement_h6_on_github.py` uses GitHub's standard branch update,
   then pins the new source in the second private checkout. H5 stays immutable in the first.
   That script and H6 release helpers are saved **for the next phase; they have not run**.
6. When Actions is working, obtain complete original current-head Native CI, all 15 published
   smoke sections at both viewports, all 15 original stock reports, moving/upload gates,
   supported preflight and fresh all-season published review. Preserve accepted run identities;
   reconcile a delayed request before retrying a dispatch. No limits, flags or CPU aliases change.
7. Refresh reviews and the exact owned lap, publish reviewable evidence, then use the expected-head
   squash into Dev only when green. Verify the actual merge parent/tree, settle the four canonical
   tickets, release only the owned lap, verify served Dev and publish final evidence.

The immutable feature checkout `/workspace/work/better-trees-refinement` stays at H4.
The protected earlier seasons checkout must retain HEAD `e4ec8d6b65022738f70273ce16481e96d145423c`
and origin/dev `55233a0769723ce6eb14478e7b9cf66e295be20d`. Do not fetch or reset it.
Canonical tickets live in the separate chicago-tickets repository. Do not delegate to sub-agents.
The saved lap is time-limited: re-read its current ownership before renewing or releasing it.

## Contents

- `git-tree/`: verified incremental Git pack/index/reverse index and exact new object IDs.
  All unchanged code/assets already reside in the two named GitHub commits, so they are not duplicated.
- `native-progress/`: completed receipts/transcripts/timings plus explicitly partial active logs.
- `working-records/`: source identities, canonical regeneration/resume, preservation, setup repairs,
  exact Native state and the original feature-head qualifications.
- `setup-negatives/`: the retired mode/disk-full attempt; it never counts as a full pass.
- `resume-tools/`: original controller and prepared guarded next-phase helpers. Their absolute paths
  must be adapted if restoring elsewhere. Application tests and policies remain the originals.

The pack was verified against the exact object-set difference between the working tree and both
remote source snapshots. `manifest.json` binds every checkpoint file except itself by SHA-256/size.

Saved setup helpers include the permission-preservation and atomic-write repairs. Earlier interrupted runs remain recorded with their actual errors.

## Observed Actions blocker

Upstream Dev Native run [46218355005](https://github.com/kevinrhaas/chicago/actions/runs/46218355005) cancelled all eight jobs before assigning a runner. Its check annotation says: **“GitHub Actions has encountered an internal error when running your job.”** Raw run/job/check/annotation records are in `actions-error/`. Local validation continues; fresh Actions gates are required before merging.

## Updated local progress — 2026-11-29T03:41:07.919745+00:00

10 successful calls cover 18/32 residues. The original gate remains in progress; capped/partial calls do not count. `resume-state.json` and `native-progress/` contain this newer snapshot. The immutable first-checkpoint commit still preserves the earlier snapshot.
