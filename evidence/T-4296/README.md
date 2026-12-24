# T-4296 (People H10): close-up face tiles — evidence, 2026-12-24

PR [#3251](https://github.com/kevinrhaas/chicago/pull/3251) into dev. Cloud machine, software renderer (SwiftShader), headless Chromium. No run on a real graphics card or a phone in hand.

## What the pictures are

| file | view |
|---|---|
| `t07.png` | 1812 town, 0.7 m from Frederick Peterson (`hi_peterson_frederick_1812`, library face `ref_european_01_01`), before and after |
| `eye.png`, `lip.png` | the same two frames, eyes and mouth enlarged 2x |
| `t15.png` | the same resident at 1.5 m (the ticket's distance) |
| `w15.png` | the whole frame at 1.5 m, after |
| `m07.png` | 0.7 m at 9 AM, the sun behind him (light reversed) |
| `trn.png`, `trn.gif` | walking round him at 0.8 m, five matched angles, before and after |
| `pt.png` | the picture of the visitor's own person (Settings > You), face `pilot_09`, 900 px |
| `p15.png`, `p05.png` | phone, 1.5 m and 0.5 m |

"Before" is the same build with close-ups switched off, so the 256 px page tile shows as on dev. The two frames of a pair are the same instant: people's clock frozen, camera held.

## Settings

- Desktop pictures: viewport 1440x900 at device scale 2, the app's starting sharpness (pixel ratio 1.5), drawing buffer 2160x1350, vertical field 55 degrees: 864 drawn pixels to the metre at 1.5 m, 1,851 at 0.7 m. Full detail tier, limited face cache (one page, one close-up).
- Phone pictures: 390x780, drawing buffer 390x780 (starting sharpness), vertical field 94 degrees, Light tier: 242 px/m at 1.5 m, 727 at 0.5 m.
- `index.html?year=1812`, 3 PM (and 9 AM for `m07.png`), 14 August 1812.

## Readings

- Phone at 1.5 m: no close-up list fetched, no close-up resident, frame unchanged. Phone at 0.5 m: one close-up resident, 1,398,102 bytes, beside the one 5,592,406-byte face page.
- Desktop at 1.5 m and 0.7 m: one close-up resident (`ref_european_01_01.webp`).
- Colour when the close-up arrives: mean of the face region moves by 0.3 of 255 or less in the 0.7 m, 1.5 m and reversed-light pairs; portrait pair within 1 % on every patch measured.
- `python3 tools/photo_face_closeups.py --report`: see the PR's table (411 faces; 405 limited by their source portrait after).

## Limits

- At 1.5 m on this screen the gain is small (864 drawn px/m against 760 tile texels before): `t15.png` shows it honestly. The visible gain is closer than that and on sharper screens.
- Sources hold a median of 1,017 px/m: at High sharpness on a high-density laptop or on 4K, only 10 and 8 of 411 faces hold one source texel per drawn pixel at 1.5 m.
- One resident with a photographed face stands in the 1812 town; the 1904 and 1871 crowds were not walked here.
