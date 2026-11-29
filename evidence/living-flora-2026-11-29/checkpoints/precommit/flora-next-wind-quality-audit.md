# Flora wind and quality audit

Read-only audit of frozen `tree-refinement-latest-release`, source `0074377edc586090fde0d51eec53b72303fe85d2`. No source, generated output, refs, or historical evidence changed. Applicable AGENTS and PIPELINE read. Current Dev must be rechecked before edits.

## Existing behavior worth preserving

- `wind-gust.js:19–63` supplies one smooth traveling gust field to trees, prairie flora, flags and wind audio. `main.js:8435` advances it once per frame and respects animation hold. This is explicitly reconstructed visual/audio rhythm, not historical weather.
- `tree-surface.js:255` shares deformation between color, sun-depth and point-distance materials; `tree-instances.js:620–642` disables fine flutter on Light. Leaf flutter is cheap, existing bark/leaf relief has Light exclusions.
- `flora.js:8660–8800` already transforms prairie blades after botanical yaw, anchors motion at the base, modifies normals, and shares the town gust. Existing full/balanced/light botanical segments = 3/2/1; distance rings use coverage rather than plant-growth scaling.
- `tree-instances.js:50–110` already has tiered near/mid/far/distant geometry, culling, reduced shadows, hysteresis, close Full sprays, and dithered transitions. Preserve stable positions/species census through tier changes.
- `tree-model.js:1782` makes ground logs rigid and dead upright wood stiffer. `street-trees.js:438` retains/reapplies fire state through seasonal/detail replacements. `tree-instances.js:503` hides burnt leaves and chars wood.
- Gardens and 1904 back-yard crops already have season-specific recipes, dormant winter bushes/canes and tiered meshes; all supported-year paths reach these reusable growers. Kitchen garden planting is reconstructed with committed calendar provenance.

## Missing or incorrect coverage, ordered by value

1. **Kitchen gardens and fields do not move at all.** `gardens.js:1700–1725` builds crop color/depth materials with no wind hook; `gardens.js:1880` only updates distance selection. This includes 1812/1835 kitchen gardens, weeds, fruit bushes, and field corn. `back-yards.js:1186–1200` independently creates the same growers' materials without wind, so fixing only createGardens would omit the 1904 kitchen rows.
2. **Tree wind direction follows each plant's arbitrary yaw/scale.** `tree-surface.js:263–299` correctly evaluates phase/gust in world coordinates, but adds displacement to template-local transformed.x/z BEFORE the batchingMatrix subsequently rotates/scales it. Adjacent yawed trees therefore bend in differing compass directions under one gust. Garden ivy deliberately uses negative flex for local outward-only motion; preserve that exception and its wall clearance. Fix ordinary displacement using the effective transform/inverse vector transform, or apply in post-transform world position while keeping shadow passes identical.
3. **The common field's direction and plant displacement differ.** `wind-gust.js` defines east/north NE; scene z = minus north. Prairie `flora.js:1333` uses positive z for its wind vector `(0.82, 0.57)`, and unrotated tree displacement is positive x/z too. A canonical scene-space direction should come from `GUST.dir`, including the north-to-minus-z conversion. Do not change this by introducing a second independently phased gust.
4. **Railway verge tufts remain static.** `railway.js:1263–1276` sets a static card material; there is no wind hook or grass-specific seasonal shader. `main.js:3153` coats railway opaque materials as ground in winter, so grass gets snow rather than a dedicated dry/dormant blade response. This path needs its own follow-up or an explicitly owned combined change.
5. **Architectural GLB vines have seasons but no evident wind patch.** `main.js:3123–3130` patches isWallVine materials for season only, whereas procedural front-yard wall ivy uses tree wind. A later pass must distinguish attached stems/masonry from leaf flutter and respect the existing picture match/geometry provenance.
6. **Burnt wood keeps the live template's wind flexibility.** Per-instance fire changes hide leaves and tint wood only (`tree-instances.js:503–526`); unlike `spec.dead`, fire does not reduce a live template's flex. Reduced motion for charred branches could be added with a dedicated per-instance property; avoid abusing fade alpha or RGB tint as an implicit physics flag.
7. **No adjustable weather simulation currently exists.** The baseline has seasonal snow and fire wind but the gust file explicitly says it is not weather. Wet surfaces, rain loading, directional storm controls, and drought/wilt are new features requiring explicit reconstructed parameters and visual review, not claims about existing implementation.

## Recommended limited batch and ownership

- Wind/material agent: `tree-surface.js` plus `wind-gust.js` canonical direction and meaningful yaw-invariance/depth-parity validation. Optionally `flora.js` only for canonical direction import; coordinate with its other owner.
- Garden agent: `gardens.js` + `back-yards.js` + a reusable `garden-wind.js` helper. Add botanical motion attributes at the grower level so both consumers inherit them. Animate supple stalks/leaf tips; preserve soil hills, cabbage heads/root crops, melons, poles, vine supports and rooted bases. Match corn ear motion to its parent stalk rather than leaving it floating. All seasonal looks, far field cards and lowSpec lazy planting must remain supported.
- Geometry/detail agent remains disjoint from these files unless explicitly coordinated. Root owns integration, tickets/changelog/liberty/docs, full Native/preflight/published desktop+phone smoke, original performance policies and merge.

## Focused acceptance before broad gates

- At several yaw rotations and nonuniform scales, an ordinary batched plant's world displacement remains in the common wind direction; root displacement stays zero. Verify real generated shader or rendered/transform-feedback positions, not an unrelated JS formula.
- Color, sun shadow and point shadow deformation must match. Retain original leaf cutouts and garden field-card no-shadow rule. A new patch must compose with existing callbacks, confidence/leaf-light hooks, program keys and batch instancing.
- Repeated garden season/detail changes and lowSpec lazy activation retain counts and disposal behavior; winter has no warm-season crops; empty/unsupported garden layer stays inert. Full/balanced/light keep existing triangles/draw calls and no per-plant CPU frame loop.
- Moving visual review at fixed shared gust times: trees, prairie, gardens, back-yard rows, corn field, dormant winter canes, and wall ivy. Include wind-held screenshot checks and unchanged original performance/Native release gates. Do not describe static screenshots alone as motion validation.
