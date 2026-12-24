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
