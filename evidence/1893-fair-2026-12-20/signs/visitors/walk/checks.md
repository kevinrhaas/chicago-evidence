# Visitor services test results

[PR #3160](https://github.com/kevinrhaas/chicago/pull/3160) · [Illustrated walk](README.md) · [Sign locations](directions.csv)

## Published browser build

The [feature build](https://github.com/kevinrhaas/chicago/commit/8d4a1448c9936bbf12262319b44689c316ad4729) passed all 15 stages on both viewports. The runs use published derivatives. The counts include setup checks repeated for each group.

| Stages | Desktop 1280 × 800 | Touch 390 × 780 |
|---|---|---|
| 1–4 | 324 passed locally | [325 passed](https://github.com/kevinrhaas/chicago/actions/runs/50818934601) |
| 5–8 | [72 passed](https://github.com/kevinrhaas/chicago/actions/runs/50818899087) | [76 passed](https://github.com/kevinrhaas/chicago/actions/runs/50818953718) |
| 9–12 | [72 passed](https://github.com/kevinrhaas/chicago/actions/runs/50818918166) | [72 passed](https://github.com/kevinrhaas/chicago/actions/runs/50818973308) |
| 13 | [159 passed](https://github.com/kevinrhaas/chicago/actions/runs/50818878764) | [160 passed](https://github.com/kevinrhaas/chicago/actions/runs/50818987858) |
| 14–15 | 173 passed locally | [172 passed](https://github.com/kevinrhaas/chicago/actions/runs/50819007982) |

The two local desktop groups first timed out while other checks were using the same four cores. The 1835 capture did not settle within 60 seconds and the 1904 scene missed its startup deadline. Both passed on retry with the same limits. Both used the [test-only runner from PR #3133](https://github.com/kevinrhaas/chicago/blob/a873879cdd34e4fd7fd019da0e219e5ea2072141/chicago/4d/tools/smoke_renderer.mjs). It samples fence visibility within one browser turn and serves the repository’s 1904 furniture files through the existing fixture. These runs do not verify live media host permissions. The runner was separate from the application and is not part of this PR.

## Walking and rendering

On both the feature revision and the [integration revision](https://github.com/kevinrhaas/chicago/commit/c8a976c5aa6d68f881313f4d03bcd1eeae0a59f4), each detail setting passed 483 paths in both directions, 62 wall and landing checks, and 32,797 samples across 277 visitors and staff. The route run includes both sides of the new boards and counter checks. [The illustrated walk](README.md) records what was visible after loading on each viewport. The older district test has a separate failure at line 59 on unchanged d0549fddf5 and on the feature revision.

## Repository checks

All four local parts passed on the feature revision. Integrating current dev required rederiving the source coverage and liberties ledger. The application, test and source edits were compared against the original patch and were identical.

All four parts passed again on the integration revision, with 468, 468, 469 and 467 steps. Its published mirror also passed all 35 geometry release checks locally using Playwright 1.56.1 and the Chromium build used by CI. The first GitHub upload-release attempt exceeded the 25-minute job limit. The [moving frames and release workflow](https://github.com/kevinrhaas/chicago/actions/runs/50836531252) shows the retry. All eight [GitHub repository partitions](https://github.com/kevinrhaas/chicago/actions/runs/50836531265) passed.
