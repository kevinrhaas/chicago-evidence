# T-3866 — wild vines and July-native decorations

Ready for integration, not yet Native-qualified or merged. No application commit made. Writing worktree `/workspace/work/living-flora-form`, base `465e548de4b47658b88e563a9ebed78e27b690a9`.

Patch: `/workspace/work/living-flora-form.patch`, SHA-256 `2ddf9e3b3ee02e9116bef88030003b9184647d34ec2dd30a993f8f9facc5e246`.

Changed paths only:

- `chicago/4d/renderers/web/js/tree-instances.js`
- `chicago/4d/renderers/web/js/tree-model.js`
- `chicago/4d/renderers/web/js/trees.js`
- `chicago/4d/tools/test_tree_phenology.mjs`

## Behavior and interface

`TreeInstances._build` passes its existing `season` object to `buildTreeTemplate`, alongside the already computed species/variant `leafCover` and `leafScale`. `vine_drape` now accepts all of them rather than losing crown options. Every leaf anchor has a stable cover rank evaluated before the LOD subset. Leaves that open or shed cannot rerandomize surviving leaf orientation or supporting woody strands. Spring leaf size scales about the same attachment point. Winter has no area-bearing leaf/fruit triangles and retains the existing readable zero-area batch placeholder.

Only July-derived wild decorations receive nested `season: 'summer'` metadata: green grape clusters from `july.inflorescence`, and the native open-plain shrubs' July bloom. Geometry omits these outside the summer viewing model. Undated legacy calls preserve the source season; existing explicit yard spring/fall heads and hips have no restriction and remain. No arbitrary historical date, new citation, plant placement, ID, source/confidence tier, species selection, density, trunk silhouette or performance threshold changed.

The no-output card buffer deliberately walks the original random draws for omitted vine leaves. This avoids allocating invisible vertices while preserving original summer geometry and the exact random recipe of surviving cards. This happens at forest build, not per animation frame.

## Validation actually completed

`node --check` on all four changed files and `git diff --check` passed.

Runtime tests, logged at `/workspace/work/living-flora-form-targeted-tests.log`:

- Expanded original `test_tree_phenology.mjs`: actual grape/creeper geometry at near/mid/far/distant, persistent exact wood attributes, monotonic leaf cover and stable surviving vertices, spring size, native July fruit/flower absence, autumn hydrangea heads and rose hips retained. Actual `TreeInstances.build` at Full/Balanced/Light for two dates within spring and winter.
- Original `test_tree_rebuilds.mjs`: overlapping seasonal rebuilds, live fire scorched wood/hidden leaves and restore, released CPU arrays, independent forests.
- Original `test_tree_motion.mjs`: tier hysteresis/batches and color/directional-shadow/point-shadow leaf motion.

External source-to-source compatibility check `/workspace/work/living-flora-form-summer-compat.mjs`, log `/workspace/work/living-flora-form-summer-compat.log`: **448 exact geometry comparisons** against unmodified Dev465e tree-model source, every ARCH habit at all four LODs and ordinary/coarse options including Full sprays, plus grape/creeper. All wood/leaf attributes and indices were byte-identical for summer. Baseline module saved at `/workspace/work/living-flora-form-baseline-tree-model.mjs`; it was read from Git HEAD, no historical source modified.

## Limits and outstanding release work

- Parent must run the complete original Native gate on the combined staged tree before its manual commit, plus published desktop/phone smoke, original performance checks, preflight and source-bound seasonal/fire visual review before Dev merge.
- No claim of new photographic detail, continuous crop growth, canopy snow, wet bark or drought simulation. Wild vine timing reuses the existing dated crown model; it is a reconstructed seasonal view rather than historical-day botanical observation.
- Autumn ripe fruit is not invented. July hard green grapes are omitted outside summer; adding ripe/persistent fruit needs an explicit species appearance rule.
- This patch does not rewrite the legacy `trees.js` head path (e.g. basswood heads), which is separate from grown native shrub blooms; broader coverage audit should keep that visible.
- An external visual harness can temporarily wrap the cached `TreeInstances.prototype.build`, record `this.stems` whose `kind.spec.form` is `vine_drape`, trigger an existing season rebuild, then restore the prototype. It can stand at those exact runtime vines without adding a product-only probe. Geometry-only tests do not certify a random riverbank camera's visible vine identity.

Suggested liberty entry: the same recorded riverbank grape/creeper leaf anchors grow and shed according to the existing reconstructed seasonal/date model; native July-only flowers and hard green fruit are withheld in other seasonal views. This changes no historical placement claim.
