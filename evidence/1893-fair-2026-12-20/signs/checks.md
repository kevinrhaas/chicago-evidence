# Verification of the 1893 visitor fixtures

[App PR 3120](https://github.com/kevinrhaas/chicago/pull/3120) · [Repository checks](https://github.com/kevinrhaas/chicago/pull/3120/checks) · [Locations](locations.csv) · [Restrooms and meals](visitors)

All 13 checks on PR 3120 passed. The [merge commit](https://github.com/kevinrhaas/chicago/commit/7320acddd87d088c31983e22da59d176d295c903) was verified on dev and [T-4498](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4250-4499/T-4498-1893-fair-direction-boards-and-waste-receptacles.md) is done.

The app changes are in 79776ba2. All four local repository partitions passed before the commit. The branch then integrated dev at 7b52e27e, including the separate 1933 furnishings. Two aggregate counts required regeneration. The updated PR revision is 29ce4faf. The walking checks were repeated on that combined tree.

- Both Full and Light completed 483 registered lines in both directions, plus 62 checks of walls and landings. These tests cover the registered walks, including the fixture placements along them. They do not certify access to interiors.
- The Marine Café and Polish Café passes cover the bridge, the rise from 1.72 m to 2.20 m in three steps, the terrace, the south entrance and the Polish arcade in both detail settings.
- Lighting checks cover 503 regular walk lamps in three batches and 20 supply poles. Night illumination, the overhead spans and the Midway and foreign fronts also passed the focused checks.
- The separate release test passed all 35 checks locally and passed on GitHub. The two HTML guides were exercised in Chromium at desktop and phone sizes.

## Published browser tests

Each cell gives the number of checks in that particular run. Repeated setup checks are included. The browser tests use the feature build, while the PR checks use the integrated revision.

| Stages | Desktop 1280 × 800 | Phone 390 × 780 |
|---|---|---|
| 1–4 | 324 passed locally¹ | [325 passed](https://github.com/kevinrhaas/chicago/actions/runs/50721459211) |
| 5–8 | [72 passed](https://github.com/kevinrhaas/chicago/actions/runs/50721436595) | [76 passed](https://github.com/kevinrhaas/chicago/actions/runs/50721469658) |
| 9–12 | [72 passed on retry](https://github.com/kevinrhaas/chicago/actions/runs/50721447610) | [72 passed](https://github.com/kevinrhaas/chicago/actions/runs/50721480076) |
| 13 | [160 passed](https://github.com/kevinrhaas/chicago/actions/runs/50721406377) | [160 passed](https://github.com/kevinrhaas/chicago/actions/runs/50721490198) |
| 14–15 | 173 passed locally² | [172 passed](https://github.com/kevinrhaas/chicago/actions/runs/50721500689) |

¹ [Separate desktop dispatch](https://github.com/kevinrhaas/chicago/actions/runs/50721426256) reported 322 passes and two failures in 1835. The yard and alley fences were visible, but the image after restoring them differed by more than the permitted amount. The local retest used the same contrast and restoration limits and captured the visible, hidden and restored frames within one browser turn.

² [Separate desktop dispatch](https://github.com/kevinrhaas/chicago/actions/runs/50721415955) reported 170 passes and two failures because the public host would not authorize cross-origin 1904 furniture reads from localhost. The local runner served the repository’s matching furniture files with the existing test fixture and added a welcome screen assertion. The same phone retest passed 173 checks locally. It does not test hosted media permissions.

Both local desktop retests used the published feature build with the test runner from [the test-only revision of PR 3133](https://github.com/kevinrhaas/chicago/blob/a873879cdd34e4fd7fd019da0e219e5ea2072141/chicago/4d/tools/smoke_renderer.mjs). No application code, shaders, browser security settings or thresholds changed for those retests. Both original dispatch failures remain visible on GitHub. These dispatches are independent of the PR checks.

Desktop stage 12 also timed out locally while opening the Navigator on the slow software renderer. After matching the GitHub job’s Playwright 1.56.1 and bundled Chromium headless shell, the unchanged stage passed all 29 checks locally. The full 9–12 group passed on GitHub.
