# Photographic people: skin, moustaches, fitted eyelids and photo intake

Charles Nelson and George A. McKinlock showed disconnected dark marks around the mouth in the owner's cloud screenshots. The corrected atlas separates reviewed facial hair from scan shadows, restores neighbouring skin from the existing calibration, and keeps the moustache attached to the mouth. Blink targets and their normals now fit the varied head after its eye pivots are fitted. Sarah Grey's moving lids are rebaked from her original approved reference.

This gallery records the actual published application on source tree `b7e764d3097d0acbcf4da0955e254033173aa534`, based on `72b4389d0d7dbea80a69cbd7c884408a8d70276e`. Each app PNG has a JSON receipt containing the exact person/year, camera, LOD, native blink amount, loaded renderer and texture hashes, and browser errors. The images use Chromium SwiftShader; they do not measure physical-GPU frame rates. Only the camera is framed for review and unrelated figures hidden. The application supplies the models, materials, lighting, gaze and blink animation.

**Release qualification is in progress.** Passing native partitions are retained under `qualification/`; this page will be completed with the full native certificate, preflight, PR checks and desktop/mobile published smoke results before merge.

## Shortall profile refinement after the first gallery

The current corrected candidate is `a999ab294641902c3ed201fe39af0070561ca30e`, based on current dev `948008ab13a1c8735546cd99bb4ef30951f75532`. The initial 43 app images below retain their original `b7e764` receipts. Their profile review found Shortall's long moustache tail was incompletely outlined, while a broad whisker-preservation flag retained the surrounding cheek shadow. The full photographed moustache tail is now traced, and surrounding cheek illumination is restored as skin. The original source, head fit, age and palette remain intact.

The comparison below uses the source studio renderer. All 1,470 original native checks passed on the corrected immutable candidate in 19 original scopes, with the original 600-second cap, required readers/base and assertions preserved. [Complete local proof](qualification/complete-native-gate.json). The exact source is published as commits `c617edb120541a6b5cb89fc54e04b0f27efce5da` and `34ecac298732193276f80542f539ae0359186059`. Preflight and combined release qualification are still in progress. The final 43 app images will be recaptured on the actual combined release checkout during remote release qualification. The earlier partial native results do not qualify the corrected tree.

| Earlier studio profile | Corrected studio profile |
| --- | --- |
| ![Shortall earlier profile](diagnostic-shortall-refinement/shortall-current-left.png) | ![Shortall corrected profile](diagnostic-shortall-refinement/shortall-contour-left.png) |

[Contour reviewed against the unchanged original portrait](diagnostic-shortall-refinement/shortall-contour-source.png).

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

The full Dorothy six-view sheet import reproduced the approved tracked outputs and exact fitted-head file. [Execution receipt](intake/intake-exact-final.json), [raw log](intake/intake-exact-final.log), [final-tree compatibility proof](intake/intake-final-compatibility.json). The full execution used an earlier candidate; the importer and all 16 listed source/head/output paths are byte-identical in the final tree. The final source is separately qualified by the complete native gate. Six-view importer validation and facial-hair regressions are included in that gate.

## What is and is not mapped

[Coverage inventory](intake/coverage.json) distinguishes a historical person's own portrait, owner-selected models, labelled stand-ins, missing mappings, source dates, rights and uncertain ages. Generic photographic library choices across all four years do not imply individual historical likenesses.

| Scene | Compiled people | Historical portraits | Owner references | Stand-ins | Missing personal mapping |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1812 | 804 | 0 | 0 | 0 | 804 |
| 1835 | 2,834 | 0 | 0 | 0 | 2,834 |
| 1871 | 3,564 | 0 | 0 | 0 | 3,564 |
| 1904 | 427 | 20 | 4 | 5 | 398 |

Of the 29 mapped 1904 records, 28 are active. Shabbona and Alexander Robinson are explicit unmapped research candidates with later-life source/age/use limitations; they have not silently been applied to the earlier scenes. McKinlock and Henry Walker have no attested canonical scene age, so the audit flags the difference between the reference estimate and seeded runtime age rather than inventing a birth date.
