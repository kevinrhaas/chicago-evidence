# Walk speed on dev after the Navigator changelog fold

The [speed candidate](merged-dev-speed.md) was combined with dev `249f9a70e17c12344099923a53eb36daa903b49e`. Tree `52e932f6a818dbca3216049f6c3ca1084d8de29a` passed the actual launcher and room flows in both viewports. Upstream dev advanced again during this run. Release verification will compare the actual merge tree.

Windowed Chromium on Xvfb entered Wine Store and Aon Lobby, adjusted and reset the Move slider, restored pointer lock on an exposed-room click, dragged furniture, preserved the saved arrangement and exported both edited GLBs. Blender independently reopened each result. Emulated touch exercised the same rooms and the joystick. This was local browser verification. A physical phone, controller and headset were unavailable.

```
Default 0.5 s walk, full and half input: [ 0.6000000000000005, 0.2999999999999936 ]
Alternate 0.5 s walk, full and half input: [ 1.4500000000000002, 0.7249999999999934 ]
keyboard walked 0.870 m in 0.300 s at input 1.00
gamepad walked 0.371 m in 0.283 s at input 0.45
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
Gallery geometry Wine Store {"x":8,"y":273.75,"width":374,"height":498.25} [ 'full', false, 'none' ]
Placed chair received real pointer input in Wine Store
touch-emulated chair dragged in Wine Store from -0.475,-0.875 to -0.45,-0.8
Blender round-trip passed with 146 meshes, 144 embedded textures and 2 verified placements.
phone Wine Store four modes, reversible cleanup, library thumbnail and saved arrangement passed
aon-lobby touch-emulated Move setting, persistence and input exclusion passed
Gallery geometry Aon Lobby {"x":8,"y":202.609375,"width":374,"height":569.390625} [ 'full', false, 'none' ]
Placed chair received real pointer input in Aon Lobby
touch-emulated chair dragged in Aon Lobby from 1.7,-23.3 to 1.8,-23.2
Blender round-trip passed with 85 meshes, 84 embedded textures and 2 verified placements.
phone Aon Lobby four modes, reversible cleanup, library thumbnail and saved arrangement passed
```
