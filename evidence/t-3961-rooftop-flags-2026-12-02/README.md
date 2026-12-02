# T-3961 — prepared rooftop flag fix

Prepared against chicago dev `2d03ec22727bf4a888a93dcedde30aab910d0686`. This is a recovery checkpoint, not a code commit, full-gate pass, merge or deployment.

The patch updates the four landmark records and their phase-selected sidecars, four master GLBs, four compressed GLBs, the two asset manifests, one changelog entry and validation notes/status. It routes McVicker’s Theatre, Crosby’s Opera House, Tremont House and the Merchants’ Insurance Building through the existing animated `us_flag_37_star` path.

Apply on that base (or check/rebase onto current dev):
```sh
git apply --check T-3961-rooftop-flags.patch
git apply T-3961-rooftop-flags.patch
```

Completed checks:
- All four original master GLBs reproduce byte for byte from their original records.
- All four original input hashes match the current asset manifest with every current landmark texture sheet present.
- Updated meshes have one 37-star anchor each; their static geometry matches the same model with the cloth removed and the staff retained.
- All four original compressed derivatives reproduce byte for byte with glTF-Transform 4.5.0. Updated derivatives preserve identical canonical KTX2 texture payloads, after checking the source image hashes.
- The actual flag factory consumes every updated derivative's anchor. Shader time advances and holds on zero delta; position attribute versions stay unchanged.
- The US pattern is 37 stars and 13 stripes; 1812 and 1835 patterns remain distinct.
- The binary patch passes `git apply --check` against its original files.

The factory check used a stubbed canvas; it is not a GPU/rendering pass. The attempted desktop/mobile browser check failed before any page loaded: local Chromium startup was denied at its Mach-port registration. Local HTTP binding and direct GitHub access are also blocked. Cloud runtime tools are not attached to the task.

Still required: the full four-part `tools/check.sh`, preflight, applicable published desktop/390×780 smoke and actual moving/held frame verification. No assertion has been weakened. No runtime code PR has been opened because the repository requires the complete local gate before committing. Owner approval to use GitHub CI in its place was requested; no approval was received in the preparation turn.

Rebuild on a complete runner with the canonical producers:
```sh
cd chicago/4d
python3 generators/landmark_1871_emit.py --only mcvickers_theatre_1871,crosbys_opera_house_1871,tremont_house_1871,merchants_insurance_building_1871
tools/web_derivatives.sh --only mcvickers_theatre_1871__theatre_1857_1871.glb,crosbys_opera_house_1871__opera_house_1865_1871.glb,tremont_house_1871__hotel_1850_1871.glb,merchants_insurance_building_1871__office_1870_1871.glb
```
