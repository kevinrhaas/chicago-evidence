# Chicago 4D lighting and materials • 27 December 2026

Paired WebGL2 renders on Chromium with SwiftShader. Each pair holds the camera and light fixed. These are isolated studies of real assets with controlled surroundings. Real GPU timings, phone memory and a full walk are outside these fixtures. No picture here is a historical source.

| Test | Before | After | What to inspect |
|---|---|---|---|
| T-4679 | ![Lake Street](gas-before.png) | ![Lamp spill](gas-after.png) | 1871, Lake Street west of Clark. The awning below Caps & Furs. Both frames used 72 calls and 404,680 triangles. The grid adds 24 KiB. |
| T-4677 | ![Booksellers](indirect-before.png) | ![Weighted occlusion](indirect-after.png) | Booksellers’ Row. Check the pale surround above the shops and the window edges. The existing post-process approximates indirect weighting from a luminance ratio. |
| T-4678 | ![Wheels](contacts-before.png) | ![Contact](contacts-after.png) | The 1904 brougham’s tire at the ground. Only the short visible part of the light path can cast a screen-space shadow. |
| T-4680 | ![Green Tree](tavern-before.png) | ![Filtered](tavern-after.png) | Green Tree Tavern, 1835. Small highlight change. A 72-frame walk did not establish a shimmer reduction. |
| T-4681 | ![Armour](coach-before.png) | ![Worn varnish](coach-after.png) | Armour brougham, studio light. The reflection on the rear panel spreads over the worn finish. 52 calls, 93,654 triangles, 5 textures on both sides. |
| T-4682 | ![Original grade](cinema-before.png) | ![Cinema](cinema-after.png) | Booksellers’ Row. Warmer highlights and greater contrast, optional. |

## Reproduction

Use [#3407](https://github.com/kevinrhaas/chicago/pull/3407) and [#3408](https://github.com/kevinrhaas/chicago/pull/3408) based on d7c0f171. Serve chicago/4d over HTTP. Open tools/ultra_street_study.html for the three Ultra toggles, tools/coachwork_study.html?coach=armour for the varnish. Copy gaslight_study.html beside these study files after running `node tools/bake_fake_rooms.mjs --out interiors/fake-rooms --year 1871` from chicago/4d for the Lake Street study. In the walkthrough use Full detail and Ultra with gaslight=1, indirectAO=1, contacts=1 or grade=cinema as separate query parameters. Test on eligible desktops. Remove the parameters to restore the usual presentation.

The gaslight and three Ultra effects each reproduced their baseline on reset. All three 960 × 600 studies used 24,192,000 bytes of Ultra render targets. The 73-sheet KTX2 check and the two ktx validations passed. The texture files grew by 2,628 bytes in total. Level zero and non-roughness inputs stay unchanged before lossy compression.
