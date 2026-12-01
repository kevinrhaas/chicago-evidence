# Flora handoff — T-3930

Status: active delivery, begun 30 November 2026 in America/Chicago. This draft is updated through the final merge. Target: completed green work into Dev around midnight; production promotion is separate.

## Delivery

[PR #2588 — clipped shrubs](https://github.com/kevinrhaas/chicago/pull/2588) is drafted. Branch: `steward/t3930-natural-shrubs`. The feature and first tested Dev integration are pushed. The newer Dev batch is integrated locally and is being validated before its integration commit. **Not merged yet.**

- Feature: `16873f57f0cc54dd15b42871e6f50689d71d29a4`.
- First Dev integration: `eb6d8a9e191aa2b402e59fe4bc4feef3b5db7d32`, against `4c029016b49944f62574554bb443092bd7e405a2`.
- Current integration base: `ecd080ea181828b5b0ababdded3adc9dea5ced65`.
- Current staged tree: `81d42c8c60b7b0bf41c827bf5a6918e8372eb326`.
- Final delivery head, Dev merge and preview verification: **pending**.
- T-3930 is `review`, linked to PR #2588. A live `lap/pr-2588` lock protects the work; release after merge or an explicit handoff.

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
| Original full preflight on latest integration | RUNNING; no final verdict yet |
| Actual published walking-height review | Complete: 48 unique frames, two shrubs × four seasons × three tiers × desktop/phone; zero recorded renderer errors |
| Same-pose before/after | Both shrubs, desktop Full summer; originals retained |
| Full published release smoke on final head | PENDING: every stage 1–15 at both viewports must pass |
| Final-head Native / moving-frame / upload CI | PENDING |
| Dev merge, deployment, ticket settlement | PENDING |

Evidence repository: [flora session index](https://github.com/kevinrhaas/chicago-evidence/tree/main/evidence/flora-shrubs-2026-11-30).

- Candidate source, patch, baseline/prototypes and Clark source image: `checkpoint-candidate`, commit `7a0d7c99014639183ef50cf079dd49c95626cf78`.
- Completed 48-frame review, contact grids and observations: `review-complete`, commit `98031bbd4dea4d9aa795c0d524b32da4e65cb881`.
- All sixteen correct-runtime Native transcripts/results: `native-complete`, commit `3bc8794110b1f9351e5afed1361b201186a1c00f`.
- First integration, full preflight and recovery patch: `preflight-base4c`, commit `7d7cbe666289d6050d2baf4e8fc0abfd51e1997c`.
- Latest integration, final smoke/CI logs and merge proof: to be added with the final update.

The earlier default-Node-24 attempt is retained as setup history and does not qualify Node 22. No assertion was relaxed. Old private 27/96/138-image plans were unrun historical plans; do not turn them into new release requirements or claim they passed. Use the project's existing checks and workflows.

## Historical placement and conditions

The bounded Water Tower review preserves Clark/T-3870's bare graded grounds. The photograph shows bare ground, kerbs, blocks and a few young bare trees; Kurz's intended lawn and shrub scheme does not establish planting in October 1871. The latest Dev audit found no core stems inside the grounds and no change invalidating the nearby-context census. Bulk Dev added 172 Lake Park ground trees elsewhere.

Two stems remain just east of the grounds: `tree.04497` at `(1143.85, 1149.30)` and `tree.04498` at `(1144.63, 1157.45)`. They fall within the tower's structural survival circle. Conzen attests the tower's survival, not these trees' individual fate. Future work should distinguish vegetation exposure from structural survival while preserving Tower/Ogden survival, the present placements, pre-fire/rewind and seasonal/detail behavior. No supported removal or relocation was found. Preserve the earlier 807 placement corrections and five Water Tower entrance/post moves.

T-3895 already supplies 1871 city-lot crops, flowers and shrubs. Seasons, snow coloring and fire/reset exist there. The coverage dossier now acknowledges that newer route; planting must not be called absent merely because it uses a separate renderer.

## Next useful flora batch

1. **1871 garden wind.** `lots-1871.js` is still blob `62e91a5eb124223112f9606ae76b0f56411413a8`: its existing crop, flower and shrub cards have no wind hook. Add the shared rooted gust to those three meshes, keep soil/fences/props rigid, preserve placements, seasons and fire/reset, and keep Light on coarse motion. This is the clearest confirmed visible gap.
2. **Conditions and handovers.** Audit its 130/95/60 m reaches and 12 m redeal on a walking route before claiming popping. Check winter hedges, whose winter branch omits the char multiplier used by the other branch, in an actual burning winter view. Rain/wetness, drought and snow loading remain separate appearance gaps; fire itself is already implemented.
3. **Walking detail and character.** Broader species silhouettes, bark/trunk flare, finer twigs, ground contact and close leaves remain future work. The present batch fixes the supporting shrub framework; it does not establish photographic perfection across the city.

Keep each batch bounded, source-labelled and scalable. Do not invent period planting or raise graphics ceilings to hide an appearance problem.

## Resume and delivery runbook

Workspace: `/workspace/work/flora-shrubs`; app: `chicago/4d`; scratch: `/workspace/scratch/flora-shrubs-3930`. The original `/workspace/chicago` checkout remains preserved. Inspect current Git state before changing branches: this draft was written during a pending integration merge.

Runtime: prepend `/workspace/scratch/flora-venv/bin` to PATH. It supplies Node 22.23.5, the required Python readers and real GNU bc. Set `NODE_PATH=/opt/codex/cua_node/lib/node_modules`, `PW_EXECUTABLE=/usr/bin/chromium` and `C4D_GATE_REQUIRE_READERS=1`. No Blender is needed. Source, tickets and evidence pushes work; do not print credentials.

Current process: original full `tools/preflight.sh`, session `34097`, output `preflight-latest.log`; inner Native output `/tmp/preflight-check.log`. It tests the staged latest integration before commit. Check `TASK-HANDOFF.md` for live technical details; the final document will replace this running-process status with actual results.

After a real pass: verify source/index unchanged, commit and push the latest integration, then inspect final-head CI. Complete ticket writes, refresh the app ticket clone and publish the final head before browser checks. Keep source and publication fixed during smoke. The separate ticket clone is `/workspace/chicago-tickets`; `CHICAGO_TICKETS_DIR` selects it. Ticket commands also mirror `tickets.json`, so perform them before browser gates.

The existing `chicago-4d-smoke.yml` workflow accepts viewport/stage dispatch inputs and has no cancelling concurrency group. The canonical nightly ranges are `1-2`, `3-4`, `5`, `6-7`, `8`, `9-10`, `11-12`, `13`, `14`, `15` for mobile and desktop. Dispatch all twenty on the same final head, verify each run's head and actual stage/viewport, retain logs, and require complete coverage. Individual staged passes are not the whole gate. The connected GitHub tools lack dispatch, so use the authenticated `gh` CLI for that existing workflow. Local recommended stages for the model diff are 5, 10, 11 and 14 on both viewports; their results supplement the complete remote gate.

Only when required CI and the complete smoke are green: mark PR ready, merge to Dev with an expected-head guard, verify the deployed build/model, release the lap lock, confirm T-3930 settles done, and push final evidence plus this handoff. No production promotion.
