# T-3864 — Facial hair and eyelid review

Actual published-app images for [PR #2495](https://github.com/kevinrhaas/chicago/pull/2495). **These images review combined checkout `092d1d77`. Dev has since advanced; the normal local gate is running again on integrated tree `73c156b4`. This branch is not yet merged or deployed.**

The [integration preservation proof](qualification/lap-integration.json) confirms that all eight captured renderer modules, the complete photo-library subtree and all non-provenance feature files are byte-identical in the new integration. The obsolete queued QA scopes have been retired; final integration qualification is still pending.

The shared grooming path balances moustache, beard and sideburn placement while retaining small variations. Photographed facial hair uses a reviewed outline, protects the lip, clears the former surrounding scan stain, and keeps the existing hair colour. Fine near ribbons follow the skin; grey hair receives the same sky fill as the skin. Thick eyelid rims close without crossing.

These are native application actors under the application's ordinary light and animation. Camera framing and hidden neighbouring figures isolate the review. No image plane or forced eyelid pose is substituted. Every original PNG was manually reviewed through the labelled sheets, and its SHA256 is recorded in the capture proof.

| Gallery | Images |
| --- | --- |
| [Photographic facial-hair fronts](review-contacts/photo-fronts.png) | 14 |
| [Both profiles](review-contacts/profiles.png) | 10 |
| [Grey, Stirling and clean-shaven controls](review-contacts/controls.png) | 6 |
| [Native open, middle and closed blinks](review-contacts/native-blinks.png) | 9 |
| [Phone and Light views](review-contacts/phone-light.png) | 6 |

[Charles Nelson](app/charles-front-in-app-face.png), [George A. McKinlock](app/mckinlock-front-in-app-face.png), [F. R. Otis](app/otis-front-in-app-face.png), [John J. Glessner](app/john-front-in-app-face.png).

All 1,475 original local native declarations passed on the authored tree across 22 original scopes, and preflight passed. The [full native proof](qualification/complete-native-gate.json) links the retained, hash-verified original logs and timings. The 45 actual-app images cover 20 people with zero page errors, exact source-module/loaded-asset hashes and settled photo queues. Light adds no photographic facial-hair geometry. All 411 library identities, head fits, cameras, source labels and palettes are preserved. Original atlas dimensions and GPU page limits remain intact. [Measurements](qualification/capture-budget-summary.json).

These captures use Chromium SwiftShader; physical-GPU crowd frame rate has not been measured. Skin texture, head geometry and unseen grooming remain approximations. Visible scalp-card patterns at extreme profile are outside this facial-hair change. This review does not claim perfect photographic reconstruction.

Authored source: `970e4aee7afc7cdb755214804f6031cab21eeec0`, tree `a6a5939f6145f772e0c764ce579334d39745bd93`. Combined candidate: `092d1d7706b23009d5e76342d4c7b98e6e2f80ac`, tree `c3d63469ea4a2acb7c59431865df923ab4d0886a`.
