# Photo-template application evidence — T-3931, T-3932, T-3933

This staging snapshot contains 27 completed actual-app PNG captures and 11 frames
from an interrupted attempt. It is **not complete release qualification**: the
original full native gate is still in progress; renderer smoke, required PR CI,
DEV merge and live deployment remain unqualified here. No new browser, publisher,
test, gate or producer was run to package these existing records.

`source-qualification.json` records the candidate trees and pending work.
`manifest.json` lists every other included file with byte count and SHA-256.
Original packet manifests and raw receipts are copied without changes.

- `actual-app/qa/output-r2`: 22 actual screenshots on uncommitted tree
  `12c00a7b4b0d35cfc16c2492eee1386a958a3102`. Native file input, refusal,
  preview/Use, Full/Balanced/Light, IndexedDB reload/Remove and desktop town
  Create/Restore are recorded. Phone totals were **8→12→11**; the raw
  `oneIntentionalExtra` and `extraRetired` failures remain false. The sampled extra
  retired, but three arrival identities were not saved. Do not treat R2 as all green.
- `actual-app/qa/output-r3-phone`: five fresh actual screenshots on final candidate
  tree `d645eba46bbd970369707d104c8749ab7e1c6b43`. Complete phone censuses show
  **8→9→8**, one owned extra, unchanged originals, exactly-once lease release,
  owned resource retirement and no other imported appearance. All 23 town checks
  pass. No background arrivals occurred, so canonical arrival matching was not
  exercised and R2's missing IDs remain unknown.
- `actual-app/qa/attempt1-interrupted`: 11 genuine frames and the environmental
  interruption/failed inspector records. This attempt proves no completed reload,
  Remove, phone or town lifecycle. It is not an application-failure claim or a pass.
- `actual-app/layout-after`: real DOM/CSS bounds records and explicitly labelled
  stand-in UI screenshots. They are **not actual actor rendering**. R3 opened the
  Face tab while retaining the Body portrait frame; a post-CSS actual phone Face
  close-up is missing. The prepared R4 Face-frame follow-up is pending and excluded.
- `producer/library-rebuild`: the genuine pilot (320), children (64) and historical
  (27) rebuild command logs, baselines, input snapshots and invariance report.
  Images, meshes, entire face records and runtime draw fields are unchanged;
  generator lineage metadata was legitimately refreshed. These are preserved
  producer records, not rebuilds performed by this packaging step.

The exact R2-to-final tree comparison is in `source/`. Eleven files differ: eight
generated lineage JSONs, the phone creator CSS fix and two test files. Fifty-eight
shared runtime JS modules were independently SHA-256 checked in both Git trees and
match the R3 publication records. The earlier R2 captures do not prove the later CSS.
R2's 1812/1835/1871 portraits use the native portrait renderer inside a 1904 host;
they are not separate town boots.

The review held scene/routine clocks and skipped null-target screen draws from
renderer exposure before ready. Offscreen portraits and explicit native world
draws stayed native. This is bounded appearance, application and lifetime evidence,
not hardware frame-rate acceptance or proof of photographic anatomical perfection.
Known external narration CORS failures remain in the records; completed captures
record no page/WebGL/local-asset errors. Town UI overlays partly cover waist/arm.

No original photos or `.chicagoface.json` package bytes are included. Package IDs,
source hashes, provenance and fit metadata remain in raw receipts. Contact sheets
are derived views and are not extra captures. Existing human-presence evidence for
old PR #2546 is separate and untouched. `publication-plan.json` names the remaining
qualification and publication work; this folder has not been published.
