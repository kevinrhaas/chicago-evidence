# Human presence review — T-3902, T-3903, T-3904, T-3905

Actual-app review for [Chicago PR #2546](https://github.com/kevinrhaas/chicago/pull/2546). The project owner authorized public publication of this review evidence on 30 November 2026.

These are **fresh captures** made after the execution workspace was replaced. They do not recover or reproduce the bytes of the earlier local review bundle. Original local native receipts, matched hand/scalp comparisons and earlier turn captures were unavailable in the replacement workspace and are not silently reconstructed here.

## Look at the people

The contact images arrange genuine renders of the native 1904 town into labelled grids. They are conveniences for review; the corresponding PNGs and per-frame JSON records are retained.

- [Sarah, desktop Full](expressions/captures/sarah-full-contact.jpg)
- [Dorothy, desktop Full](expressions/captures/dorothy-full-contact.jpg)
- [Sarah, phone Balanced](expressions/captures/sarah-phone-balanced-contact.jpg)
- [Dorothy, phone Balanced](expressions/captures/dorothy-phone-balanced-contact.jpg)
- [Sarah, Light](expressions/captures/sarah-light-contact.jpg)
- [Dorothy, Light](expressions/captures/dorothy-light-contact.jpg)

The 66 expression captures comprise 48 desktop views (two people × three detail levels × eight controls), two fresh-phone default Light views, and 16 phone Balanced views. Controls are neutral, smile, laugh, surprise, mad, scared, sad and indifferent. The fresh-phone run has no stored detail preference and reports touch input, coarse pointer, Light detail, zero expression heads and zero added expression bytes.

The native town, actors, costumes, hats, lighting and background remain in the pictures. Diagnostic scene, routine, life and clip clocks are explicitly held for repeatable review. No generated image stands in for an app render. `expressions/captures/proof.json`, `summary.json` and `artifact-manifest.json` record the observations and hashes; the complete scripts are retained beside them.

## Walking turn review

[Six fresh Full/Light city frames and complete 360-sample trace](turns/SUMMARY.md) show John J. Glessner on a controlled turning route. Both profiles record a 5.625-degree body turn with effectively fixed planted-shoe heading; sampled sole drift is 1.312 mm Full and 1.252 mm Light. All six PNGs were inspected and every recorded bound passes. The Light viewport is phone-sized in a desktop context; actual touch-phone evidence is in the expression packet. Two earlier bounded city-boot attempts produced no frames and remain recorded separately.

## Exact source and practical limits

- Captured source: `76a1da9b48e199c65a2e3d8604a42e5b6b35a53d`, tree `a03a893cc01b21f60f2acc18dc32278c29d8d352`.
- Frozen publication: built 2026-11-30T22:31:24Z. All 52 frozen human/runtime modules match the source; all 50 actually observed runtime modules and 23 observed human GLBs match their frozen bytes.
- Expression capture completed 2026-11-30T23:14:05.904Z. All persisted checks pass; zero page, WebGL and HTTP status errors. Two known narration CORS fetch failures produce four console lines, one per browser context; these are retained in the error ledger.
- Chromium uses SwiftShader software WebGL. These captures do **not** qualify physical-GPU frame time, low-power hardware throughput or final photographic likeness.
- Full expression residency caps at 32 MiB/four heads; Balanced at 16 MiB/two heads; Light adds none. Accounting includes CPU arrays/staging and padded GPU morph textures. Actual costs can admit fewer heads: Sarah Full 19,447,620 bytes, Dorothy Full 17,983,836; Sarah Balanced 13,294,300, Dorothy Balanced 12,376,944. Existing teeth may add one draw when the jaw opens.
- Neutral geometry UUIDs, morph names, weights and pool restoration are checked. Sarah Full neutral return is pixel-identical; Dorothy Full differs at 12 of 1,024,000 raster-edge pixels, maximum channel difference 14/255. No broader pixel-identity claim is made.
- The naturally observed cloth-worker path sent/carried 21 jobs with zero fallback. All 21 replies carried the plain hand report and all 19 shown bodies reported it before native `show()`. The Nelson coachman lod2 report records skin triangles 3201→3000 and lod3 1614→1270. This is a packet/report observation, not independent worker-index readback.

Root visual inspection recognizes the photographic likeness and period presentation. The eyes still look flat beneath the lids and the expression pass does not establish film-quality acting. Eye/lid fit, gaze and blinks remain a subsequent fidelity priority.

## Source qualification

All required checks passed on source head `76a1da9b`: native run [46518148516](https://github.com/kevinrhaas/chicago/actions/runs/46518148516), all eight parts and aggregate (attempt 2); portable-human run [46518148060](https://github.com/kevinrhaas/chicago/actions/runs/46518148060), attempt 2; and moving-frame run [46518148084](https://github.com/kevinrhaas/chicago/actions/runs/46518148084), attempt 1. No override was used.

PR #2546 merged into **DEV** at 2026-12-01T00:26:01Z (30 November, Chicago). Actual merge commit `d2ebc5ce25d8363e17ec773809690f6043651980`, tree `02385179a6b569ff5b37b9e57325b811bd4b0315`, has parents `1e6d6bb71ec562e90815101f2cbde5ae9bca7c63` and the reviewed source `76a1da9b`. The complete 24-file source-to-merge difference preserves concurrent sign-in, console, stream and changelog work; human and driver code, main.js, and human assets/data/tests are byte-equivalent to the captured source.

CI tested provisional merge `8e0372201ae5d4b37b3e0e699f5edad5c3d1c248`, tree `cc727a3ca67424e49c622440d43de6d56815d9ab`. This is recorded separately from both the capture source and the final actual merge. `source-qualification.json` retains all three identities and the final check results.

`check-published.log` is a read-only published/source consistency check on the fresh frozen publication, not a replacement for the native gate. The original prepared bundle's file counts and hashes are intentionally not reused as fresh evidence.

## Live DEV verification

The dedicated [DEV preview deployment](https://github.com/kevinrhaas/chicago-dev/actions/runs/46548094475) passed at 2026-12-01T00:58:45Z. A direct no-cache read at 01:00:17Z verified [the live build](https://dev.chicago.polecat.live/4d/dev/build.json) as `73f9f7477`, one commit after the #2546 merge. That intervening commit adds ground/lawn and Unreal web-slice changes; its human and driver files remain unchanged. The served `humans.js` SHA-256 exactly matches the captured source. `dev-live-verification.json` retains URLs, hashes and metadata. A successful older refresh dispatch had skipped deployment; the dedicated DEV workflow supplied the actual publication.
