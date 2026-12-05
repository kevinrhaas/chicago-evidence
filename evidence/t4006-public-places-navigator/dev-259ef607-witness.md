# Both public rooms on the latest dev combination

The public Navigator application head `0d5772e9320878c51eb8743e4754a068ebfd6338` combines with dev `259ef607c4afcc8fae3cf9fb4a5973d5a42c18b3` to produce tree `98d4db736d47dbed04f8f7377b8523640311e115`. The local rehearsal extracted the Places packages, renderer and test tools from that exact tree. The real launcher pages loaded both published rooms. The desktop used windowed Chromium on Xvfb with native pointer lock. The phone-sized Chromium session used touch emulation. Blender separately reopened each edited GLB.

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
Gallery geometry Wine Store {"x":8,"y":242.84375,"width":374,"height":529.15625} [ 'full', false, 'none' ]
Placed chair received real pointer input in Wine Store
touch-emulated chair dragged in Wine Store from -0.475,-0.875 to -0.45,-0.8
Blender round-trip passed with 146 meshes, 144 embedded textures and 2 verified placements.
phone Wine Store four modes, reversible cleanup, library thumbnail and saved arrangement passed
Gallery geometry Aon Lobby {"x":8,"y":273.75,"width":374,"height":498.25} [ 'full', false, 'none' ]
Placed chair received real pointer input in Aon Lobby
touch-emulated chair dragged in Aon Lobby from 1.7,-23.3 to 1.8,-23.2
Blender round-trip passed with 85 meshes, 84 embedded textures and 2 verified placements.
phone Aon Lobby four modes, reversible cleanup, library thumbnail and saved arrangement passed
```

The unfiltered [hosted mobile renderer](https://github.com/kevinrhaas/chicago/actions/runs/47450601491) separately reported 748 passed, zero failed and zero page errors on the exact application head. The [hosted desktop renderer](https://github.com/kevinrhaas/chicago/actions/runs/47450597367) records its own result.
