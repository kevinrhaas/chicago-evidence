# Tracking desktop cost in Sherman House

The same gaslit place setting at 17:30 submitted **2,037,694 triangles** before and after this change. An additional capture with the renderer instrumented produced a byte-for-byte match to the revised PNG. Its [batch record](log.json) counts the change in Three.js call and triangle totals at each renderBufferDirect submission. It checks membership of the landmark group and reads the kit metadata for generated meshes.

| Batch | Instances | Triangles |
|---|---:|---:|
| Windsor chair | 222 | 1,410,588 |
| Dining table | 38 | 271,396 |
| Sideboard | 7 | 105,420 |
| Other detailed furniture | | 197,576 |
| Other interior geometry | | 52,702 |
| **Interior subtotal** | | **2,037,682** |
| Outside the interior group | | 12 |
| **Frame total** | | **2,037,694** |

The desktop entry in [the memory ceilings](https://github.com/kevinrhaas/chicago/blob/68ef3873e835fed4a39e8406a4579c481ee52009/chicago/4d/tools/memory_ceilings.json) allows 500,000 interior triangles and 160 draws. This view has only 27 frame draws. A single instanced draw submits 222 chairs even though the camera looks down at a glass. A low draw count cannot certify the geometry budget. Use per-instance view rejection and measured levels of detail as candidates for a separate performance pass. The three smaller totals in the table must still be counted after optimizing the chairs.

From the directory described in [the replay notes](../REPLAY.md), run the following after the dependency setup.

```sh
TRIANGLES=1 ONLY=glass node "$D/capture.cjs" wood-final sherman desktop 17:30
node "$D/desktop/details.cjs" "$D/replayed/wood-final/sherman/desktop/1730/log.json"
```

Run `node desktop/details.cjs` from the evidence directory to verify the recorded sums without rendering. This local measurement does not estimate hardware frame rate.

## Testing one possible reduction

For each generated mesh, a second probe transformed the local bounding box for each instance to world coordinates, expanded it by one centimetre and tested intersection with the current camera frustum. The probe did not remove any geometry. It reproduced the same image and reports the counts in `intersecting`. Assuming all the other batches remain, the calculated `projected` total at the Sherman table is 530,488 interior triangles. Only 48 of the 222 chairs and nine of the 38 dining tables intersect this frame by that test. This conservative view test alone would still leave the scene 30,488 triangles over the desktop budget. Neither the estimate nor the real submission count measures how many triangles survive the depth test.

## Crosby’s Opera House

[Repeat the count at Crosby’s](gallery.json). The panel picture, curtain and box probes reproduced the three revised images byte for byte. These are Full desktop views at noon.

| View | Submitted inside | Estimate after rejecting generated boxes outside the view |
|---|---:|---:|
| Art gallery | 184,199 | 13,754 |
| Down the aisle | 8,299,255 | 3,467,582 |
| Looking at the side box | 8,466,051 | 948,766 |

At the aisle, the 352 chairs alone submit 5,546,816 triangles. The camera test retains 202 of these chairs. Even if everything else were free, the ceiling would allow at most 2,475 triangles per retained chair. Distance-based detail and geometry budgets need separate testing. Preserve seated silhouettes, including the people and chairs seen from the circles.

```sh
TRIANGLES=1 node "$D/capture.cjs" wood-final gallery desktop 12:00
node "$D/desktop/details.cjs" "$D/replayed/wood-final/gallery/desktop/1200/log.json"
```
