# T-4292 (People H06) evidence, 2026-12-24

- `c1.png` / `c2.png` (desktop / phone width): sharp face pages uploaded again over three minutes on the
  modelled 1871 fire route (220 people in an 80 x 12 m street, 75 deg view, 3 % of heads missed a frame,
  a page arriving six frames after it is asked for), three walks, dev's `photo-face-pages.js` vs this PR.
  Data `data/before.json`, `data/after.json`; `data/series.mjs` is `tools/test_photo_face_crowd.mjs`'s walk
  with a per-second series; `data/chart.py` draws it.
- `d.png` desktop (1280x800, Full + Ultra, so the capable four-page cache) and `p.png` phone (390x780, touch):
  the 1871 fire route at Clark and Washington, 1:30 am, SwiftShader, after the change. `data/route.mjs`
  ran them; `data/*-after.json` holds `api.photoFaces()`. The phone reports `capable: false, pageLimit: 1`
  (5.6 MB): it stays on one page.

Limits: SwiftShader drew the desktop fire route at 14 frames a minute, so no face came within 6 m during
the run and the in-browser upload counts are 0 for both; the churn and its fix are measured in the Node
model only. The stills show no visible difference (a cache change is seen in motion). A Mac run of
`api.photoFaces()` on the fire route is the real-device check.

## Fade between a face's pictures (2026-12-25)

- `f.png`: the character-creator portrait figure on the strong-computer path (Full + Ultra, so
  `CHI_FACE_BLEND` is compiled in), drawn while its face fades from the crowd sheet to the sharp page.
  To catch frames in SwiftShader the fade was slowed from 0.25 s to 12 s and the portrait's still
  switch removed, by route-swapped copies of `photo-face-pages.js` and `person-portrait.js`
  (`data/fade.mjs`); the shipped files are unchanged. The fade was replayed after the first paint
  from the saved state. Frames in `data/fade/`.
- `pd.png`: the same portrait with the shipped files: the still shows the sharp face outright.
  `data/portrait.mjs` also counted 3 programs with `CHI_FACE_BLEND` and no shader errors.
