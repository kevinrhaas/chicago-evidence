# Dinner by gaslight · Chicago, 1871

[PR #3539](https://github.com/kevinrhaas/chicago/pull/3539) · [Ticket T-4866](https://github.com/kevinrhaas/chicago-tickets/blob/main/T-4750-4999/T-4866-1871-interiors-balance-hotel-dining-rooms-at-dus.md) · [Camera and lighting records](views.csv)

![The Palmer dining room at dusk above phone views of all three hotels, paired before and after](comparison.jpg)

## What changed

The 1871 hotel dining rooms use open gas flames. In the old rendering, the orange light left almost no blue in the floorboards. A little more blue makes it easier to distinguish the printed china, ivory tablecloth and wood while keeping the warm cast of the lamps.

The renderer brings the colour of the gaslight on surfaces 48% closer to neutral at the same luminance. This models partial adaptation of the eye. The fraction is a visual estimate. It applies to direct and bounced lamplight in all-gas dining rooms only. The light output, flame colour, daylight, light exchanged through doorways and switch rules stay the same. See [the historical register](https://github.com/kevinrhaas/chicago/blob/864df0a293b9806111c7043f06323422ef2d1ee2/chicago/4d/docs/LIBERTIES.md) under `L-1871-hotel-gaslight-4866`. These captures use the project's own models and textures.

## Reproduce the comparison

Use [the previous code](https://github.com/kevinrhaas/chicago/tree/3a7ef48578fb8a73d86f8281584cfdfbaa66c867/chicago/4d) and [the revised code](https://github.com/kevinrhaas/chicago/tree/864df0a293b9806111c7043f06323422ef2d1ee2/chicago/4d). The only runtime file that changed was `interiors/lib/light.mjs`. The local landmark viewer used the same scene, renderer and furniture files, selecting that module from each revision. The [final PR revision](https://github.com/kevinrhaas/chicago/commit/cc6c59d3d06b5133c0594bd7406b9c0fd4ebe6a2) also refreshes one line in the generated source coverage report. The room viewer omits the exterior street. Use the separate Palmer street frames below to judge the windows.

Each row in [views.csv](views.csv) gives the paths to two original PNGs, their SHA-256 digests and the exact pose. Coordinates and floor heights are local metres. Look from the eye 1.66 m above the floor toward the specified x,z and set the listed pitch. The vertical field of view is 70°. Switch the visitor's lamp control off and on at the same viewing position. Clear overrides before changing the hour.

| Scene | Time | Lighting control |
| --- | --- | --- |
| dusk | 17:30 | Automatic |
| setting | 17:30 | Automatic, close to the table or oyster counter |
| off | 17:30 | Visitor extinguishes only the current room |
| lit | 17:30 | Visitor relights the room |
| night | 20:00 | Automatic |
| noon | 12:00 | Automatic |

Local Chromium 154.0.8037.57 and SwiftShader rendered the pairs at a device pixel ratio of 1. Desktop Full used 1280 × 800 and generated furniture. The emulated phone used the Light profile at 390 × 780 with procedural furniture. Each pair had the same camera, time, renderer exposure, active room lamp state, draws and triangle counts. The surface texture array used 16,777,856 bytes in both versions. The log distinguishes draw calls in a frame from the peak interior draw count during the capture. These comparisons measure appearance and geometry. They do not establish hardware frame rates or total memory use.

## Switch checks

Palmer's noon and visitor-extinguished views match byte for byte on both profiles. At Sherman the lights in the ladies' ordinary and the breakfast room stay on when the visitor extinguishes the main dining room. At Tremont, gaslight continues in the hall, ordinary and private dining room when the oyster saloon goes dark. At noon Sherman and Tremont still use lamps in these views. Across both profiles the largest noon difference for those two hotels is one unit on an 8-bit channel. The `lamp` column records what the room actually did.

The mobile folders for Sherman and Tremont include an extra diagnostic pair, `control-before.png` and `control-after.png`. These force all dining rooms off at 17:30. Their JSON files list the lit dining rooms at each step. The initial view and the ordinary visitor action were reproduced first. Each all-off pair matches byte for byte.

## Local Palmer House walkthrough

[Original dusk](palmer/desktop/town/dusk-before.png) · [Revised dusk](palmer/desktop/town/dusk-after.png) · [Lamps out](palmer/desktop/town/out-after.png) · [Lamps relit](palmer/desktop/town/relit-after.png) · [Measurements](palmer/desktop/town/comparison.json)

The desktop walkthrough entered from the street. Both versions used the same December 16 town snapshot (`02a63cbcaa`), surrounding renderer (`1452b77cc3`) and sky settings. The 1871 interior source was checked against the PR base. Only the light module changed between the two local builds. Five optional resources were unavailable in both runs. The JSON lists them. The exterior is older than the interior. This walkthrough did not use a new published town build or a physical phone.

At 17:30 the visitor stood at x,z 8.08,8.50 and faced 11.70,8.50 on the 5.2 m floor, looking down 22°. Both cameras, daylight, 0.148116 exposure and 64 interior draws matched. The automatic lamps were burning in the dining room. The window frames and the buildings across the street remain visible. The blue edging on the serving bowls is clearer.

| Sample | Pixel rectangle | Before | After |
| --- | --- | --- | --- |
| Left linen, mean RGB | (33,460) to (140,527) | 239.5 / 139.9 / 55.5 | 226.7 / 156.4 / 121.1 |
| Left linen, luma range | Same | 40.40 | 55.75 |
| Middle parquet, blue channel at zero | (528,456) to (723,729) | 100% | 0.02% |
| Shaded boards, blue channel at zero | (420,745) to (722,796) | 100% | 0% |
| Shaded boards, mean luma | Same | 88.91 | 81.94 |
| Shaded boards, luma range | Same | 22.46 | 22.61 |

Samples exclude the last x and y coordinate. Luma range means the 95th percentile minus the 5th percentile, using the display coefficients given below. The shaded floor looks slightly darker in the final image, with similar contrast. Equal input luminance does not guarantee equal display luma after colour adjustment and tone mapping.

The first noon views in town differed by 0.09 stop while exposure settled (26.28 to 24.69). Use the two `step` views, taken 45 cm to the side, to check window detail. Exposure matched at 26.6488, both frames used 65 interior draws and 99.9955% of pixels were identical. The sampled linen, wallpaper, window, floor and shade matched.

At 17:30, putting the lamps out and relighting them restored both the original exposure (0.148116 → 0.413167 → 0.148116) and white balance. Only 27 of 1,024,000 pixels changed between the automatic and relit frames, with a maximum channel difference of 4/255. No page errors were reported.

**Remaining light issue.** Warm light still shows on the lower walls, chair legs and sides of the tablecloth when the dining room lamps are out. The same effect is visible in the [original isolated view](palmer/mobile/off-before.png). In town the middle parquet sample brightens from 77.48 to 101.23 mean luma as exposure adapts. Check for light from below by switching the lamps one floor down independently, then check the vertical interpolation between light probes. No cause has been established.

## Local checks

[Lighting](tests/light.log), [landmarks](tests/landmark.log), [surfaces](tests/surfaces.log) and [models](tests/models.log) passed 88 tests. The page lighting benchmark recorded 1.49 ms against its 3.05 ms limit at the suite's 4× factor. The separate landmark walk, covering more than the photographed rooms, recorded the following Light peaks.

| Hotel | Rooms | Draws | Triangles |
| --- | ---: | ---: | ---: |
| Palmer | 24 | 60 | 113,763 |
| Sherman | 46 | 60 | 149,692 |
| Tremont | 42 | 60 | 140,784 |

## Next inspection · glass at the table

An independent visual review preferred the revised lighting at both Palmer and Sherman. In the Sherman close view the linen still looks slightly pink, and pale napkins blend into the china. The clearest remaining material problem is the brown, opaque appearance of the stemware.

Use `setting-after.png` in the four folders below. Compute median red, green and blue in a 7 × 5 patch centred on the bowl, then repeat 46 px to the right on plain linen. The ratio below uses display luma (0.2126 R + 0.7152 G + 0.0722 B), measured directly from the PNG. These readings establish a baseline for the next comparison.

| Hotel | Profile | Bowl centre x,y | Bowl luma / linen luma |
| --- | --- | --- | --- |
| Palmer | Desktop | 701,475 | 64.4% |
| Palmer | Phone | 256,457 | 69.4% |
| Sherman | Desktop | 701,490 | 56.9% |
| Sherman | Phone | 256,472 | 61.8% |

Test whether lighting the horizontal linen underneath clear glass from the existing probe coefficients improves the bowl colour. The current proxy uses the sloping glass face and can include the floor at shallow angles. Keep the rim distinct, check highlights after a sidestep and verify that dark bottles retain their tint. Compare before and after at noon and 17:30 with no new texture lookups, geometry or draws. This is a follow-up to [handover A4](https://github.com/kevinrhaas/chicago-tickets/blob/main/1871-INTERIORS-HANDOVER.md).
