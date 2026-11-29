# Verified conservatory shelter gap

Read-only **pre-fix R3/R4 finding**, 29 November 2026. This is a pre-existing material-treatment defect. The parent subsequently integrated a bounded foliage fix in R5 tree `277a9e0d96d3338a59a98e2e4fe1a7df8de58070`. The raw asset/shader proofs below are historical pre-fix diagnostics, never post-fix qualification. They do not claim a particular camera's visibility or a browser/GPU render. The initial inspection was on R3 tree `8631fe73ffb19fe7728b39a942de7068ed278932`. R4 tree `41ec5936a6664fc99fe01e3032baa5bb07c51aa2` kept the relevant building, season, leaf-light, generator and GLB objects unchanged and stated the pre-fix limitation explicitly.

## What was verified

The actual 1904 sidecar `chicago/4d/data/sidecars/1904/pullman_glasshouse_1800_calumet_pavilion.json` selects K13 asset `gltf/pullman_glasshouse_1800_calumet_pavilion__as_standing_1904.glb`. Its web GLB has an opaque, untextured material 7 named `k13_foliage`, with base colour `[0.13, 0.24, 0.10, 1]` and roughness 0.95. It has neither a vine atlas nor shelter metadata. The published asset is 415,924 bytes, SHA256 `4e84901ad2c6be42c9af980c7b240ec033e0f7a1ad9e67e32653df749cedd1b7`.

Using the shipped Meshopt decoder on the actual compressed normal buffer found 11,040 normal vertices on this material, 2,506 with upward component above 0.8. Vertex 24 has normal Y exactly 1. The master GLB independently has this material and upward plant faces; its SHA256 is `f476f343a67a119d54c1ef7846b30ab52de3ab72ac1c4bfba5215fa0563a3d29`. These are actual interior low plants/palm fronds, not an inference from a generic material name alone: `generators/archetypes/k13_conservatories.py:75,86,115` maps `plant` and `palm_frond` to `foliage`; its plant cap at 1429 and palm upper faces at 2444 explicitly point upward.

## Actual batching and season path

`chicago/4d/renderers/web/js/leaf-light.js:60` only identifies a wall vine by its texture-generator or map name:

```js
return /vines/.test(material?.userData?.texture_generator ?? '')
  || /vine/i.test(material?.map?.name ?? '');
```

The actual K13 foliage fails that exemption. `buildings.js:786` therefore uses the ordinary building material route. The new batch bucket at `buildings.js:847–858` whitens the material and assigns `material.name = 'merged'`. Its actual source normals remain in the normalised geometry; no shelter attribute is introduced.

When a non-summer viewing season is first chosen, `main.js:3132–3137` traverses those actual material batches:

```js
if (m?.name !== 'merged') continue;
change(o, m, isWallVine(m)
  ? (x) => patchFoliage(x, FOLIAGE.vine)
  : (x) => patchSeason(x));
```

`season.js:217` defaults `patchSeason(material, kind = 1)`. Lines 227–232 install the shared uniforms and apply `chiSeason` to the final albedo after `<color_fragment>`. Winter sets `uChiSnow = 1` at `season.js:96–108`. Its actual snow expression at 161–169 is:

```glsl
float cover = clamp(kind * 1.15 + (n - 0.5) * 0.9, 0.0, 1.0)
  * smoothstep(0.45, 0.8, up) * uChiSnow;
c = mix(c, snow, cover);
```

The weighted noise term is between 0 and 1. For the actual upward-facing plant surface (`up = 1`), kind 1 and winter snow 1 replace 70–100% of albedo with snow before lighting. There is no roof, indoor or shelter mask. A shadow cast by the glasshouse does not suppress this albedo expression.

The isolated read-only shader-hook proof instantiated the actual material definition, applied the production batch name, `patchSeason`, and `applySeasonLook('winter', '1904-02-15')`. It confirmed `isWallVine = false`, installed patch, shared snow uniform 1, season-kind uniform 1 and no shelter mask. It assembled the real Three.js standard shader hook, without a GPU/browser render.

## Scope and next bounded fix

“Conservatory plants must stay sheltered from exterior wind/snow” is a valid requirement. “Conservatory plants remain sheltered from exterior snow” was false as a statement of the current material path. Exterior wind is absent from their separate baked route; that separation should remain.

A next batch should retain engine-neutral per-surface exposure metadata through GLB batching, exclude sheltered plants/interior surfaces from exterior seasonal precipitation and retain exterior roof/step treatment. Avoid a blanket exclusion based only on a material bucket name: indoor and outdoor surfaces may share a batch. A focused production-shader assertion plus actual inside/outside winter images should verify the result. Keep present plant positions/provenance and existing draw/geometry budgets.

R5 implements a narrower correction using the existing K13 semantic role: only `archetype === 'k13_conservatories'` and original `bodyRole === 'k13_foliage'` are cloned and tagged `userData.seasonExposure = 'sheltered-foliage'`. That exposure enters `materialKey`, and `patchSeason` returns without installing the exterior wrapper for it, including program-warm clones. This does not exempt floors, benches or every interior surface, does not add species and does not rebake the GLBs. Original focused positive/negative test logs are separate evidence; complete Native/published smoke and actual post-fix images remain required. Do not rerun the historic untagged-material assembly helper as if it exercised this new batching exemption.

Actual asset-derived camera suggestions and their limits are in `living-flora-k13-camera-source-proof.json`. The indoor proposal is at eye height 1.7 m above the actual 2.3 m podium and targets a real palm frond with upward normal 0.83946, not an added debug plant. The exterior control includes an actual upward-facing opaque dome surface that remains seasonal. Final screenshots must establish real framing and rendered treatment.

Proof files beside this report:

- `living-flora-sheltered-k13-asset-proof.json`: master and web asset definitions, sizes, hashes and normal metadata.
- `living-flora-sheltered-k13-shader-proof.json`: decoded published normals and production hook/uniform results; explicitly disclaims GPU/camera/performance verification.
- `inspect_living_flora_k13_shelter.mjs`: the small read-only reproduction helper.

No app, index, reference, Native process, browser, network or ticket was modified by this inspection.
