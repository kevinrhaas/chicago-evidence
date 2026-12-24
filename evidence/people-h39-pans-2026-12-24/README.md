# T-4324 (People H39) round 3 — rendered pans of people's thin edges

Tool: `chicago/4d/tools/pan_edge_flicker.mjs` (kevinrhaas/chicago, branch `claude/project-thread-t80a0k`, commit 60744e314).

    node tools/pan_edge_flicker.mjs --subjects john,frances --res 1440p,4K,phone --dist 1.5,3,8 --frames 60 --json pans.json

- **What drew it:** Chromium headless, ANGLE on SwiftShader (Vulkan 1.3, Subzero), a 4x multisampled
  canvas (`gl.SAMPLES` 4). A software rasteriser with real multisampling and alpha-to-coverage and the
  shaders as they ship. Not a GPU: its sample pattern and alpha-to-coverage mapping are SwiftShader's.
- **Scene:** `tools/people_match_stage.html` (one catalogue body through humans.js, stage light, tier full, LOD 0):
  John J. Glessner 1904 (gold wire spectacles, felt derby, short hair) and Frances M. Glessner 1904
  (bun under a plumed hat, lace jabot). Standing (`idle`, 2 s in), camera at 1.68 m eye height, 25 degrees
  off their heading, 1.5 / 3 / 8 m from the head, 72 degree vertical field of view (the town's default).
- **Screens:** a window round the head of a 2560x1440 frame, a 3840x2160 frame, and a 390x780 phone at
  pixel ratio 1 (the phone boots at Low sharpness).
- **Pan:** a screen-space pan by view offset, 1 % of the frame height a second at 60 fps for 60 frames,
  20 degrees off horizontal (the models' pan). No parallax, nobody moves, no frame reads another.
- **Paths:** `today` = `?hairedge=sharpened&rimedge=today&laceedge=today`; `filtered` = the three filtered
  edges (the default after this PR); `truth` = today drawn at 4x the pixels on the same 4x canvas, box
  filtered (64 samples a pixel).
- **Metric:** tracked edge flicker (std of luma 0..255 along each footprint pixel's track), floor = the
  same on truth, excess = above the floor. Footprints: the meshes left out of the colour pass (shadows
  kept), grown 1 px; the hat and the coat as the band of their outline.

## Totals (excess flicker summed over the 6 pans of each screen)

| feature | 1440p | 4K | phone |
|---|---|---|---|
| spectacle rims | −77.2 % | −71.9 % | −65.4 % |
| lace | −65.7 % | −68.7 % | −48.0 % |
| hair | −9.6 % | −8.1 % | −8.9 % |
| hat outline (brim) | −2.7 % | −1.7 % | −5.1 % |
| coat outline (control, no switch) | −1.8 % | −2.2 % | −1.3 % |

Per pan: `pans.txt`, `pans.json`. No pan's flicker rose. Static error (frame 0 vs truth) fell everywhere
except lace at 8 m and lace on the phone at 3 m, which rose by 0.1–0.5 of 255 (a hair brighter).

## Pictures

`*.jpg`: frame 0 today | filtered | reference, and below each the shimmer map through the pan.
`*.gif`: today | filtered through the pan, held on the figure (the pan undone) so the shimmer shows.

## Limits

- Software rasteriser, not a GPU. The tool's `--gpu` (and `--headed`) runs the browser's own GPU on the Mac.
- Hair at 3 m and beyond draws its strands as their mean (under a pixel), where the hair switch changes
  nothing by design; the hair and hat outlines that remain are ordinary 4x edge stepping (the coat control
  shows the same), which only a temporal resolve or more samples would cut. Not attempted.
- Fingers not measured here (round 2 measured them: no switch). A standing figure; no walk or camera cut.
