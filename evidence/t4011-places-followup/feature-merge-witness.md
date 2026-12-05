# Published Places Walk speed on the combined source

Git combined feature head `c79d7185c527e4f53416a9f8896c22f4e3bb97b4` with dev `c9b1fa5abb80bfd42a0d6f47d368a74d68730730` into tree `ab4eed84d2b1ca100917947e703188a595fa5ca9` after the historical river update landed. Desktop ran in windowed Chromium under Xvfb, and mobile used Chromium's touch and viewport emulation. The launcher, room views, input, layout and independent Blender GLB checks passed for both the Wine Store and Aon Lobby. The measured half-second walk covered 0.600 m at 1.2 m/s and 1.450 m at 2.9 m/s. This receipt records a local rehearsal; the Actions renderer and preflight have separate results.

```
Default 0.5 s walk, full and half input: [ 0.6000000000000005, 0.2999999999999936 ]
Alternate 0.5 s walk, full and half input: [ 1.4500000000000002, 0.7249999999999934 ]
keyboard walked 0.870 m in 0.300 s at input 1.00
gamepad walked 0.349 m in 0.267 s at input 0.45
wine-store desktop Move setting, persistence and input exclusion passed
Wine Store room canvas recaptured pointer lock after Escape and sidebar use
Gallery geometry Wine Store {"x":10,"y":58,"width":700,"height":732} [ 'open', true, '1260px' ]
Placed chair received real pointer input in Wine Store
mouse chair dragged in Wine Store from -0.475,-0.875 to -0.55,-0.95
Blender round-trip passed with 146 meshes, 144 embedded textures and 2 verified placements.
desktop Wine Store four modes, reversible cleanup, library thumbnail and saved arrangement passed
aon-lobby desktop Move setting, persistence and input exclusion passed
Aon Lobby room canvas recaptured pointer lock after Escape and sidebar use
Gallery geometry Aon Lobby {"x":10,"y":58,"width":700,"height":732} [ 'open', true, '1260px' ]
Placed chair received real pointer input in Aon Lobby
mouse chair dragged in Aon Lobby from 1.7,-23.3 to 1.6,-23.4
Blender round-trip passed with 85 meshes, 84 embedded textures and 2 verified placements.
desktop Aon Lobby four modes, reversible cleanup, library thumbnail and saved arrangement passed
Default 0.5 s walk, full and half input: [ 0.6000000000000005, 0.2999999999999936 ]
Alternate 0.5 s walk, full and half input: [ 1.4500000000000002, 0.7249999999999934 ]
touch walked 0.403 m in 0.267 s at input 0.52
wine-store touch-emulated Move setting, persistence and input exclusion passed
Gallery geometry Wine Store {"x":8,"y":242.84375,"width":374,"height":529.15625} [ 'full', false, 'none' ]
Placed chair received real pointer input in Wine Store
touch-emulated chair dragged in Wine Store from -0.475,-0.875 to -0.45,-0.8
Blender round-trip passed with 146 meshes, 144 embedded textures and 2 verified placements.
phone Wine Store four modes, reversible cleanup, library thumbnail and saved arrangement passed
aon-lobby touch-emulated Move setting, persistence and input exclusion passed
Gallery geometry Aon Lobby {"x":8,"y":208.25,"width":374,"height":563.75} [ 'full', false, 'none' ]
Placed chair received real pointer input in Aon Lobby
touch-emulated chair dragged in Aon Lobby from 1.7,-23.3 to 1.8,-23.2
Blender round-trip passed with 85 meshes, 84 embedded textures and 2 verified placements.
phone Aon Lobby four modes, reversible cleanup, library thumbnail and saved arrangement passed
```
