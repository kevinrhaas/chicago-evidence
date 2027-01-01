# At the hotel table · Chicago, 1871

[PR #3543](https://github.com/kevinrhaas/chicago/pull/3543) · [Ticket T-4877](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4750-4999/T-4877-1871-interiors-let-the-linen-show-through-the-ho.md) · [Camera settings and frame counts](views.csv) · [Dev gate](https://github.com/kevinrhaas/chicago/actions/runs/53145150680)

![Palmer dining room with its gas lamps off, followed by details of Palmer and Sherman table settings by gaslight](comparison.jpg)

## What to look for

- **Palmer House.** Turn the dining lamps off at 17:30. The wood under the window, chair legs and parquet used to glow orange. The barber shop below is still lit in both versions. Compare [before](palmer/desktop/town/out-before.png) and [after](palmer/desktop/town/out-after.png).
- **Palmer and Sherman.** Look down into the glass next to the nearest plate. The bowl is lighter and closer to the colour of the tablecloth. Check [Sherman](sherman/mobile/setting-after.png) again [after a sidestep](sherman/mobile/step-after.png) for changes in the highlights.
- **Tremont.** Look at the dark bottles on the upper left shelf of the oyster saloon [before](tremont/mobile/setting-before.png) and [after](tremont/mobile/setting-after.png). This is the control for tinted glass.

## How the changes work

The Palmer dining floor is at 5.2 m, between two rows of lighting samples at 5.1 and 6.3 m. Lifting the sample by half a grid cell gave the lower row 42% of the weight on the parquet. A vertical wall at floor level gave about 92% of the weight to that row. The renderer now starts at the first row above the floor when even that half-cell offset would leave the sample in the storey below. At Palmer this applies to the dining and tea rooms. Furniture and reflections use the same lower bound. The change leaves light passing through real openings and the room switches intact.

The goblets use the existing seven lighting samples to estimate what a horizontal cloth beneath the glass would look like. The angle of view affects how much of that light reaches the eye and where reflections appear. The shader approximates the colour of the linen. It cannot resolve its weave or a utensil behind the glass. The [historical register](https://github.com/kevinrhaas/chicago/blob/41708b6f7976b8b98a887d52e9b9829a8c891b58/chicago/4d/docs/LIBERTIES.md) identifies these choices as reconstruction under `L-1871-hotel-crystal-4877`.

## Results in the room viewer

The [earlier review](https://github.com/kevinrhaas/chicago-evidence/tree/416ae4da4161046876b26723d049510f01bbeb42/evidence/1871-hotel-gaslight-2027-01-01) identified the same four glass samples. All six baseline close views at 17:30 match the earlier review’s final PNGs byte for byte. The centre of each sampled bowl moved closer to the adjacent linen, with some loss of contrast at the sides. These measurements describe the display image. They do not measure optical transmittance.

| Dining room | Profile | Bowl centre x,y | Bowl / linen before | After | Edge step before → after |
| --- | --- | --- | ---: | ---: | ---: |
| Palmer | Desktop | 701,475 | 64.4% | 86.3% | 98.8 → 70.3 |
| Palmer | Emulated phone | 256,457 | 69.4% | 89.2% | 67.4 → 33.0 |
| Sherman | Desktop | 701,490 | 56.9% | 79.5% | 83.3 → 64.8 |
| Sherman | Emulated phone | 256,472 | 61.8% | 82.4% | 80.4 → 62.7 |

Run `python3 measure.py` with NumPy and Pillow to verify the 72 room PNGs against [views.csv](views.csv) and reproduce the readings. Luma is 0.2126 R + 0.7152 G + 0.0722 B on the display scale of 0 to 255. In each `setting` frame take the median of each channel in a 7 × 5 patch centred as listed and a second patch 46 px to the right. Divide their luma values. To check whether an edge is still visible, take the largest absolute luma change between neighbouring pixels in each of five 37 px lines centred on the same bowl. Report the median of those five maxima.

All 3,685 pixels in the Tremont desktop bottle sample and all 3,445 pixels in the phone sample kept their original RGB values. The Palmer skirting with lamps out dropped from 168.5 to 117.4 on desktop and from 168.5 to 117.5 on the emulated phone.

At noon, the contrast in the sunlit parquet increased. In the desktop sample, the difference between the 95th and 5th luma percentiles went from 27.9 to 36.3. The share of pixels with at least one channel at 255 also increased from 11.20% to 12.90%. On the emulated phone the spread rose from 28.0 to 35.8 and the clipped share rose from 10.96% to 12.73%. No pixel in either sample reached white on all three channels. The rectangles, with the right and bottom edges excluded, are in [measure.py](measure.py).

## Reproduce a view

Use [the base](https://github.com/kevinrhaas/chicago/tree/51c15618628bf939bf5a39357e68d0ff32bc486d/chicago/4d) and [the PR revision](https://github.com/kevinrhaas/chicago/tree/41708b6f7976b8b98a887d52e9b9829a8c891b58/chicago/4d). The local landmark viewer kept the models, textures and scene fixed. The only two runtime files changed were `interiors/lib/light.mjs` and `interiors/lib/lit.mjs`. Use [views.csv](views.csv) for the poses in local metres. Aim from the listed x,z at the target x,z, standing 1.66 m above the floor. Set pitch as recorded and the vertical field of view to 70°. The room viewer omits the exterior.

| Scene | Hour | View |
| --- | --- | --- |
| dusk | 17:30 | Automatic gaslight |
| setting | 17:30 | Close view of the table or bar |
| step | 17:30 | Same target after moving 22 cm sideways at the tables or 26 cm diagonally at the bar |
| off | 17:30 | Return to the first view and use the visitor control to put out the room lamps |
| noon | 12:00 | Clear the override and let the building control the lamps |
| midday | 12:00 | Close view at noon |

Chromium 154.0.8037.57 used SwiftShader and a device pixel ratio of one. Desktop Full used generated furniture at 1280 × 800. Emulated phone Light used procedural furniture at 390 × 780. All 36 pairs have the same camera, renderer exposure, lamp state, draw counts and triangle counts. The surface texture array stayed at 16,777,856 bytes. The first run at Sherman on the emulated phone caught the exposure meter settling after switching to noon. Those two noon pairs use 300 viewer updates per shot instead of 90 in both versions. The capture set measures appearance and geometry. It does not measure frame rate or total memory use on a physical phone.

## Palmer from the street

The [local desktop walkthrough](palmer/desktop/town/) entered from the street and used the same December 16 town snapshot (`02a63cbcaa`) and surrounding renderer (`1452b77cc3`) for both versions. This is an older street scene. [The comparison record](palmer/desktop/town/comparison.json) lists both module digests, the same five missing optional resources, the sampled rectangles and any differences in the controls. The capture reported no page errors. The current lamps-out record counted a street view in all 306 interior frames.

| Scene | Exposure before → after | Interior draws | Interpretation |
| --- | ---: | ---: | --- |
| [Lamps out](palmer/desktop/town/out-after.png) | 0.413167 → 0.413167 | 64 → 64 | Same pose, lighting inputs, meter, balance and exposure. This is the control for the floor fix. |
| [Gaslight](palmer/desktop/town/dusk-after.png) | 0.148116 → 0.153339 | 64 → 65 | During the change to dusk the exposure differed by 0.05 stop and the second version recorded one more draw. |
| [Noon](palmer/desktop/town/floor-after.png) | 24.69 → 22.25 | 65 → 65 | Different meter readings and white balance. Use the room viewer for the controlled noon result. |
| [Noon sidestep](palmer/desktop/town/step-after.png) | 26.65 → 26.28 | 65 → 65 | After moving 45 cm, the window sample stayed close at 183.34 → 182.88 luma, with no clipped pixels. |

With the lamps out, mean luma on the skirting went from 142.11 to 96.34, on the chair leg from 114.14 to 38.10 and on the middle parquet from 101.23 to 77.15. The upper wallpaper sample stayed at RGB 126.3, 97.4, 69.3. The changes below the table were visible without altering the camera exposure.

## Regression checks

All 14 [landmark plans](tests/build.log) matched their generated files. Local suites passed [28 lighting](tests/light.log), [9 surface](tests/surfaces.log), [28 model](tests/models.log) and [25 landmark](tests/landmark.log) tests. Regenerating the historical register and source index confirmed 1,997 entries and 1,360 sources.

The Light walkthroughs covered all 112 planned rooms in the three hotels. Peak counts across each walk can exceed the counts in the six sampled views.

| Hotel | Rooms | Draws | Triangles |
| --- | ---: | ---: | ---: |
| Palmer | 24 | 60 | 113,763 |
| Sherman | 46 | 60 | 149,692 |
| Tremont | 42 | 60 | 140,784 |

## Next inspection

1. The nearest goblet is still angular and its rim can disappear against pale linen. At Sherman, compare the foot and lip in the two close views under gaslight. Improve the edge and the sense of contact with the cloth within the present budget. Sherman has 308 triangles to spare on Light.
2. Inspect the brightest patch of parquet as the sun crosses the Palmer windows. Preserve the recovered contrast and reduce channel clipping. Repeat the lamps-out test with the shop lit.
3. Compare both scenes in the published town and on a physical phone before using the results to judge motion or device performance.
