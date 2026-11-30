# T-3864 / T-3881 — Facial hair, eyelids and consistent skin

Actual current-candidate app images for [PR #2495](https://github.com/kevinrhaas/chicago/pull/2495). **All 1,480 original local native checks and preflight passed on authored tree `8fab62dee9a333fe470e8e74566fc98e4a6f5414`. All 58 current-candidate app images of 28 people are manually reviewed and budget-verified. Required GitHub CI and the 30 published desktop/phone smoke scopes are pending. This PR is not merged or deployed.**

The shared grooming path balances moustache, beard and sideburn placement while retaining fine strand variation. Photographed facial hair uses one reviewed envelope for its undercoat and near strands, protects lips, clears surrounding scan-shadow stains and keeps its hair colour. Pale strands receive the skin's shared sky fill. Thick eyelids close toward a shared seam within their existing buffers.

Fictional adult skin receives offline, skin-only contrast calibration to moderate broad mottling while protecting eyes, brows, nose, lips and reviewed facial hair. Each colour reference carries its measured skin hue through the native neck, ears and hands and unpictured face margins. Historical monochrome and whole-head likeness paths retain their existing treatment. Arthur retains his seeded fictional reference, not a claimed historical portrait.

These are native actors rendered by the published application with ordinary lighting, materials, gaze and blink animation. Camera framing and hidden neighbouring figures isolate the review. No image planes or forced eyelid morphs replace actors, and no shader or colour overrides are used. Every original PNG is manually reviewed and hashed. Read-only WebGL uniform observations after the actor's native skin draw confirm the body uses its own colour reference.

| Gallery | Images |
| --- | --- |
| [Photographic facial-hair fronts](review-contacts/photo-fronts.png) | 14 |
| [Both profiles](review-contacts/profiles.png) | 10 |
| [Grey, Stirling and clean-shaven controls](review-contacts/controls.png) | 6 |
| [Native open, middle and near-closed blinks](review-contacts/native-blinks.png) | 9 |
| [Phone and Light views](review-contacts/phone-light.png) | 6 |
| [Arthur and varied adults and children](review-contacts/skin-continuity.png) | 13 |

Arthur: [front](app/arthur-front-in-app-face.png), [left](app/arthur-left-in-app-face.png), [right](app/arthur-right-in-app-face.png), [neck/body](app/arthur-neck-in-app-bodice.png), [phone](app/arthur-mobile-in-app-face.png), [Light](app/arthur-light-in-app-face.png).

[Charles Nelson](app/charles-front-in-app-face.png), [George A. McKinlock](app/mckinlock-front-in-app-face.png), [F. R. Otis](app/otis-front-in-app-face.png), [Sarah Grey](app/sarah-front-in-app-face.png), [Dorothy Stirling](app/dorothy-front-in-app-face.png), [Alice May Stirling](app/alice-front-in-app-face.png).

All 1,480 original local declarations passed across 32 original passing scopes on authored tree `8fab62dee9a333fe470e8e74566fc98e4a6f5414`, with required readers/base and the original 600-second limit. The current attempt retains one quiet cloth-timing failure, 539 ms against its original 300 ms threshold, followed by an unchanged passing retry; no assertion or threshold changed. [Full local native proof](qualification/complete-native-gate.json), [retry record](qualification/drape-scheduling-retry.json). The earlier duplicate-note failure remains under `qualification/historical-native-attempts/63d0`; only its exactly already-shipped pending note was removed, with no published changelog change.

The later dev landmark update was integrated through the [documented mechanical lap](qualification/mechanical-dev-lap.json): all 75 feature paths remain byte-for-byte identical, the original derived-file resolver, mandatory scene tail and publisher passed, and the original additional [mechanical preflight](qualification/preflight-mechanical.json) passed. Five unrelated exports were proved payload-identical before retaining upstream bytes: [equivalence proof](qualification/mechanical-serialization-normalization/proof.json). The authored native proof keeps its original tree label; all current-candidate CI is still required before merge. An earlier preflight recorder interruption is [retained](qualification/historical-preflight-attempts/recorder-interrupted/record.json); the unchanged independently rerun authored preflight is the qualified result.

The actual combined candidate passes the original publisher and published-file match check. All 58 app frames have zero recorded page errors, exact hashes for all eight captured renderer modules and every loaded photo asset, settled queues within original page limits, and directly observed native skin uniforms. Light adds no photographic facial-hair geometry. All 411 source images, head fits, ages, cameras, eye/hair palettes and seeded selection anchors are preserved. Skin RGB calibration is intentional. Original atlas dimensions, residency limits and geometry budgets remain intact. The colour correction adds one vec4 uniform, with no new texture, sampler, geometry or draw. [App measurements](qualification/capture-budget-summary.json), [skin preservation audit](qualification/skin-continuity-audit.json), [manual observations](qualification/manual-app-review.json).

The [superseded Q3 baseline](https://github.com/kevinrhaas/chicago-evidence/tree/dacb569/evidence/photo-facial-hair-T-3864) retains its failed/incomplete additional local desktop stage 13 attempt at the unchanged 600-second cap. No earlier candidate result qualifies this checkout. Required current-candidate CI qualification is still pending.

Captures use Chromium SwiftShader. Physical-GPU crowd frame rate is not measured. Skin texture, unseen head geometry and grooming remain approximations; existing scalp-card patterns remain visible in extreme profile. No perfect photographic reconstruction is claimed. The [earlier superseded baseline and original quiet cloth retry](https://github.com/kevinrhaas/chicago-evidence/tree/bea5b89/evidence/photo-facial-hair-T-3864) remain in evidence history; the separate Arthur diagnostic images are not current-candidate qualification.

Authored source: `4d6e5dfd3914e6159343c3fbeb43629c29d77ab5`, tree `8fab62dee9a333fe470e8e74566fc98e4a6f5414`. Mechanical source head: `c4c963edbfb1c126e8eddeb8556538ae6c04bff7`, tree `49469d5413525b89a10dfc6a6e3c51b1f6e0dff7`. Actual combined candidate: `376529edd7e3bfee683b587cdfcfffaa3ac1cc9c`, tree `49469d5413525b89a10dfc6a6e3c51b1f6e0dff7`, including dev `bf538fe4c2f1bf86c32f548f63866662bcb4d69d`. Current GitHub CI status is recorded without claiming completion in [the metadata snapshot](qualification/final-workflow-jobs.json).
