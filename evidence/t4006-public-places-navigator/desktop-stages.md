# Full desktop renderer coverage for T-4006

All 15 runs use the official Chicago 4D smoke workflow and application head `0d5772e9320878c51eb8743e4754a068ebfd6338`. Each rebuilds the published mirror and runs the desktop renderer, including page errors and vendor checks. The project's [renderer gate definition](https://github.com/kevinrhaas/chicago/blob/0d5772e9320878c51eb8743e4754a068ebfd6338/chicago/4d/tools/smoke_renderer.mjs#L46-L50) accepts both viewports and every stage. The [unfiltered desktop attempt](https://github.com/kevinrhaas/chicago/actions/runs/47450597367) reached the 150-minute job limit after part 4 and did not finish its assertions. The [unfiltered mobile run](https://github.com/kevinrhaas/chicago/actions/runs/47450601491) passed 748 checks with zero page errors.

| Desktop stage | Exact-head result |
| --- | --- |
| 1 | [GitHub run 47467604769](https://github.com/kevinrhaas/chicago/actions/runs/47467604769) |
| 2 | [GitHub run 47467628185](https://github.com/kevinrhaas/chicago/actions/runs/47467628185) |
| 3 | [GitHub run 47467631679](https://github.com/kevinrhaas/chicago/actions/runs/47467631679) |
| 4 | [GitHub run 47467635441](https://github.com/kevinrhaas/chicago/actions/runs/47467635441) |
| 5 | [GitHub run 47467639207](https://github.com/kevinrhaas/chicago/actions/runs/47467639207) |
| 6 | [GitHub run 47467643217](https://github.com/kevinrhaas/chicago/actions/runs/47467643217) |
| 7 | [GitHub run 47467647062](https://github.com/kevinrhaas/chicago/actions/runs/47467647062) |
| 8 | [GitHub run 47467650364](https://github.com/kevinrhaas/chicago/actions/runs/47467650364) |
| 9 | [GitHub run 47467654481](https://github.com/kevinrhaas/chicago/actions/runs/47467654481) |
| 10 | [GitHub run 47467658454](https://github.com/kevinrhaas/chicago/actions/runs/47467658454) |
| 11 | [GitHub run 47467662858](https://github.com/kevinrhaas/chicago/actions/runs/47467662858) |
| 12 | [GitHub run 47467667680](https://github.com/kevinrhaas/chicago/actions/runs/47467667680) |
| 13 | [GitHub run 47467671296](https://github.com/kevinrhaas/chicago/actions/runs/47467671296) |
| 14 | [GitHub run 47467675164](https://github.com/kevinrhaas/chicago/actions/runs/47467675164) |
| 15 | [GitHub run 47467678761](https://github.com/kevinrhaas/chicago/actions/runs/47467678761) |
