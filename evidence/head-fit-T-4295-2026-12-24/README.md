# T-4295 (People H09) — head fit pass, 2026-12-24

Branch `claude/project-thread-jo9qjr` of kevinrhaas/chicago, off dev 11838e15d.

## What was found
`data/humans/studies/head_fit_views_h09.json` had 3 of 29 fitted heads within 3 % of head width in
front. Reading every portrait's marks at 2x zoom beside MediaPipe Face Landmarker
(`mediapipe_reread.py`, face_landmarker.task float16 v1) showed the big misses were not the shape:

- **Eugene S. Pike**: the nose-tip, subnasale, stomion and menton marks sat one feature low (the
  menton on his collar). The fit had bent his face to them (mouth_height -0.35, chin_height +0.27).
- **Daniel B. Shipman**: the menton sat on the right of the jaw, about 2 cm off the chin's midline.
- **15 marks on 13 portraits sit on facial hair**: the stomion under a moustache (12) and the menton
  under a full beard (Otis, Buckingham). They are estimates of landmarks the picture does not show.

## What changed
- Pike's four marks and Shipman's menton re-read (MediaPipe's points, which the zoomed picture agrees
  with), old values kept under the record's `reread`; both refitted with tools/fit_portrait_face.py.
- The 15 facial-hair marks carry `hidden_by`; the study reports their miss but no longer holds them
  to the 3 % bar (`within_3pct: null` when a feature has only hidden marks).
- Chain re-run: human_variation_kit.py (persons table only), historical_photo_faces.py --all,
  photo_face_runtime.mjs, street_faces.mjs --write, portrait_still.mjs for the two cards.

Result: Pike mouth 14.2 % -> 2.4 %, chin 6.6 % -> 2.7 %, card "within about 9 mm" -> 6 mm;
Shipman chin 12.8 % -> 2.9 %, card 9 mm -> 7 mm. Front heads within 3 %: 3 -> 5 of 29, 14 features
not measurable (hidden).

## Pictures
- `card-stills-before-after.jpg` — portrait, dev fit and new fit, both stills rendered now by
  tools/portrait_still.mjs with the same renderer (the matched comparison).
- `*-desktop-ba.jpg`, `*-phone-ba.jpg` — the person card in the app (1280x800, 390x780 at 2x),
  SwiftShader, 1904, 10:30. Dev's committed card stills were rendered before the recent skin and hair
  work, so the in-app "before" differs by more than the refit; use the still comparison for the fit.
- `fits-overlay-*.jpg` — every portrait with reader marks (yellow), fitted landmarks (red).
- `lower-face-marks-vs-mediapipe.jpg` — reader marks (circles, sigma) and MediaPipe (magenta squares).

## Limits
Front views only (25 of 29 heads have no profile). Remaining misses are mostly nose (nasion and
subnasale, 3-6 %) and a few chins on clean-shaven faces (Frances Glessner 7.2 %, Shortall 10.4 %,
Clark 7.4 %, Kimball 6.1 %) where the reader and MediaPipe disagree with each other; not re-read.
No profile pictures were added; ear and cheek volume not changed.
