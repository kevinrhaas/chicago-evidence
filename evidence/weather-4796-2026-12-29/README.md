# Wind and wet streets

Matched Chromium WebGL studies using the production flag, elm, lamp, rain and Ultra code. Each pair uses the same camera, clock and geometry. Baseline source a3176fc37a955de8864d956f31f9ad723e5e74e1. These small test scenes isolate the changes. The shop front and walker are simplified stand-ins.

| Scene | Before | After |
|---|---|---|
| lull | ![lull before](lull-before.png) | ![lull after](lull-after.png) |
| gust | ![gust before](gust-before.png) | ![gust after](gust-after.png) |
| night | ![night before](night-before.png) | ![night after](night-after.png) |
| dusk | ![dusk before](dusk-before.png) | ![dusk after](dusk-after.png) |

The wind study held at six draws and 3,520 triangles. The puddles held at 95 draws at night and 97 in the rain. Six textures and 7,840,000 target bytes in both cases. Pixel work increases in puddles. These counts do not measure GPU time. See tools/test_shared_gusts.mjs and tools/test_wet_reflections.mjs in the T-4796 and T-4797 change for reproduction.
