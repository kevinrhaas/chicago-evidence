# T-3864 — Facial hair and eyelid review

Actual current-build app images for [PR #2495](https://github.com/kevinrhaas/chicago/pull/2495). **All 1,475 original local native checks and preflight passed on authored tree `73c156b4b66c1f71e86dbd503558e9439ed83155`. All 45 current-candidate app images have been manually reviewed and budget-verified. Required GitHub CI and 30 published desktop/phone smoke scopes are still pending. This PR is not merged or deployed.**

The shared grooming path balances coarse moustache, beard and sideburn placement while retaining small strand variations. Photographed facial hair uses one reviewed envelope for its undercoat and near strands, protects the lips, clears surrounding scan-shadow stains and keeps the existing hair colour. Pale strands receive the skin's shared sky fill. Thick eyelid rims close toward a shared seam while retaining existing resting geometry and buffers.

These are native actors rendered by the published application with ordinary lighting, materials, gaze and blink animation. Camera framing and hidden neighbouring figures isolate the review; no image planes or forced eyelid morphs replace the actors. Every original PNG is manually reviewed and hashed.

| Gallery | Images |
| --- | --- |
| [Photographic facial-hair fronts](review-contacts/photo-fronts.png) | 14 |
| [Both profiles](review-contacts/profiles.png) | 10 |
| [Grey, Stirling and clean-shaven controls](review-contacts/controls.png) | 6 |
| [Native open, middle and near-closed blinks](review-contacts/native-blinks.png) | 9 |
| [Phone and Light views](review-contacts/phone-light.png) | 6 |

[Charles Nelson](app/charles-front-in-app-face.png), [George A. McKinlock](app/mckinlock-front-in-app-face.png), [F. R. Otis](app/otis-front-in-app-face.png), [John J. Glessner](app/john-front-in-app-face.png).

All 1,475 original local native declarations passed across 22 original scopes with required readers/base and the original 600-second scope limit. The initial cloth timing attempt and its exact original receipt are retained; the unchanged 300 ms assertion passed on an unchanged quiet retry of its complete 49-check scope. [Full native proof](qualification/complete-native-gate.json), [retry history](qualification/drape-scheduling-retry.json).

The actual combined candidate reproduces canonical data and passes the original publisher and published-file match check. The 45 current-Q app images cover 20 people with zero page errors, exact hashes for all eight captured renderer modules and all loaded photo assets, and settled photo queues within the original page limits. Light adds no photographic facial-hair geometry. All 411 library identities, head fits, cameras, source labels and skin/hair palettes are preserved. Original atlas dimensions and GPU page limits remain intact. [Actual app measurements](qualification/capture-budget-summary.json), [manual observations](qualification/manual-app-review.json).

Captures use Chromium SwiftShader. Physical-GPU crowd frame rate is not measured. Skin texture, head geometry and reconstructed grooming remain approximations; existing scalp-card patterns remain visible in extreme profile. No perfect photographic reconstruction is claimed.

Authored source: `87abd602aafaf84c834b1bb577f7e1dbfac72cc2`, tree `73c156b4b66c1f71e86dbd503558e9439ed83155`. Actual combined candidate: `7ddeb0fd3c5095c0c3ecaf67bdefc59bc9f39ceb`, tree `44b5e5709a6d2717884c9fd927cb44988f34eee5`, including dev `79c238dca750617a1d262f6354346f6c4f2f165d`.
