# T-4006 current dev compatibility

The exact public PR head `0d5772e9320878c51eb8743e4754a068ebfd6338` merges cleanly with dev `e485fe165603d3c4d488151f541f0577075c65af`. The resulting local Git tree is `ec09fd70709c85eaa3686e20c40ad97410f173b8`. The combined viewer retained the exact published scan asset pins. Full headed Chromium on Xvfb passed the unmodified public Places suite for both rooms. Blender independently reopened the actual exports. Its Wine Store result contained 146 meshes and 144 embedded images. Aon Lobby contained 85 and 84. Each included both tested placements.

Two earlier runs on the combined tree exceeded the unchanged four-second open-canvas relock check. A diagnostic run then observed Chromium accepting the real native requests in both rooms, and an uninstrumented full rerun passed. A separate witness repeated Escape, opening the sidebar and clicking exposed canvas four times per room with Chromium's real pointer-lock API. Native lock arrived in all eight trials, 164–645 ms after the canvas click. The fixture exercised a normal headed Chromium window, browser mouse events, the actual viewer and the published models. The exact cause of the earlier timeouts was not established.

| Room | Trial | Click to native pointer lock |
| --- | ---: | ---: |
| Wine Store | 1 | 633 ms |
| Wine Store | 2 | 590 ms |
| Wine Store | 3 | 615 ms |
| Wine Store | 4 | 645 ms |
| Aon Lobby | 1 | 164 ms |
| Aon Lobby | 2 | 179 ms |
| Aon Lobby | 3 | 229 ms |
| Aon Lobby | 4 | 258 ms |

The [desktop](https://github.com/kevinrhaas/chicago/actions/runs/47450597367) and [mobile](https://github.com/kevinrhaas/chicago/actions/runs/47450601491) complete published renderer runs carry separate verdicts.
