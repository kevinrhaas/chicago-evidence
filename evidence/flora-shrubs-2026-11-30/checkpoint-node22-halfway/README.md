# T-3930: intermediate validation checkpoint

Saved during the active owner-authorized session, 30 November 2026 in Chicago.

The first eight of sixteen original Native partitions passed under Node 22.23.5, with CHECK_JOBS=4 and required raster readers enabled. Parts 9–16 are still running/pending at this checkpoint. This is not a complete Native pass, release qualification, or a merged feature. No source code commit or PR has been created yet. The nine-file candidate remains staged on steward/t3930-natural-shrubs at base 4094bddcbbdfcf9aefc481c07996eca4e1253a46.

The model SHA256 is 616b555cc3e5aae40595ba13e9b7d87735641dac06b217ed79ea11ef673422a8. The candidate patch and tree anchors are included. The running command is unchanged tools/check.sh --part k/16 for every k from 1 through 16; each transcript must end in its own CHECK PASS. The timings file is a partial snapshot, not a count of unique checks. Runtime PATH uses /workspace/scratch/flora-venv/bin/node (official Node 22.23.5), NODE_PATH=/opt/codex/cua_node/lib/node_modules, PW_EXECUTABLE=/usr/bin/chromium, and C4D_GATE_REQUIRE_READERS=1.

The earlier default-Node-24 attempt is retained separately in setup-history-node24-incomplete. It stopped at partition 4 after exposing the project’s Node 22 requirement for canonical human derivatives and an incorrectly tracked tickets clone. The proper runtime and ticket tracking were corrected; no project assertion was relaxed. These old transcripts do not qualify the current runtime. The exact original failed derivative check and final shrub regression now pass under Node 22, with logs included.

The completed 48-frame desktop/phone review is in ../review-complete at evidence commit 98031bbd4dea4d9aa795c0d524b32da4e65cb881. The earlier code and image recovery checkpoint is ../checkpoint-candidate at 7a0d7c99014639183ef50cf079dd49c95626cf78. Full Native, original preflight, published smoke, configured CI and Dev integration remain required.

The same worker renewed its own live T-3930 claim through the separate /workspace/chicago-tickets clone, using the documented CHICAGO_TICKETS_DIR override. Canonical ticket commit 7a65a26a records the explicit self-renewal reason; no work was transferred from another agent. Current claim began 2026-12-01T01:22Z, about 7:22 PM Chicago.
