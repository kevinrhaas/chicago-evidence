# Private draft renderer verification

The [draft Places importer and Visitors PR](https://github.com/kevinrhaas/chicago/pull/2691) ran the full repository renderer on head `46a71cc9345d46dde665cf037048b5a9f7947660`. The [unfiltered desktop attempt](https://github.com/kevinrhaas/chicago/actions/runs/47450605095) hit its 150-minute timeout. All 15 official desktop stages on the same SHA passed, totaling 728 stage-specific checks with zero page errors in each stage. The [unfiltered mobile viewport](https://github.com/kevinrhaas/chicago/actions/runs/47450608432) passed 748 checks with zero page errors. These runs check the renderer and do not establish hosted private import readiness.

| Desktop stage | Stage checks | Always-on checks | Exact-head log |
|---|---:|---:|---|
| 1 | 83 | 13 | [Run 47470803101](https://github.com/kevinrhaas/chicago/actions/runs/47470803101) |
| 2 | 102 | 13 | [Run 47470808456](https://github.com/kevinrhaas/chicago/actions/runs/47470808456) |
| 3 | 94 | 13 | [Run 47470813418](https://github.com/kevinrhaas/chicago/actions/runs/47470813418) |
| 4 | 29 | 13 | [Run 47470817750](https://github.com/kevinrhaas/chicago/actions/runs/47470817750) |
| 5 | 17 | 13 | [Run 47470822248](https://github.com/kevinrhaas/chicago/actions/runs/47470822248) |
| 6 | 7 | 13 | [Run 47470826819](https://github.com/kevinrhaas/chicago/actions/runs/47470826819) |
| 7 | 26 | 13 | [Run 47470831551](https://github.com/kevinrhaas/chicago/actions/runs/47470831551) |
| 8 | 9 | 13 | [Run 47470836265](https://github.com/kevinrhaas/chicago/actions/runs/47470836265) |
| 9 | 14 | 13 | [Run 47470841714](https://github.com/kevinrhaas/chicago/actions/runs/47470841714) |
| 10 | 18 | 13 | [Run 47470846861](https://github.com/kevinrhaas/chicago/actions/runs/47470846861) |
| 11 | 8 | 13 | [Run 47470851747](https://github.com/kevinrhaas/chicago/actions/runs/47470851747) |
| 12 | 16 | 13 | [Run 47470856518](https://github.com/kevinrhaas/chicago/actions/runs/47470856518) |
| 13 | 146 | 13 | [Run 47470861813](https://github.com/kevinrhaas/chicago/actions/runs/47470861813) |
| 14 | 136 | 13 | [Run 47470931462](https://github.com/kevinrhaas/chicago/actions/runs/47470931462) |
| 15 | 23 | 13 | [Run 47470935766](https://github.com/kevinrhaas/chicago/actions/runs/47470935766) |
