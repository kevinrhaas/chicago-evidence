# Living flora CI retention helpers — prepared only

These are new external files under `/workspace/work`. They have **not** been run against the app, GitHub, logs, artifacts, or incomplete release evidence. Only syntax/static checks were performed. Parent must review before use. No app file, index, branch/ref, browser, workflow, credential, or old evidence/source root was changed.

## Frozen source interface

`living_flora_source.py` exports `W`, `R`, `A`, `digest`, `git_env`, `work_file`, `load`. `R` is `/workspace/work/living-flora`. Importing the module is inert. `load()` reads `/workspace/work/living-flora-final-source.json` and local Git/evidence only. It performs no fetch, checkout, stage, reset, regeneration, commit, or recursive old-helper import.

Required final-source fields:

- `head`, `tree`, `base`: actual final 40-character Git object IDs.
- `pr`: actual positive integer PR number; no previous PR number is baked into any helper.
- `branch`: actual `steward/...` branch.
- `source_sha256`: nonempty map of repository-relative paths to 64-character SHA-256s, including the frozen authored source and gate/workflow files the parent intends to bind. Each byte hash is checked against both working file and actual final-head Git blob.
- `runtime_steps: 1475`, `every_part_steps: 3`, `declared_steps: 1472` for this batch.
- `native_qualification`: path to the **complete** current before-manual-commit Native qualification, expected `living-flora-native-r2-qualification.json` for candidate tree `7f6dd1f225d7fc9002c804659b907fec6be78dee`.
- `manual_commit_receipt`: path to the actual commit receipt described below.
- Optional `source_absent`: repository-relative paths required absent, including dangling symlinks.
- Optional `native_qualification_sha256`, `manual_commit_receipt_sha256`: additional pinned evidence hashes.

The actual manual-commit receipt must contain:

- `complete: true`
- `head`: actual manually authored commit SHA.
- `tree`: the tree that completed the original full Native before this commit.
- `parent`: actual single parent of that manual commit; must equal Native source's `head_before_commit`.
- `native_qualification`: the same complete Native qualification path as the final source.
- `native_qualification_sha256`: actual digest of that complete qualification file.
- `committed_at`: timezone-bearing ISO timestamp recorded after the actual commit completed.

The guard verifies actual primary HEAD, final Git tree, exact index, clean working source, file bytes, manual Git parent/tree, manual commit ancestry in final head, every Native source-byte hash against the actual manual commit, original check.sh hash, 1475 declarations/3 repeated prerequisites/1472 ordinary steps, complete raw log hashes, strict readers/base metadata, successful original footers, the original 590-second per-part outer-cap declaration, and independently recomputed exactly-once coverage of all 32 residues. Retained negative/timed-out attempts contribute no coverage. It compares completion times against the actual Git commit second and finer receipt timestamp. It returns the supplied map with computed `manual_head`/`manual_tree` fields added.

The guard does not reinterpret the older superseded `b05a...` candidate or partial logs as proof of the current tree. It does not follow any previous tree-refinement source chain. The final CI qualification remains separate from this precommit proof.

## Prepared helpers and later order

1. `prepare_living_flora_stock_proof.py` produces `living-flora-final-integration-proof.json`, comparing the same six original stock tools/policies with this batch's `base`, Native-qualified `manual_tree`, and final tree. No previous batch proof is read.
2. `index_living_flora_ci.py` reads current-head workflow metadata through the existing managed `vegetation_github_api_read.read`, updates only `living-flora-push-dispatch.json`'s `ci_runs`, and produces `living-flora-final-ci-index.json`. It does **not** dispatch anything. It requires push receipt head/PR/branch to match the final source and rejects duplicate accepted names/run IDs. Required automatic jobs remain Native and moving/upload.
3. `plan_living_flora_ci_retention.py` preserves original raw job fields/timestamps into `living-flora-final-ci/jobs/...` and plans which completed logs need downloading in `living-flora-ci-retention-plan.json`. It does **not** download job logs.
4. Parent obtains original job logs with connected tools and saves the exact decoded transcripts to each planned `log` path. `mirror_living_flora_retained_logs.py` hashes/binds existing raw transcripts to original job metadata and mirrors Native/smoke logs to their qualifier paths. It does not turn missing or partial logs into a pass.
5. Parent lists/downloads original grid artifacts with connected tools. `retain_living_flora_grid_artifact.py` accepts `{artifact: <original metadata>, download_url: <connector-returned URL>}` on stdin. It retains the untouched ZIP, requires its original SHA-256 digest, exact one-report archive member, source/run/branch binding, and matching successful job metadata. Reports remain one of the original 15 expected stock artifacts. Existing retained ZIPs are validated before reuse.
6. Run the four `qualify_living_flora_{native,smokes,stock_grid,auxiliary}.py` helpers only when their evidence is ready. Their output files are `living-flora-final-{native,smoke,stock-grid,auxiliary}-qualification.json`. Missing smoke/grid reports remain explicitly `complete: false` with nonzero exit; Native/auxiliary require all inputs. No old pass, report, or PR is inherited.

All future shell invocations should keep the existing credential rule: `env -u GH_TOKEN -u GITHUB_TOKEN -u CHICAGO_TICKETS_DIR ...`. Helper-local Git commands already use a sanitized environment. No credential is read, copied, or printed.

## Existing dispatch receipt/plan interface retained

The parent supplies `living-flora-push-dispatch.json` with `head`, `branch`, `pr`, `pushed`, `complete_dispatches`, `dispatches`, and indexed `ci_runs`. The original planned body is `living-flora-dispatch-plan.json` with `branch` and nine `dispatches`. Each entry retains original `name`, `workflow`, `parts`, and `input`; accepted entries add `accepted`, `run_id`, and provenance. Input refs must equal the final branch.

The smoke partition remains the proven eight dispatches, desktop sections 1–15 and phone sections 1–15 exactly once: `desktop_13`, `phone_1to5`, `phone_6to10`, `phone_11to15`, `desktop_1to4`, `desktop_5`, `desktop_6to10`, `desktop_11to12_14to15`. `standard_grid` is the ninth dispatch. The adapted smoke qualifier additionally requires literal stage selectors (including ranges/comma ranges) to expand to their recorded `parts`, so coverage cannot be asserted from contradictory metadata.

If late duplicate dispatches occur, the existing explicit retirement receipts must name this final source/PR/run and prove cancellation accepted or success already completed. Retired logs are retained separately, marked not release coverage, and may not fill missing release sections. Unaccounted dispatches refuse auxiliary qualification.

## Preserved qualification boundaries

- Eight actual Native CI checkout logs and the required summary, original success footers/counts and step duration bound. The parsed actual merge commit must have this PR head as second parent. A missing commit object may be fetched **only when the Native qualifier is explicitly run later**, using exact SHA with `--no-write-fetch-head --refmap=`; no ref checkout or old-root mutation occurs.
- `vegetation_exact_note_folds.verify_folds` remains unchanged: only exact official pending-entry folds may differ between final source and tested merge tree. Any functional difference refuses.
- Both published smoke viewports, all 15 sections exactly once, complete original success summary and zero page errors, actual checkout SHA/job/run/log hashes.
- Every original stock report ZIP and source/job binding; original invocation text and build stamp in each job log; no remeasured substitute report.
- Original performance ceilings and exact CPU policy: unregistered hosts remain **unheld measurements**, with no registered-budget-pass claim. No CPU alias, threshold, assertion, timeout, workflow, or shared generic parser was changed.
- Original twelve moving cases and upload-release footer/assertions, actual tested-merge binding, all selected workflow verdicts, skipped jobs and retired runs labelled explicitly.

Shared `vegetation_github_api_read.py`, `vegetation_smoke_log_qualification.py`, `vegetation_pr_final_grid.py`, `vegetation_stock_frame_budget_audit.py`, and `vegetation_exact_note_folds.py` were kept unchanged. Prepared helpers are adaptations of the prior proven retention/qualifiers, with new namespace, fresh source guard, and additional identity/coverage checks.

Syntax/static receipt: `/workspace/work/living-flora-ci-helper-preparation.json`. This receipt certifies preparation and syntax only; it is not a source, test, CI, performance, visual, or merge qualification.
