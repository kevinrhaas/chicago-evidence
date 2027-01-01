# Chicago 4D street motion

These are matched WebGL studies using the production modules at dev `51c15618628bf939bf5a39357e68d0ff32bc486d` and their revisions. Each pair has the same camera, inputs, model and light. The three clips magnify individual effects. They do not establish whole-scene performance or device acceptance.

## Wind on a 24-star flag · T-4887

[Watch the flag](flag.mp4). The 1835 pattern hangs from a study staff. The wind changes from 270° to 206° at 5 m/s. The first step at 30 frames per second falls from 64° to 8.18°. Cloth turns through the short arc and remembers its bearing in a calm or on a held redraw. Pressure still reaches the shader immediately. The bearing follows a reconstructed exponential response, about 95% in one wind transit along the fly, with rate capped at 8 per second. The existing wind interpretation in L390 applies. No historical timing is known.

The cloth option defaults to eligible non-touch Full visits. The 1933 fair's separate flags stay as they were. At the settings boundary, 360 held updates and 72 calm intervals kept the same bearing. A separate held-arrival test checks that changing either wind speed or bearing leaves the initial pose in place until motion resumes. The final replay matched all 180 original flag frames byte for byte. The study still uses four calls, 1,166 triangles and one map.

## Smoke near the distance limit · T-4888

[Watch the smoke](smoke.mp4). A 7.3° lens isolates one 1871 North Chicago Rolling Mill blast furnace on Light. Its original stack index, dimensions and puff seed are preserved. The reference furnace and graded sky give scale. The smoke clock stays frozen while the camera recedes from 456 to 532 m.

The plot measures peak puff opacity before blending. Across the 456–532 m sweep, the largest drop in one metre falls from 71.77 to 2.07 percentage points. Nearer views are identical. This changes distance fading only. On Light, space between individual puffs can still be seen. All three detail tiers passed comparisons with neighboring stacks, including 1,446 paired frames and 62,288 puff checks. The observed maxima were 64, 115 and 189 instances in one mesh, unchanged.

## Steering a brougham at rest · T-4889

[Watch the wheel](wheel.mp4). The shipped 1904 Prairie Avenue brougham turns its front axle from one 15° lock to the other. A fixed paving pattern gives a reference for the tyre. The graph measures absolute wheel rotation since the initial locked position. The spokes match when steering passes centre. At full reversal each hub has traced a 35.08 cm arc. The front wheels formerly rotated 0°. They now roll 38.07° in opposite directions, leaving less than 0.001 mm of calculated slip on this level test.

A separate probe compared 60,900 paired steps on 29 driven rows at 30, 60 and 120 Hz. These included 2,436 refusals and 26,796 steps in reverse. Peak discrepancy between hub travel along the rolling direction and tyre roll fell from 7.80 mm to 0.000602 mm per step. Vehicle poses, rear wheel angles and distance agreed throughout.

## Replay

Use fresh temporary copies of the baseline and PR's chicago/4d directories called `base` and `integrate` beside this file. With the PR copy as the working version, create directory links named `flagfix`, `smokefix` and `wheelfix` pointing to `integrate`. Copy the baseline modules into the temporary PR copy's renderers/web/js directory under the names `stack-smoke-1871.before.js` and `transport-loop-before.js`. The flag harness reads the old module straight from base.

Use Node 24, Playwright, Chromium with SwiftShader, and set PW_EXECUTABLE to Chromium's path. Run the commands from the directory holding this README.

```sh
node flagshot/render.mjs
node stackqa/render.mjs
node wheelshot/render.mjs
node wheelshot/verify.mjs
node windqa/probe.mjs
node flagturn/probe.mjs
node stackqa/probe.mjs
node axleqa/probe.mjs
node costtest/bench.mjs
python playbackqa/probe.py
mkdir -p proof
python compose.py
```

The comparison probe needs Python 3, Pillow and NumPy. The video compositor also needs FFmpeg, DM Sans and DM Mono. Adjust the font path to your installation. Of 258 paired frames, all 41 controls matched pixel for pixel and all 217 other pairs differed. The checks directory holds the local test logs. Full CI runs separately on GitHub.

The Node timing probe uses nine stacks near the mill and a separate artificial ten-stack load. The paired CPU differences are smaller than the batch variation. No GPU timing was taken.
