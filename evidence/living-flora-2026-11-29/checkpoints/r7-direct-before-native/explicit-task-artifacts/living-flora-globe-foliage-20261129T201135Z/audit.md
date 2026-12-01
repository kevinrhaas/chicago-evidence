# Cunningham clipped-evergreen rendering fix

Candidate model SHA-256: `dcc4f79b1770d5ac91be7d63a58777c0fa27b90bfac7e316973d6d7f249ee483`. Based on exact prior-primary bytes `acc973417e0bdf39c57b2ac17e871b63364d0c229d357220fbc83971a5576ca2`; all existing R5/form/season/disposal source preserved.

The reconstructed 1904 parcel `prairie_1824` contains two `globe` evergreens, each 1.08 m tall and 1.19 m wide, at [1384.93,-3285.84] and [1385.93,-3294.34]. The prior code appended a closed faceted core to the opaque wood buffer and sampled one bark texel. This creates the reported green ball beneath separate leaf sprays and leaves green geometry in wood when fire hides leaves.

The replacement fills the clipped envelope with separate alpha-tested scale-leaf quads at varied depths and orientations. It retains all old support and outer-spray bytes, uses its own stable bud ranks and random stream, respects leafCover/leafScale, and uses the existing leaf color, directional-depth and point-distance materials. Full close adds no new helper support tubes; Light uses fewer inner sprays. No new meshes, draw calls, texture assets, geometry policy or Native steps.

| Globe level | Old triangles | New triangles | Old buffer bytes | New buffer bytes | Delta bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| near | 2280 | 2216 | 170587 | 172224 | +1637 |
| close | 6172 | 6108 | 576467 | 578104 | +1637 |
| mid | 350 | 326 | 28416 | 29562 | +1146 |
| light-mid | 350 | 326 | 28416 | 29562 | +1146 |
| far | 62 | 42 | 3296 | 3606 | +310 |
| light-far | 62 | 42 | 3296 | 3606 | +310 |
| distant | 14 | 14 | 1116 | 1116 | +0 |

These are one deterministic geometry-template comparison (seed 3866), not per-frame or total-scene memory measurements. The same core allowance reductions and per-level byte deltas hold for all four clipped habits in the receipt. Template vertex bytes rise because separate masked sprays cannot share the opaque body’s connected vertices. Garden template sources and buffers are unchanged by this patch; its existing 3.6 MB cap and field triangle limits are unaffected.

Focused validation: `node tools/test_tree_phenology.mjs` passes in the private checkout. New coverage tests all four clipped habits at ordinary/Full-close/coarse near/mid/far paths, real nonconstant scale-leaf UV masks, absence of foliage-coloured opaque wood, bare leaf removal, the actual two Cunningham plants at Full/Balanced/Light in summer/winter, leaf material/depth/distance routing, and fire/reset. The exact prior-primary model fails the new opaque-green-wood assertion through an external read-only module loader. Original test assertions remain. The initial private sparse fixture omission is retained in a separate log; the committed input was copied to the private checkout and the full focused test then passed.

External CPU geometry comparison verifies original branches and outer sprays are byte-identical, every new inner-spray vertex stays in the clipped envelope, and no template triangle count increases. The original WebP atlas’s used clump tile 17 discards 60.04% of cropped texels at the original alpha cutoff 0.38; it spans alpha 0–255. Thus these sprays carry actual holes instead of the prior constant opaque bark sample. This does not qualify compressed texture sampling on the GPU.

Visual review, actual served Cunningham standing cameras, complete Native and release qualification remain with the parent workflow. No browser or primary/index/ref change or commit was made by this parcel. The patch only contains tree-model.js and the already Native-listed test_tree_phenology.mjs.
