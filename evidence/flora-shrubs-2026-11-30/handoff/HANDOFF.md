# Flora handoff — T-3930

Status: wrapped for resume at 05:55 UTC on 1 December 2026 (23:55 Chicago on 30 November). Code and evidence are pushed. PR #2588 remains a draft with the project’s `resume` label; it has not merged. Required CI never received runners before wrap, and the original payload measurement remains incomplete.

## Delivery

[PR #2588 — clipped shrubs](https://github.com/kevinrhaas/chicago/pull/2588) is a saved draft with `resume`. Branch: `steward/t3930-natural-shrubs`. All source work and both tested Dev integrations are pushed. **Not merged yet:** browser qualification and queued GitHub checks remain.

- Feature: `16873f57f0cc54dd15b42871e6f50689d71d29a4`.
- First Dev integration: `eb6d8a9e191aa2b402e59fe4bc4feef3b5db7d32`, against `4c029016b49944f62574554bb443092bd7e405a2`.
- Pushed PR head: `40d37a4938b27a7dda26629294aa87da4a0f9507`, integrating Dev `ecd080ea181828b5b0ababdded3adc9dea5ced65`.
- Its fully preflighted tree: `81d42c8c60b7b0bf41c827bf5a6918e8372eb326`.
- Browser validation uses GitHub's proposed merge `f6fa37421b1576e0b88c9e64fb5a6c024e0b7116`, with newer Dev `9d65b71702f78633f3590c8e30d1f338c8801883` as first parent and the pushed PR head as second. The worktree is deliberately detached at that merge. Its tree is `99569cd417bda9e5fe191cc81a4c1f6b8b454188`.
- Pushed CI ref: tag `validation/t3930-pr2588-40d37a4938` points to that proposed merge. Keep it until every queued job has finished. Read the current PR head before merging. While it remains unchanged, use **source head `40d37a4938…`**, not the merge ref, as the guarded merge’s expected head.
- Dev merge and deployed preview verification: **pending**.
- T-3930 remains `review`, linked to PR #2588. The normal resume comment/label is applied. The lap lock was released and its status verified **free**; take a normal lap before the next integration.

Dev advanced after the saved test build: routing/performance PR #2585 (`09a033b3a9`) and then the broad 1871 landmark batch PR #2582. The last observed Dev ref is **`2129b9b1c62a3b66647ecce2664266a916ca1c76`**. The latter also changes shared liberties/status/derived files, 1871 lot data, fire fate entries and assets. These are not integrated into source head `40d37…` or the saved `f6fa…` build. Preserve them through the normal Dev-sync/re-derive/check process; the existing results remain dated evidence of their recorded tree. A final bounded Tower audit is recorded below.

## What changed

The two clipped globe arborvitae at 1824 Prairie exposed long branch arches around their foliage after the earlier opaque green body was removed. Supporting growth now stops and tapers inside the crown, child supporting branches start on retained wood, and small shrubs use shorter segments and finer radii. Retained outer clusters and irregular masked sprays fill cones, columns, globes and clear-stem standards.

The new regression checks supporting-branch attachment and the outer foliage band in four forms at four seeds. Existing seasonal, atlas-mask, quality, shadow, rooted-wind and fire/reset paths are retained. The work changes no planting identities, coordinates, authored size bands or fire-survival policy. Reconstructed appearance choices are recorded in `L-clipped-shrub-architecture-3930`.

The intended app delta is nine files: the model, its existing phenology test, one changelog entry, the liberty declaration and compiled register, roadmap/status, the dated flora-inventory addendum and source-use report. Upstream changes are preserved. The model SHA256 remains `616b555cc3e5aae40595ba13e9b7d87735641dac06b217ed79ea11ef673422a8`.

At the actual reviewed globe size, Full/near geometry falls from 6,108 to 3,652 triangles, about 40% fewer. Far adds eight supporting-wood triangles and keeps its twenty inner-foliage triangles. No ceiling was raised. Thirty-six ordinary-tree controls produced byte-identical geometry to baseline. These are template measurements, not a physical-GPU performance claim.

Earlier flora PR #2500 / T-3866 is already merged at `fcb13d7fca6860d4a87c1417d947a505ce425e3c`. Preserve that work and the prior placement corrections.

## Validation and evidence

| Check | Current result |
| --- | --- |
| Complete Native before feature commit | PASS: all 16 original partitions, Node 22.23.5, required readers enabled |
| Original full preflight on first Dev integration | PASS: 1,499 Native steps plus changelog and ticket-ID checks |
| Latest Dev merge regeneration | PASS: canonical resolver, 209 producers, second pass and final dependency pass |
| Original full preflight on latest integration | PASS: 1,503 Native steps plus changelog and ticket-ID checks; tested tree unchanged before commit/push |
| Actual published walking-height review | Complete: 48 unique frames, two shrubs × four seasons × three tiers × desktop/phone; zero recorded renderer errors |
| Same-pose before/after | Both shrubs, desktop Full summer; originals retained |
| Full published release smoke on proposed merge | PENDING: all twenty original workflow dispatches accepted at `f6fa37421b…`; stages 1–15 at both viewports must actually pass. All twenty actual jobs were still unassigned at 05:51 UTC |
| Supplementary local flora smoke | PASS stage 5 at mobile and desktop: 30 passed / 0 failed each, all detail tiers, zero page errors. Mobile 9m23s; desktop 16m48s. PASS mobile stage 14: 149 / 0, zero page errors, 8m33s. Desktop 14 and both viewports of 10/11 were unrun. Official CI Playwright 1.56.1 / Chromium 141; original assertions |
| Original boot-payload budget on proposed merge | Incomplete: three original 90-second readiness waits timed out; no byte-budget verdict. Isolated diagnostic found the scene ready at 83.9 seconds, with no captured page, console or failed-request errors |
| Final-head Native / moving-frame / upload CI | PENDING |
| Dev merge, deployment, ticket settlement | NOT DONE; saved as resumable draft, ticket remains review |

Evidence repository: [flora session index](https://github.com/kevinrhaas/chicago-evidence/tree/main/evidence/flora-shrubs-2026-11-30).

- Candidate source, patch, baseline/prototypes and Clark source image: `checkpoint-candidate`, commit `7a0d7c99014639183ef50cf079dd49c95626cf78`.
- Completed 48-frame review, contact grids and observations: `review-complete`, commit `98031bbd4dea4d9aa795c0d524b32da4e65cb881`.
- All sixteen correct-runtime Native transcripts/results: `native-complete`, commit `3bc8794110b1f9351e5afed1361b201186a1c00f`.
- First integration, full preflight and recovery patch: `preflight-base4c`, commit `7d7cbe666289d6050d2baf4e8fc0abfd51e1997c`.
- Latest integration: `preflight-latest/` contains the complete 1,503-step preflight, regeneration and final publication logs, source recovery patch and dispatch requests. No queued run is a pass.
- Final wrap: `wrap-final/` contains all three completed local logs, original-tool smoke readings, final refs/CI snapshot, PR body and resume/lap receipts.
- Browser history: `browser-checkpoint/` contains the incomplete payload attempts, observer and snapshot, interrupted unfiltered crawl and complete twenty-run resume index. Supplementary completed smoke logs are in `local-flora-smoke/`.

The earlier default-Node-24 attempt is retained as setup history and does not qualify Node 22. No assertion was relaxed. Old private 27/96/138-image plans were unrun historical plans; do not turn them into new release requirements or claim they passed. Use the project's existing checks and workflows.

## Historical placement and conditions

The bounded Water Tower review preserves Clark/T-3870's bare graded grounds. A final independent check at Dev `2129b9b1…`, compared with ECD, found only 22 added landmark fate entries in the fire file: existing entries, survival circles, zones and timing data are exact. Street-tree/context data, Clark treatment and the relevant tree-fire callers remain unchanged. New landmark geometry, changed lot data and resulting visible occlusion were not reviewed; this does not qualify the newer build visually. The photograph shows bare ground, kerbs, blocks and a few young bare trees; Kurz's intended lawn and shrub scheme does not establish planting in October 1871. The latest Dev audit found no core stems inside the grounds and no change invalidating the nearby-context census. Bulk Dev added 172 Lake Park ground trees elsewhere.

Two stems remain just east of the grounds: `tree.04497` at `(1143.85, 1149.30)` and `tree.04498` at `(1144.63, 1157.45)`. They fall within the tower's structural survival circle. Conzen attests the tower's survival, not these trees' individual fate. Future work should distinguish vegetation exposure from structural survival while preserving Tower/Ogden survival, the present placements, pre-fire/rewind and seasonal/detail behavior. No supported removal or relocation was found. Preserve the earlier 807 placement corrections and five Water Tower entrance/post moves.

T-3895 already supplies 1871 city-lot crops, flowers and shrubs. Seasons, snow coloring and fire/reset exist there. The coverage dossier now acknowledges that newer route; planting must not be called absent merely because it uses a separate renderer.

## Next useful flora batch

1. **1871 garden wind.** `lots-1871.js` is still blob `62e91a5eb124223112f9606ae76b0f56411413a8`: its existing crop, flower and shrub cards have no wind hook. Add the shared rooted gust to those three meshes, keep soil/fences/props rigid, preserve placements, seasons and fire/reset, and keep Light on coarse motion. This is the clearest confirmed visible gap.
2. **Conditions and handovers.** Audit its 130/95/60 m reaches and 12 m redeal on a walking route before claiming popping. Check winter hedges, whose winter branch omits the char multiplier used by the other branch, in an actual burning winter view. Rain/wetness, drought and snow loading remain separate appearance gaps; fire itself is already implemented.
3. **Walking detail and character.** Broader species silhouettes, bark/trunk flare, finer twigs, ground contact and close leaves remain future work. The present batch fixes the supporting shrub framework; it does not establish photographic perfection across the city.

Keep each batch bounded, source-labelled and scalable. Do not invent period planting or raise graphics ceilings to hide an appearance problem.

## Resume and delivery runbook

Workspace: `/workspace/work/flora-shrubs`; app: `chicago/4d`; scratch: `/workspace/scratch/flora-shrubs-3930`. The original `/workspace/chicago` checkout remains preserved. The feature branch is pushed at `40d37a4938…`; the worktree is deliberately detached at the proposed merge `f6fa37421b…` for browser qualification. Do not check out or republish while a browser gate is running.

Runtime: prepend `/workspace/scratch/flora-venv/bin` to PATH. It supplies Node 22.23.5, the required Python readers and real GNU bc. Set `NODE_PATH=/opt/codex/cua_node/lib/node_modules`, `PW_EXECUTABLE=/usr/bin/chromium` and `C4D_GATE_REQUIRE_READERS=1`. No Blender is needed. Source, tickets and evidence pushes work; do not print credentials.

Both full preflights and the final publication completed successfully. The publication identifies build `f6fa37421b`; source and published model hashes match. The initial local unfiltered smoke passed the mobile startup, gardens and other initial sections, then was deliberately stopped to move remaining validation to the CI browser version and focused flora sections. Its partial `final-smoke-full.log` is **not a full pass**; `local-full-attempt-status.json` records the interruption.

The original boot-budget command exited 2 with `page.waitForFunction: Timeout 90000ms exceeded.` on system Chromium 154, official Chromium 141 alongside the crawl, and an isolated official-browser attempt. The last attempt used a logging-only external observer: it changed no source, browser options, assertion, timeout or verdict. The retained snapshot shows `api.ready: true`, `api.error: null`, first rendering/ready at about 83.9 seconds, all essential phases ended, and no captured page/console/request errors. The tool still timed out before measuring bytes. This does not establish a payload-budget breach or a pass; investigate its animation-frame polling and confirm on the original command in suitable conditions. Do not increase the timeout to label this green.

Local runner `69938` has completed; no local browser gate is running. Three of eight planned supplementary legs completed successfully: mobile 5, desktop 5, mobile 14. All have original `SMOKE PASS` footers, zero page errors and both vendor checks. Stage 5 has 17 staged + 13 always-on checks at each viewport; mobile 14 has 136 + 13. Times are 9m23s, 16m48s and 8m33s. Desktop’s assertion pass exceeds the steward ten-minute envelope and establishes no ten-minute margin. No assertion or deadline was changed on this uncapped Cloud execution environment.

The runner stopped starting new legs in the wrap window. Desktop 14 and mobile/desktop 10/11 remain unrun locally. The three readings were filed through the original `dev-smoke-state.mjs record`; the resulting register and transcript are archived in `wrap-final/`. The transient measurement file was restored byte-for-byte, leaving the tested source clean. The interrupted earlier unfiltered crawl remains a partial run, never a full pass.

Source commit/push, ticket review write, app ticket refresh and publication are complete. Keep source and publication fixed during smoke. The separate ticket clone is `/workspace/chicago-tickets`; `CHICAGO_TICKETS_DIR` selects it. Ticket commands also mirror `tickets.json`, so perform any further writes after browser gates.

The existing `chicago-4d-smoke.yml` workflow accepts viewport/stage dispatch inputs and has no cancelling concurrency group. All twenty requests are already accepted: canonical ranges `1-2`, `3-4`, `5`, `6-7`, `8`, `9-10`, `11-12`, `13`, `14`, `15` at mobile and desktop. **Do not redispatch duplicates.** Verify each run's source and actual stage/viewport, retain logs, and require complete coverage. Individual staged passes are not the whole gate. Run the original boot-budget check as well. The dispatch workflow's 150-minute watchdog differs from nightly's 40-minute per-leg watchdog; assertions are unchanged. The connected tools lack dispatch, so the authenticated `gh` CLI drove the existing workflow. The final proposed-merge diff budget recommends stages 3, 5, 10, 11, 13 and 14 at both viewports; those alone remain partial coverage.

At 05:51 UTC / 11:51 PM Chicago, actual jobs remained unassigned: twenty smoke, eight Native parts and two moving/upload. No step had begun; there is no actual CI pass or failure yet. Earlier inspection found a large account-level runner queue and no observed runner setup failures; GitHub Status reported Actions operational. Do not cancel other people's jobs. `final-smoke-run-index.json` lists all twenty IDs and requested legs; verify actual stage/viewport from their eventual logs. Superseded pilot `46574817909` on old head `eb6d8a9e…` was cancelled and cannot qualify the final head. Final PR workflow IDs are Native `46578573910` and moving frames `46578573880`.

Resume in this order: inspect the PR and current Dev, take the normal lap, preserve the saved shrub fix through normal integration/re-derivation, and run the project’s required checks for the resulting branch. Read the twenty existing runs before scheduling anything again; all recorded requests target `f6fa…`, and they are not evidence of a later composition. Complete the original payload measurement with an actual byte-budget verdict. Use the existing process and assertions; no private release framework is required.

Only when required CI and the complete smoke are green: mark PR ready, merge to Dev with an expected-head guard, verify the deployed build/model, release the lap lock, confirm T-3930 settles done, and push final evidence plus this handoff. No production promotion.
