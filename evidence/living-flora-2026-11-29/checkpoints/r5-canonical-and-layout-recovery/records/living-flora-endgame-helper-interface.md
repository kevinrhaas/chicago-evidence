# Living flora merge and served-preview helpers — prepared only

These five new helpers have been written and syntax/static checked only. They have not been imported or executed against the app, GitHub, Git refs/index, ticket clone, browser, or evidence repository. Parent reviews them before any use. No final PR number, source head/tree, Native candidate, base, or merge success is assumed.

## Files

- `living_flora_endgame_common.py`: inert small readers around the new strict `living_flora_source` guard, the unchanged managed GitHub reader, and unchanged exact-note-fold reader. Importing is inert.
- `guard_living_flora_merge.py`: later read-only release guard that writes a concrete expected-head squash request; it never merges, dispatches, labels, or promotes.
- `verify_living_flora_actual_merge.py`: later verifies the actual squash result against that guard and the live merged PR.
- `settle_living_flora_verified_merge.py`: **post-merge observer by default**, run only after actual merge verification. Explicit flags separately permit own-lap release or the whole canonical settlement CLI.
- `verify_living_flora_served_dev.py`: later GET-only Dev-preview and Git-lineage verification; it never deploys or dispatches anything.

All use `/workspace/work/living-flora-final-source.json` through strict `living_flora_source.load()`. That source and the actual complete precommit Native pointer/manual-commit receipt are dynamic. Superseded partial candidates never provide current proof. The source helper's only current batch count assumption is the parent's unchanged 1475 runtime/3 every-part/1472 ordinary declarations.

## Additional state the parent supplies after the PR exists

Default `living-flora-state.json` (or final-source `release_state` path):

- `pr`, `head`, `branch`: exact final-source identity.
- `tickets: ["T-3866"]`, or the same explicit final-source `tickets` list if expanded by the parent.
- `lap_owned: true` while preparing the merge.
- `lap_marker_ref: "refs/heads/lap/pr-<actual PR>"`.
- `lap_marker_oid`: exact SHA of the marker this run actually acquired.
- `lap_status`: actual saved `ticket.mjs lap <PR> --status` output, including holder identity.

Default `living-flora-final-premerge-threads.json` (or final-source `review_threads_receipt` path) must contain `complete: true`, `pr`, `head`, `captured_utc` with a timezone, and the complete connected-tool `review_threads` array. The guard requires it be captured within ten minutes and every thread resolved. Empty means actually read empty, never unread. The guard also reads all REST review pages and rejects effective outstanding change requests; a later explicit approval/dismissal supersedes that reviewer's earlier request, while an ordinary comment does not.

Default `living-flora-final-preflight-part2of32.json` (or final-source `preflight_receipt` path) follows the proven supported-part preflight receipt: `kind: "preflight"`, `passed`, `exit_code`, `timed_out`, `head`, `source_tree`, `log`, `log_sha256`, plus the original run metadata. The guard rehashes its actual log and requires the original final `PREFLIGHT PASS`. It does not claim that this one partition supplies the complete Native gate; the complete precommit Native and eight actual CI parts are separately required.

## Release guard inputs and behavior

The existing new-namespace receipts are required, all complete and bound to actual final head/tree:

- `living-flora-final-native-qualification.json`
- `living-flora-final-smoke-qualification.json`
- `living-flora-final-stock-grid-qualification.json`
- `living-flora-final-visual-qualification.json`
- `living-flora-final-auxiliary-qualification.json`
- `living-flora-final-ci-index.json`

The guard rehashes retained Native/smoke/stock raw logs, re-reads the original 15 stock ZIP/report/job bindings through unchanged `vegetation_pr_final_grid`, and re-reads the exact original CPU/viewport frame limits through unchanged `vegetation_stock_frame_budget_audit`. Original unregistered-host measurements remain explicitly unheld, never registered-budget passes. No workflow, cap, limit, assertion, profile, or parser is changed.

For visual proof it binds the validation agent's `living-flora-final-visual-qualification/v1` receipt directly. It requires the actual eight year/viewport cases, all four years/seasons/three tiers, real vines, evergreen view, the sheltered conservatory subset, before/catching/burnt/rewound/reset fire states, quiet programs/LOD and zero real errors, `all_images_actually_viewed`, and the actual image count. It rehashes source snapshot/input-index receipts, every case's original report/invocation parts, every image, viewing ledger, `camera_source_proofs` receipt and every `camera_proof_dependencies` path/hash. The nonempty dependency registry binds the unchanged-byte K13 camera source proof and its current-source revalidation helper; the visual qualifier verifies that dependency chain. The guard also requires coverage.camera_revalidation_chain_verified:true from the actual final visual qualification. Multipart cases iterate `case.parts`; a single-part case may retain top-level paths for compatibility. The visual qualifier must explicitly certify `coverage.sheltered_conservatory_views` and `coverage.k13_source_proofs_verified` after the source/material-role/postbatch checks and real inside/outside summer/winter Full/Light subset. No old eight-view Water Tower ledger is substituted. Summary receipts remain in `/workspace/work`; report/invocation/image artifacts may be under the explicit task-scoped `/tmp/living-flora-final-visual-<revision>/...` roots. The frozen `/tmp/living-flora-final-published` snapshot remains independently receipt/Merkle-bound by the visual qualifier. No copy or mutation of these artifacts occurs.

The guard reads every selected live CI workflow identity/attempt/status again and requires success, with no unaccounted dispatches. It checks canonical T-3866 is actually `review` and points at this PR in `kevinrhaas/chicago-tickets` main. It checks this run's own exact lap OID and live held status using the committed ticket tool's marker age/holder rule (the CLI's exit-3 semantics), reads fresh Dev/PR-head/PR-merge refs, fetches missing **exact commit objects only**, and requires GitHub's current merge ref parents equal live Dev plus this head. Its tree must differ from the actual green CI merge tree only by the unchanged strict literal-preserving official changelog fold rule. Any functional Dev delta refuses and requires a new qualified source. It requires a current open, ready, clean PR into Dev, no owner `hold`, and rechecks refs did not move during the guard.

Outputs:

- `living-flora-final-merge-guard.json`: source/CI/visual/review/ticket/lap/live-Dev bindings and exact qualified composition tree.
- `living-flora-final-merge-request.json`: concrete connected-tool arguments `{repository_full_name, pr_number, expected_head_sha, merge_method: "squash"}`.
- `living-flora-final-premerge-reviews.json`: actual paginated review snapshot.

The guard does not call merge. Parent uses the already authorized GitHub merge tool with these expected-head arguments immediately after reviewing the successful guard. If refs/head/checks move, run the guard again. Production remains outside this request.

## Actual merge verification

Parent saves the actual connector merge result payload as `living-flora-final-merge-response.json` (`merged`, `sha`, optional message). `verify_living_flora_actual_merge.py` requires the saved request equal the guard's expected-head squash request, the actual response say merged, the actual Git commit have **one parent equal the freshly guarded Dev SHA**, and its tree equal the guarded composition exactly. It then reads the actual merged PR, actual merge SHA/head/base/state/date and repository identity. It cannot infer success from a request, a green PR, or a message.

Outputs `living-flora-final-merged-pr.json` and `living-flora-final-merge-receipt.json`, with guard/response hashes. It makes no ticket-done or served-preview claim.

## Separate canonical settlement and own-lap release

`settle_living_flora_verified_merge.py` requires the actual verified merge receipt and live PR still agree. **With no flags it only observes automatic canonical settlement.** It requires the primary's private ignored tickets clone be on `main`, clean, and equal to freshly fetched `origin/main` after a permitted fast-forward. A clean local HEAD ahead of or divergent from canonical main is refused; `merge --ff-only` alone is insufficient to prove no unpublished commits. Owned ticket identity/state/PR is read only from YAML frontmatter at the actual fetched canonical SHA, so quoted body examples cannot certify a state.

If T-3866 is still `review`, default mode writes a pending observation and exits 3 without invoking `ticket.mjs settle` or touching any lease. The canonical repository's scheduler can close it while the Dev preview deploys. **`--release-own-lap`** explicitly permits exact-own-OID release after the actual verified merge even while canonical settlement remains pending. That receipt truthfully records the released lease and pending ticket independently. Later no-flag polling completes only when all owned tickets are done and the own lap is absent.

**`--run-canonical-settle` is a separate explicit mode, never the default.** The project's unscoped `ticket.mjs settle` processes ALL review tickets: it can close unrelated merged tickets, reopen unrelated closed-unmerged tickets, unblock their `blocked-tech` successors and rewrite queue/generated exports. This mode therefore records that whole scope. Immediately before the CLI it again requires `main`, clean status and HEAD exactly equal to fetched `origin/main`, rejecting unpublished commits. It detaches a multiply linked ignored app ticket mirror only in this explicit mode. It snapshots all non-`.git` ticket files including ignored generated exports plus the app mirror, retains every observed changed file before/after with hashes/modes, every affected ticket frontmatter/state/blocker transition and every successor unblock, and preserves the raw CLI log. Concurrent remote changes the CLI pulled are labelled observed changes rather than all attributed to this invocation. A timeout stops the process group; failure, unpublished commits or local edits produce a pending receipt and no lease action.

The project CLI's `lap --status` also fetches a ref, which can update FETCH_HEAD/tracking metadata; `lap --release` currently deletes a ref without an expected OID. These wrappers read the same committed `RUN_HOURS`/`markerDead` rule and actual marker timestamp/holder from the exact saved object, without invoking the ref-writing status path. Settlement then executes the same authorized lease deletion as a Git compare-and-swap: `--force-with-lease=<exact own ref>:<saved own OID>` with only that ref's deletion. A renewal/transfer cannot be deleted between check and push. An already absent marker is recorded as observed absent; the helper never claims it released a lease in that case. No other lease is swept or released.

Raw logs, optional global-CLI before/after artifacts and every observation have unique timestamped folders under `living-flora-postmerge-observations/`, so a retry cannot overwrite an earlier attempt. `living-flora-final-settle-latest.json` records every complete or pending observation; `living-flora-final-settle-receipt.json` is written only when tickets are actually done and own lap actually absent. The external living-flora state records pending/done and held/released facts separately. The strict source guard is checked again after observation. There is no production action.

## Live Dev verification

`verify_living_flora_served_dev.py` requires the actual verified merge receipt, GETs only `https://dev.chicago.polecat.live/4d/dev/`, adds no-cache/nonced query fields, and checks response host/path, `build.json` Dev tier/ref and its actual resolved Git commit. It requires the served commit descend from this actual squash and lie on actual current Dev lineage.

The owned served payload is derived from the complete Native receipt's actual `source.owned_files`, never an old fixed module count: every owned runtime JS must equal the final qualified source SHA byte-for-byte, every owned data JSON must be semantically identical, and `data/gardens/1835.json` plus `data/liberties.json` are explicitly required. It checks the actual walk HTML's Dev banner and noindex marker. **After all feature/data/HTML GETs it GETs `build.json` again**, records both full captures with timestamp/hash/commit SHA, and requires identical body hashes and commit SHA before setting `stable_deployment_during_payload_reads: true` or `complete: true`. A deploy that changes during reading is pending and must be observed coherently again. Missing/different bytes remain pending/failed, not an improvement claim.

It also applies the unchanged exact-note-fold check between the actual merged tree and served tree. If later unrelated functional Dev commits exist, it reports those paths as **not qualified here** and never calls the full served tree tested by this batch; the specific owned feature payload must still match all source hashes/JSON semantics exactly. This preserves the prior served-verifier's feature-scoped descendant allowance without hiding later changes.

Outputs `living-flora-final-dev-preview-latest.json` for every observation and `living-flora-final-dev-preview-verification.json` only for an actual complete positive proof. Exit 0 means verified; exit 3 means pending/failed with the actual reason recorded. Polling never dispatches a deployment. A needed exact Git object may be fetched without writing branch refs or FETCH_HEAD; no checkout/reset/stage occurs.

Preparation receipt (syntax/static only): `/workspace/work/living-flora-endgame-helper-preparation.json`. The prior prepared revision and its SHAs were preserved before these review fixes at `/workspace/work/living-flora-endgame-helper-revisions/20261129T164425938340/` (`preservation.json` SHA-256 `5e855e8d4178776df71e9edabb8f33bb18cae7e8e552bc77aa46015c678b85fa`). Review these helpers before any execution. No saved preparation receipt is a merge, test, visual, performance, ticket, or served-verification result.
