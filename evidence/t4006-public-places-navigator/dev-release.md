# T-4006 merged to dev

[PR #2687](https://github.com/kevinrhaas/chicago/pull/2687) squash-merged at `2026-12-05T03:38:29Z` with the expected head `0d5772e9320878c51eb8743e4754a068ebfd6338`. The resulting [dev commit](https://github.com/kevinrhaas/chicago/commit/5dfbebe2af684d6a2b5b4de756c6691dc6a064c1) has tree `f1245b03f57ac2fa42ba2cd76653ac2f22109b0a`, exactly the release rehearsal with its parent `07fa4d346cd90230e37efb5058f9056d6795d22f`. This merge contains the public Navigator, gallery, direct editing and GLB export. Walk speed, the private importer, Visitors and private separation have distinct tickets.

All eight exact-head standard partitions, the gate aggregate and companion PR workflows passed. The full local preflight passed 1,538 checks. The published content and nested preview checks passed. The [unfiltered mobile renderer](https://github.com/kevinrhaas/chicago/actions/runs/47450601491) passed 748 checks with zero page errors. The monolithic desktop runner hit its 150-minute limit. All [15 official desktop stages](desktop-stages.md) then passed on the same application head. Their 728 stage-specific assertions and 13 always-on checks per invocation included zero page errors in each run. No reviews were requested or outstanding.

Windowed Chromium ran on Xvfb. Each room returned to native pointer lock after Escape and exposed-canvas click. Selection and direct drag stayed free of lock, with transforms/omissions and embedded images independently reopened in Blender. The compact/wide desktop and emulated phone views were captured. Physical phone, headset and gamepad testing remains outside this receipt.

```
Wine Store room canvas recaptured pointer lock after Escape and sidebar use
Gallery geometry Wine Store {"x":10,"y":58,"width":700,"height":732} [ 'open', true, '1260px' ]
Placed chair received real pointer input in Wine Store
mouse chair dragged in Wine Store from -0.475,-0.875 to -0.55,-0.95
Blender round-trip passed with 146 meshes, 144 embedded textures and 2 verified placements.
desktop Wine Store four modes, reversible cleanup, library thumbnail and saved arrangement passed
Aon Lobby room canvas recaptured pointer lock after Escape and sidebar use
Gallery geometry Aon Lobby {"x":10,"y":58,"width":700,"height":732} [ 'open', true, '1260px' ]
Placed chair received real pointer input in Aon Lobby
mouse chair dragged in Aon Lobby from 1.7,-23.3 to 1.6,-23.4
Blender round-trip passed with 85 meshes, 84 embedded textures and 2 verified placements.
desktop Aon Lobby four modes, reversible cleanup, library thumbnail and saved arrangement passed
Gallery geometry Wine Store {"x":8,"y":202.609375,"width":374,"height":569.390625} [ 'full', false, 'none' ]
Placed chair received real pointer input in Wine Store
touch-emulated chair dragged in Wine Store from -0.475,-0.875 to -0.45,-0.8
Blender round-trip passed with 146 meshes, 144 embedded textures and 2 verified placements.
phone Wine Store four modes, reversible cleanup, library thumbnail and saved arrangement passed
Gallery geometry Aon Lobby {"x":8,"y":222.015625,"width":374,"height":549.984375} [ 'full', false, 'none' ]
Placed chair received real pointer input in Aon Lobby
touch-emulated chair dragged in Aon Lobby from 1.7,-23.3 to 1.8,-23.2
Blender round-trip passed with 85 meshes, 84 embedded textures and 2 verified placements.
phone Aon Lobby four modes, reversible cleanup, library thumbnail and saved arrangement passed
```
