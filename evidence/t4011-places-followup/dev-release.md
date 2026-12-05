# T-4011 adjustable Places Walk speed

[Application PR #2697](https://github.com/kevinrhaas/chicago/pull/2697) was squash-merged to dev at `2026-12-05T11:31:42Z`. The expected feature head was `3737ced042f8b4fa83419479c716d0f9012f8fbd` and the tested dev base was `18a00dd9826915a5d4ebb5e37fd5e934828b498a`. The [squash commit](https://github.com/kevinrhaas/chicago/commit/293d75d39a179e6d37fb837e0d2a5b0454be0072) has the tested combined tree `89abab31a283e098a3b5372aa5465aba3d6fcc85`.

The Move tab defaults to 1.2 m/s indoors. The range is 0.4–3.0 m/s and reset restores 1.2 m/s. The browser-local setting follows the visitor between Wine Store and Aon Lobby. Half-second measurements returned 0.600 m and 0.300 m at full and half input at the default, then 1.450 m and 0.725 m at 2.9 m/s. The release witnesses included keyboard, emulated touch and proportional gamepad input, preference persistence, both room doors, Escape and native desktop pointer recapture, direct furniture dragging and independent Blender export checks. The phone and controller checks used emulation.

All four precommit partitions, the final repository preflight, the published content build and nested dev preview, all eight exact-head PR gate jobs plus the aggregate, moving-frames, upload-release and report checks passed. The desktop renderer passed all 15 official stages (728 staged assertions) and the full 390 × 780 mobile renderer passed 748 assertions, with zero page errors.

On the earlier feature head, a historical clothing performance assertion failed once in full preflight before passing the unchanged harness. A short controller press and a tap to a stale coordinate during the touch panel animation also timed out in earlier rehearsal. The final test taps the visible control and observes the input before releasing the controller button. The product code is the same as in the original feature commit.

| Renderer | Assertions passed | Official run |
| --- | ---: | --- |
| mobile | 748 | [Run 47504963610](https://github.com/kevinrhaas/chicago/actions/runs/47504963610) |
| desktop1 | 96 | [Run 47504966746](https://github.com/kevinrhaas/chicago/actions/runs/47504966746) |
| desktop2 | 115 | [Run 47504971420](https://github.com/kevinrhaas/chicago/actions/runs/47504971420) |
| desktop3 | 107 | [Run 47504974919](https://github.com/kevinrhaas/chicago/actions/runs/47504974919) |
| desktop4 | 42 | [Run 47504978307](https://github.com/kevinrhaas/chicago/actions/runs/47504978307) |
| desktop5 | 30 | [Run 47504981694](https://github.com/kevinrhaas/chicago/actions/runs/47504981694) |
| desktop6 | 20 | [Run 47504984849](https://github.com/kevinrhaas/chicago/actions/runs/47504984849) |
| desktop7 | 39 | [Run 47504988524](https://github.com/kevinrhaas/chicago/actions/runs/47504988524) |
| desktop8 | 22 | [Run 47504999279](https://github.com/kevinrhaas/chicago/actions/runs/47504999279) |
| desktop9 | 27 | [Run 47505002742](https://github.com/kevinrhaas/chicago/actions/runs/47505002742) |
| desktop10 | 31 | [Run 47505006187](https://github.com/kevinrhaas/chicago/actions/runs/47505006187) |
| desktop11 | 21 | [Run 47505009357](https://github.com/kevinrhaas/chicago/actions/runs/47505009357) |
| desktop12 | 29 | [Run 47505012976](https://github.com/kevinrhaas/chicago/actions/runs/47505012976) |
| desktop13 | 159 | [Run 47505016803](https://github.com/kevinrhaas/chicago/actions/runs/47505016803) |
| desktop14 | 149 | [Run 47505020244](https://github.com/kevinrhaas/chicago/actions/runs/47505020244) |
| desktop15 | 36 | [Run 47505023597](https://github.com/kevinrhaas/chicago/actions/runs/47505023597) |
