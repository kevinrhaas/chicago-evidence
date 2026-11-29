# Photographic people: skin, moustaches, fitted eyelids and photo intake

**Live on [dev](https://dev.chicago.polecat.live/4d/dev/).** [PR #2478](https://github.com/kevinrhaas/chicago/pull/2478) merged as `3131d668a96eec1f62a439ebef55572cb2214b41`. Its entire tree exactly matches the qualified combined checkout. Live build `675de6cb454993f23b112a516debf8897a8f933f` adds only the automatic changelog fold. All 23 checked live code/image/person-binding files match, and three fresh images were captured from the actual dev URL with no page/shader errors. Both tickets are Done.

| Charles on live dev | McKinlock on live dev | Sarah on live dev |
| --- | --- | --- |
| ![Charles on live dev](dev/charles-in-app-face.png) | ![McKinlock on live dev](dev/mckinlock-in-app-face.png) | ![Sarah on live dev](dev/sarah-in-app-face.png) |

[Live HTTP and ancestry proof](qualification/merged-dev-verification.json), [live-app image/code/texture proof](qualification/merged-dev-app-proof.json), [exact merge and changelog comparison](qualification/live-source-comparison.json), [separate dev-preview deployment](qualification/dev-preview-deployment.json). The existing coarse eyelid folds remain visible in the close-up QA gallery below; this release does not claim a perfect photographic scan.

Charles Nelson and George A. McKinlock showed disconnected dark marks around the mouth in the owner's cloud screenshots. The corrected atlas separates reviewed facial hair from scan shadows, restores neighbouring skin from the existing calibration, and keeps the moustache attached to the mouth. Blink targets and their normals now fit the varied head after its eye pivots are fitted. Sarah Grey's moving lids are rebaked from her original approved reference.

This gallery contains **43 fresh actual-app images of ten people** on GitHub's combined PR checkout `7dd5ceb27db9ad703bee6d4238b0cc779679a922`, tree `c39d6a7e6dd534ba47b7cbfd586250fcd988f7a2`. [PR #2478](https://github.com/kevinrhaas/chicago/pull/2478) targets dev. Every PNG has its own person/year, camera, LOD, native blink, loaded-code/texture hashes and browser-error receipt. All 43 image hashes were manually reviewed. All eight face/crowd modules and 12 loaded photographic images match the checkout; every observed photo-page allocation stayed within its original limit. [Capture and budget proof](qualification/capture-budget-summary.json), [manual review](qualification/manual-app-review.json).

The images use Chromium SwiftShader. They do not measure physical-GPU frame rates. Only the camera is framed for review and unrelated figures hidden; the application supplies the models, materials, lighting, gaze and blink animation. Source grain, coarse hair cards and angular eyelid folds remain visible. These are improved texture reconstructions using the existing head geometry, not perfect photographic scans.

**Release qualification passed.** All 1,470 original authored-source local checks passed within the unchanged 600-second partition limits, and preflight passed. All 1,472 original declarations on the actual combined checkout passed all eight native CI parts and the aggregate gate. All 30 published desktop/mobile scopes passed with zero page errors. The portable-human producer reproduced all eight canonical files byte for byte; all 288 assets opened at both viewports and the actor checks passed. Moving-frame ceilings and all 32 upload-release checks passed. Five optional workflows/jobs were skipped as designed. No assertion, partition or workflow cap was changed. PR #2478 is merged to dev, and live deployment verification passed.

[Complete combined release proof](qualification/release-ci-qualification.json), [all 30 browser scopes](qualification/published-smoke-qualification.json), [full CI metadata](qualification/final-workflow-jobs.json). Raw logs and their byte/hash receipts are in `qualification/remote-job-logs/`.

[Complete local proof](qualification/complete-native-gate.json), [preflight](qualification/preflight-final.json), [combined native aggregate](qualification/native-ci-aggregate.json), [original combined gate declarations](qualification/release-step-catalog.json), [source/checkout binding](qualification/release-test-merge.json).

The authored source is tree `a999ab294641902c3ed201fe39af0070561ca30e`, commits `c617edb120541a6b5cb89fc54e04b0f27efce5da` and `34ecac298732193276f80542f539ae0359186059`. The operational dev integration is `933c35f1cd79093557e92f41f606a4d6ebd10064`. The combined checkout also includes the later fire-clock change; [assessment](qualification/late-upstream-assessment.json) verifies all 34 nonshared authored paths and all eight face/crowd modules remain exact. Local authored-source proof is kept separate from combined-build CI proof.

Shortall's complete photographed moustache tail is traced and its surrounding cheek restored as skin. The earlier broad whisker preservation retained an unwanted cheek shadow. The final app profiles below include the correction; [source-studio diagnostic comparison](diagnostic-shortall-refinement/shortall-contour-source.png) remains available separately. Original portraits, canonical head fits, ages and palettes are preserved.

## Before and after in the application

Charles's historical face is a labelled Kalén coachman stand-in, not a discovered photograph of Charles himself. Original photographs, fitted head parameters and identities are preserved. Floating curl ends unsupported by the head surface are simplified at their contact with the face.

| Earlier application | Corrected application |
| --- | --- |
| ![Charles before](before/charles-front-in-app-face.png) | ![Charles after](app/charles-front-in-app-face.png) |

McKinlock's corrected front and both profiles:

![McKinlock in the application](app/mckinlock-front-in-app-face.png)

| Left profile | Right profile |
| --- | --- |
| ![McKinlock left](app/mckinlock-left-in-app-face.png) | ![McKinlock right](app/mckinlock-right-in-app-face.png) |

## App review gallery

| Person | Front | Left profile | Right profile | Mobile / Light |
| --- | --- | --- | --- | --- |
| Charles Nelson | [Front](app/charles-front-in-app-face.png) | [Left](app/charles-left-in-app-face.png) | [Right](app/charles-right-in-app-face.png) | [390×780](app/charles-mobile-in-app-face.png), [Light](app/charles-light-in-app-face.png) |
| George A. McKinlock | [Front](app/mckinlock-front-in-app-face.png) | [Left](app/mckinlock-left-in-app-face.png) | [Right](app/mckinlock-right-in-app-face.png) | [390×780](app/mckinlock-mobile-in-app-face.png), [Light](app/mckinlock-light-in-app-face.png) |
| Elbridge G. Keith | [Front](app/keith-front-in-app-face.png) | [Left](app/keith-left-in-app-face.png) | [Right](app/keith-right-in-app-face.png) | — |
| John G. Shortall | [Front](app/shortall-front-in-app-face.png) | [Left](app/shortall-left-in-app-face.png) | [Right](app/shortall-right-in-app-face.png) | — |
| Dorothy Sterling | [Front](app/dorothy-front-in-app-face.png) | [Left](app/dorothy-left-in-app-face.png) | [Right](app/dorothy-right-in-app-face.png) | — |
| Alice M. Sterling | [Front](app/alice-front-in-app-face.png) | [Left](app/alice-left-in-app-face.png) | [Right](app/alice-right-in-app-face.png) | — |
| Sarah Grey | [Front](app/sarah-front-in-app-face.png) | [Left](app/sarah-left-in-app-face.png) | [Right](app/sarah-right-in-app-face.png) | — |
| William Grey | [Front](app/william-front-in-app-face.png) | [Left](app/william-left-in-app-face.png) | [Right](app/william-right-in-app-face.png) | — |
| John J. Glessner | [Front](app/john-front-in-app-face.png) | [Left](app/john-left-in-app-face.png) | [Right](app/john-right-in-app-face.png) | — |
| Frances M. Glessner | [Front](app/frances-front-in-app-face.png) | [Left](app/frances-left-in-app-face.png) | [Right](app/frances-right-in-app-face.png) | — |

Native blinks, selected while the app runs its normal animation:

| Person | Open | Intermediate | Near closed |
| --- | --- | --- | --- |
| Dorothy | [Open](app/dorothy-open-in-app-eyes.png) | [Intermediate](app/dorothy-mid-in-app-eyes.png) | [Near closed](app/dorothy-closed-in-app-eyes.png) |
| Alice | [Open](app/alice-open-in-app-eyes.png) | [Intermediate](app/alice-mid-in-app-eyes.png) | [Near closed](app/alice-closed-in-app-eyes.png) |
| Sarah | [Open](app/sarah-open-in-app-eyes.png) | [Intermediate](app/sarah-mid-in-app-eyes.png) | [Near closed](app/sarah-closed-in-app-eyes.png) |

The near-closed captures select native blink weights from 0.94 to 1.0. Earlier baseline captures used 0.97 to 1.0; they are not identical animation phases. There is one moving eye per socket, and the moving lid texture contains skin. Coarse angular folds remain visible in the existing eyelid topology at this magnification. These images are evidence of that limitation, not a claim of a perfect photographic reconstruction.

## Preservation and budgets

[Preservation proof](appearance-preservation.json) checks all 411 catalogue identities, ages, original photo hashes and fitted head values, and all 483 generic adult/child image files. All 384 generic face identities and their images remain unchanged. Historical atlases retain their dimensions and residency limits. Light without blink slots allocates no blink targets. Existing private blink targets are reused; checked Full fixtures otherwise copy at most about 0.33 MiB of CPU target data, with the same GPU morph texture dimensions and draw allocation.

The focused surface-normal checks use independently recomputed closed-mesh normals; checked mean error is below 2° and p95 below 5°. Fitted native fixtures with an eye opening enlarged by 3 mm close within 0.25 mm. Initialization timings include test readers and are not crowd frame rates. Hardware-GPU performance measurements are reported separately in [T-3857 / PR #2475](https://github.com/kevinrhaas/chicago/pull/2475); this face gallery makes no new hardware frame-rate claim.

Keith's dense source moustache hides the mouth. Its texture-only mouth registration uses a monotone vertical map fixed at the nose and chin, retaining the original canonical head fit. [Registration proof](keith-texture-registration.json) records positive local slopes; this avoids the earlier folded or duplicated mouth.

## One command and one page

From `chicago/4d`, run:

```sh
python3 tools/photo_people.py
```

Open the generated `work/photo-people/index.html`. It inventories exact person/year bindings and prepares the existing import command for six separate files or a six-view sheet. The page prepares a validation command; it does not upload or apply a face from the browser. [Page copy](intake/index.html), [desktop view](intake/review-1280.png), [mobile view](intake/review-390.png), [browser proof](intake/page-browser-proof.json).

The six filenames are `front.jpg`, `left-45.jpg`, `left-90.jpg`, `right-45.jpg`, `right-90.jpg`, and `rear.jpg`. Keep lighting, camera height, distance and expression consistent; include ears, jaw and upper neck. Generated unseen angles must be labelled reconstruction. Period clothing/background references remain separate from the source identity photograph.

The full Dorothy six-view sheet import reproduced the approved tracked outputs and exact fitted-head file. [Execution receipt](intake/intake-exact-final.json), [raw log](intake/intake-exact-final.log), [authored-tree compatibility](intake/intake-final-compatibility.json), [all 16 paths reverified on the combined checkout](intake/intake-combined-compatibility.json). The full execution used an earlier candidate; the importer and all 16 listed source/head/output paths are byte-identical in the final tree. The final source is separately qualified by the complete native gate. Six-view importer validation and facial-hair regressions are included in that gate.

## What is and is not mapped

[Coverage inventory](intake/coverage.json) distinguishes a historical person's own portrait, owner-selected models, labelled stand-ins, missing mappings, source dates, rights and uncertain ages. Generic photographic library choices across all four years do not imply individual historical likenesses.

| Scene | Compiled people | Historical portraits | Owner references | Stand-ins | Missing personal mapping |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1812 | 804 | 0 | 0 | 0 | 804 |
| 1835 | 2,834 | 0 | 0 | 0 | 2,834 |
| 1871 | 3,564 | 0 | 0 | 0 | 3,564 |
| 1904 | 427 | 20 | 4 | 5 | 398 |

Of the 29 mapped 1904 records, 28 are active. Shabbona and Alexander Robinson are explicit unmapped research candidates with later-life source/age/use limitations; they have not silently been applied to the earlier scenes. McKinlock and Henry Walker have no attested canonical scene age, so the audit flags the difference between the reference estimate and seeded runtime age rather than inventing a birth date.
