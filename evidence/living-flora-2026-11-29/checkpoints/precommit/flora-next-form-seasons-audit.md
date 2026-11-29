# Flora form and seasonal audit — 2026-11-29

Read-only baseline: `/workspace/work/tree-refinement-latest-release`, prior qualified source `0074377edc586090fde0d51eec53b72303fe85d2`. No tracked file, generated mirror, ref, or historical evidence changed. Applicable `chicago/4d/AGENTS.md` and `docs/PIPELINE.md` read. New implementation must use current Dev in an isolated writing worktree.

## First useful patch

**Make wild climbing plants actually lose their leaves and July fruit.** `tree-model.js:1763` dispatches `vine_drape` to `buildVineTemplate(spec, seed, lod, {conf})`, dropping the dated `leafCover`/`leafScale` the instancer already calculated. `buildVineTemplate` (2131 onward) always emits the full leaf curtain and `spec.berries` (the record's hard green July grapes). `trees.js:5331` wraps the common grown leaf material with the generic deciduous colour rule, rather than the separate wall-vine discard rule. Winter recolours these cards but never removes them.

A direct Node call against the real builder confirmed the same indices for `leafCover` 1, 0.3 and 0, at the same seed and skeleton:

| LOD | wood triangles | leaf/fruit triangles at all three covers |
| --- | ---: | ---: |
| near | 200 | 126 |
| mid | 60 | 34 |
| far | 30 | 10 |
| distant | 30 | 2 |

This affects `vitis_riparia` and `parthenocissus_quinquefolia` grown on river woods' edge trees (`trees.js:3848` onward). Wall ivy in the Prairie district is a separate `vine_wall` path that already accepts `leafCover`; it must remain correct.

Suggested ownership: `tree-model.js`, a narrow option pass-through in `tree-instances.js`, and a focused runtime geometry test. Coordinate the instancer edit with the wind/quality owner. The existing dated crown is sufficient to thin stable vine anchors and scale spring leaf; no historical planting data or species geometry budget increase is needed. Keep the same ropes, positions, IDs, deterministic anchor seed, and LOD membership. July fruit should be emitted only in the summer viewing model; an autumn fruit phase would need an explicit reconstructed species rule rather than retaining hard green July fruit.

## Existing detail to preserve

- `tree-model.js` has distinct ordinary habits for 20+ tree/shrub forms: elm vases, oaks, willow, cedar, pine, nursery shrubs, clipped evergreen forms and tub palms. Generic skeletons vary height, clear bole, stem count, branch attachment and directional crown envelope. Full close detail adds leaf-spray orientation and woody leaflets; lower tiers keep the same skeleton.
- The committed grown-tree atlases distinguish leaf shape (including scale and needle) and eight bark habits. Full bark uses its normal map and foliage a small bump; Light loads reduced textures and omits bark relief. The legacy procedural `tree-surface.js` atlas is not the grown atlas and should not be mistaken for the main species material.
- Full close root flares, collars, continuous bark grain and surviving bud ranks are already present from the merged batch. Avoid adding more polygons before checking whether lighting hides them.
- `tree-phenology.js` continuously changes dated deciduous leaf cover and spring leaf size, with bounded stable per-variant timing. Evergreens bypass leaf loss. Yard plant palettes/blooms in `front-yards.js` already distinguish species and representative seasons; palms/tub plants are brought indoors outside summer, annual bedding absent in spring/winter.
- Garden crops have genuine species construction, soil beds/walks, three distance levels, separate July and August summer calendars, spring sowings, autumn harvest/spent forms, and winter perennial canes. Do not replace this with uniform dead vegetation or a July recolour.
- Dead tree skeletons are broken from their species tree. Snags use 0.35 live stiffness; fallen logs have zero flex. Those are existing behavior, not missing implementations.

## Other concrete gaps

1. **Grown native shrub flowers remain tied to July.** `trees.js:1735–1753` places `july.inflorescence` in `spec.bloom`, and `tree-model.js:1978` emits it whenever clumps remain. No explicit spring/fall season gate reaches this branch. Generic foliage season colour is applied to the leaf material, while solid nursery blossoms live in the wood material. Species/season flower policy should be explicit before broader bloom upgrades; winter with no clumps already omits these flowers.
2. **Grown bark/leaf materials do not respond to wetness or snow loading.** `tree-instances.js` fixes wood roughness at 0.94 and leaf roughness at 0.74/0.78. The inspected tree/yard/garden materials have no rain/wetness input. Ground snow is handled through `patchSeason`; canopy snow loading and leaf wetness are absent. These need a shared environmental material response, with Light retaining cheap colour/roughness and no new map allocations. Drought is not an existing tracked weather input and should not be presented as historical fact.
3. **Seasonal gardens are representative snapshots.** `SEASON_CROPS` replants on season name. The renderer is not yet continuously date/growing-degree driven between sowing and harvest. Preserve the existing scene-specific July/August distinction and provenance if adding dated crop growth.
4. **Natural asymmetry can improve within current geometry.** Current scaffolds retain a strongly regular whorled pattern (`children` and excurrent laterals around `tree-model.js:790–830`). Use stable species-bound variance in attachment spacing, dominant branch length, missing minor branches and crown exposure. Keep all LODs on the same unmodified skeleton and prohibit foliage unsupported by wood. Confirm by near/winter images before calling any form photorealistic.
5. **Age and pruning are a placement-data distinction.** Existing `young/broad_head/limbed_head/high_head` street elm forms show the model can carry age/pruning, but extending this across years requires explicit existing-record attributes or declared reconstruction. Do not infer age from scene year alone.

## Suggested validation for first patch

- Real `buildTreeTemplate` calls for draping grape/creeper, all four LODs: winter has no area-bearing leaf/fruit triangles, wood byte-identical; partial cover has fewer leaves; surviving leaf vertices stable when only cover changes at fixed scale; shrinking spring leaf leaves attachment points/ropes fixed; summer output unchanged at full cover.
- Actual `TreeInstances.build` season calls: spring/fall/winter propagate the policy, evergreen and dead tree behavior unchanged, no empty BatchedMesh range. Zero-area placeholder triangle is acceptable if the shared census requires it.
- Render riverbank vines at walking height in 1812 and 1835 for spring/summer/fall/winter plus Full/Balanced/Light. Look at leaf loss, supported attachment, winter ropes and LOD continuity. Do not substitute bare unit geometry for visual inspection.
- Keep original complete Native gate before any manual commit and the original published desktop/phone smoke and performance checks before Dev merge. No threshold/profile/assertion changes.

No claim that the current plants are photorealistic; branch regularity, card grain and harsh shadowing still matter beyond these correctness gaps.
