# Hanford House, 2008 South Calumet Avenue

The December 1883 engraving shows one upper window above three tall principal-floor windows and three short basement windows. This group is on the south wall between the round oriel and the Calumet Avenue corner. The existing dev model repeated three broad windows on both upper floors and omitted the basement row. The patch defines the seven openings individually in the Hanford House structure record.

![Identical south-wall crop from the 1883 engraving, the dev model and the rebuilt model](south-windows.jpg)

Paul C. Lautrup drew the perspective for Jaffray & Scott. It appeared on page 147 of the December 1883 *Inland Architect and Builder*. The Glessner House blog reproduces a crop of this drawing. The window counts are visible in the original. The dimensions below are estimates from the project's fitted camera. [Original plate and source notes](https://github.com/kevinrhaas/chicago/tree/0f6bb5b4b86334c72b8d9c6211aec15679fd0614/chicago/4d/data/sources/assets/hanford_2008_plate_t3791)

| Floor | Windows | Centers along the wall | Sill above grade | Width × height |
| --- | ---: | --- | ---: | --- |
| Chamber | 1 | 22.10 m | 6.00 m | 1.00 × 2.00 m |
| Principal | 3 | 21.15, 22.20, 23.25 m | 2.15 m | 0.70 × 2.40 m |
| Basement | 3 | 21.15, 22.20, 23.25 m | 0.35 m | 0.60 × 1.00 m |

Both reference views still have the verdict `differs`. Three discrepancies remain open. The pointed roof apex sits too far back and too low. The front pavilion extends past the step visible in the engraving. The porch stairs should run north along the front. [Full plate and reconstructed house](plate-overview.jpg)

## Reproduce the candidate

The patch applies to Chicago dev commit `0f6bb5b4b86334c72b8d9c6211aec15679fd0614`. It updates the structure record and the discrepancy lists for both reference views. From a full checkout of that commit, apply the patch at the repository root and rebuild the assets. [Source and review patch](hanford-south-windows.patch)

```sh
git apply --check /path/to/hanford-south-windows.patch
git apply /path/to/hanford-south-windows.patch
cd chicago/4d
python generators/k01_emit.py --only hanford_house_2008_calumet
python generators/k01_emit.py --only hanford_house_2008_calumet --check
bash tools/web_derivatives.sh --only hanford_house_2008_calumet__as_mapped_1904.glb
node tools/photo_match.mjs data/reference_views/hanford_house_2008_calumet/inland_architect_plate.json
node tools/photo_match.mjs data/reference_views/hanford_house_2008_calumet/glessner_blog_engraving.json
python tools/test_k01_hip_crown_dormers.py
```

The master rebuilt byte-for-byte. All 12 existing hipped-crown dormer tests passed. The opening list produced by the generator matched all seven entries above. Chromium rendered the compressed web asset at 1280 and 390 pixels wide. The plate comparison uses the recorded camera at its native resolution. The large comparison was assembled on a fresh browser page after the model rendered. Both captures of that model produced the same PNG hash.

| Rebuilt asset | Bytes | SHA-256 |
| --- | ---: | --- |
| Master GLB | 7,022,132 | `3ee4c162efc4b6e7543b95b563c2b02a481cbe50445912f49fd5162364296a15` |
| Compressed web GLB | 4,302,988 | `d164df7613e3fe3aad8e48580fd44820aed75a97045f516d6737af280e67258c` |
