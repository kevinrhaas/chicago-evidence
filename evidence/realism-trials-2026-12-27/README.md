# Chicago 4D · 12 controlled trials, 27 December 2026

Development baseline [3b6be20](https://github.com/kevinrhaas/chicago/tree/3b6be2076e463c432398704c3d1218af0d308628/chicago/4d). All switches default off. These are isolated Chromium SwiftShader experiments. They do not establish full-town performance, real hardware behavior or historical appearance.

| Study | Original | Trial |
| --- | --- | --- |
| T-4687 · board tops | ![Before](base.png) | ![After](wear.png) |
| T-4688 · display color | ![Before](base.png) | ![After](neutral.png) |
| T-4690 · road surface | ![Before](base.png) | ![After](grit.png) |
| T-4690 · repeated grain at 1.6 m | ![Before](road-original.png) | ![After](road-hex.png) |
| T-4692 · pane projection | ![Before](glass-before.png) | ![After](glass-after.png) |
| T-4693 · local current | ![Before](river-before.png) | ![After](river-after.png) |
| T-4694 · planted elm | ![Before](elm-before.png) | ![After](elm-after.png) |
| T-4695 · smoke against a roof | ![Before](smoke-before.png) | ![After](smoke-after.png) |
| T-4695 · 4× MSAA | ![Before](smoke-msaa-before.png) | ![After](smoke-msaa-after.png) |
| T-4696 · reflected light | ![Before](brick-before.png) | ![After](brick-after.png) |
| T-4697 · distant buildings | ![Before](haze-before.png) | ![After](haze-after.png) |
| Rain with surface trials | ![Before](wet.png) | ![After](wetBoth.png) |
| Confidence control | ![Before](confidence.png) | ![After](confAll.png) |

### What was tested

- **T-4687–4690.** Sample geometry with the project's wood maps and road shader. 48 draws, 566 triangles and five textures in each paired view. The overhead 6.4 by 4 m patch shows less repetition and lower contrast. At 240 pixels the horizontal correlation fell from 0.845 to −0.018, vertical from 0.984 to 0.203. See [grit measurements](correlation.txt). The confidence controls match exactly.
- **T-4689.** The [isolated audio impulse test](audio.txt) for passing teams gives a return lasting to 157 ms after onset for the building and 387 ms for the tunnel at 48 kHz. No speaker or listening test.
- **T-4691.** On a test rig the largest single frame chest turn during stopping fell from 0.895° to 0.225° at 30 Hz, 0.899° to 0.116° at 60 Hz and 0.900° to 0.092° at 120 Hz. Feet matched.
- **T-4692–4693.** Programmatic geometry using the glass and water shader changes. 800 × 450, matched resets, seven and two scene draws respectively. No claim of a historical view or direction of flow.
- **T-4694–4695.** Elm generator seed 22 with bark maps. 29,818 to 29,968 wood triangles. Fire uses five near smoke cards against a test wedge. Same three draws plus a depth blit with the trial. 720 × 480, also tested after resize.
- **T-4696–4697.** An off-camera brick wall for bounce on Booksellers’ Row, repeated buildings for distance haze. Both reset to their original PNG. Each captured at 960 × 600. The separate 1871 plan check found 297 tinted samples of 1024 with 73 nearby buildings.
- **T-4698.** In [eight synthetic crossings](reciprocal.txt), steering reversals fell from 65 to 55. Clearance improved six times, tied once, and fell from 0.709 to 0.673 metres once.

From chicago/4d serve the directory locally. See tools/street_surface_study.html, tools/street_realism_study.html, tools/elm_smoke_study.html and tools/street_optics_study.html on their respective branches. The dev preview is unchanged until merge.
