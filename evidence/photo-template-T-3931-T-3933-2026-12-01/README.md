# Photo-template application evidence — T-3931, T-3932, T-3933

This review packet preserves 33 completed-attempt actual PNG captures, 11 frames
from an interrupted attempt, and two labelled layout stand-ins. Counts describe
capture files, not all-green outcomes. **This is a review packet while validation
runs. Product PR, merge and live release qualification remain pending.**

The coordinator has authorized publishing this review packet to
`kevinrhaas/chicago-evidence`. Its remote publication is established by the
coordinator's separate push receipt; this preparation snapshot asserts no remote
publication result. Publishing review evidence does not qualify the product release.

Candidate tree **B** is `70e176790a14a444c061dad7c6b3d8fc48d23cf0`. The user-approved
temporary CI checkpoint **C**, `d170ca113531c9a9fba20673ddee185f420bfa2f`, has exactly
that tree and parent base `9c52e519ae3605aaf9ed625ee455783d9ce59992`. It exposes B
to the original workflows; **the temporary validation branch must never be merged**.
Product commits/PR, final shipping tree, required PR CI and DEV merge remain pending.

`validation/` preserves the checkpoint/dispatch records and selected-versus-superseded
manifest. One complete-original-native workflow (all8 parts plus aggregate) and ten
original renderer stage-range jobs are selected on C/B. The renderer plan covers
all15 stages in both viewports, through1–4/5–8/9–12/13/14–15 partitions; this is not
a same-process endurance claim. Complete native qualification awaits its owner;
all selected smoke partitions must qualify before the planned coverage passes.

Eight original smoke runs were cancelled **before execution** and replaced with
the same checkpoint/inputs to prioritize the two retained stage13 jobs. Their raw
scheduling audit and replacement mapping are preserved. None is counted as a pass.
`temporary-ci-dispatches.json` saying `complete:true` means the dispatch submissions
completed, **not** that validation passed. Observed queued/running/completed status
is timestamped; selected means a chosen receipt, not necessarily a running job.

`integration/upstream-9d65-compatibility/` records the latest reviewed DEV advance:
four commits/35 files from9c52 to9d65. Only `main.js` overlaps the feature: incoming
audio wake callbacks near1975 are disjoint from four photo-flow regions. No concrete
photo-flow defect was found by the narrow source review. **Incoming DEV main.js is
different from B**: no blanket byte-equivalence or final merge qualification is
claimed. Root must preserve it and qualify the actual product merge with fresh
required PR CI. This evidence append performed no source/index/ref change, fetch,
browser, test, gate, dispatch, cancellation or publication.

Capture provenance is separate: R2/interrupted attempt use `12c00a7b…`; R3 and R4
use **`d645eba46bbd970369707d104c8749ab7e1c6b43`**. Incoming DEV changed runtime
behavior, including own-scene variation loading and skirt/tool clearance. The
earlier 58-JS R2→R3 equivalence is historical and does not establish runtime
equivalence to candidate B. R5 now separately qualifies its exact candidate-B
phone path: 58 source/published modules match, 54 served modules were observed
and match. Of the 58, 52 are unchanged from d645 and six changed upstream
(human-days, human-skirt, human-tasks, human-wear, humans, main). No blanket old
runtime equivalence is claimed.

- R2: 22 genuine captures. File import/refusal/Preview/Use, Full/Balanced/Light,
  IndexedDB reload/Remove and desktop town Create/Restore are recorded. Phone totals
  **8→12→11** produced two raw failures (`oneIntentionalExtra`, `extraRetired`).
  Three arrival IDs were not captured. These failures and missing identities remain.
- R3: five fresh phone captures, complete **8→9→8** census, all 23 town checks
  true, one owned extra retired, originals unchanged, lease released once. No
  background arrivals occurred; canonical arrival matching was not exercised.
  This run does not reconstruct R2's missing IDs. Creator screenshots retained Body framing.
- R4: **SCOPED Face-frame crop PASS for stock and Sarah**, three actual PNG
  captures but only **two distinct hashes**. Stock/Sarah mouth, chin and neck fit
  above the controls. Raw automation exited **1** with two preserved helper failures:
  `phoneRetired` (cached empty file list meant no UI Remove was attempted) and
  `stylesObserved` (an unopened dynamic Town stylesheet was wrongly expected).
  Relevant creator CSS matched. `phone-stock-face-frame-after-remove.png` is
  inaccurately named: **it still shows Sarah**, byte-identical to the Sarah frame.
  R4 proves no restored-stock state, UI Remove or cleanup. No raw check was changed.
- R5: **PASS, all 14 checks / actual exit 0**, on candidate B. Three genuine,
  distinct native Face-frame PNGs show stock before import, Sarah after real file
  input/UI Use, and restored stock after actual selected-row UI Remove. Root
  visually reviewed Sarah and restored stock. Choice/template and the local vault
  ID clear; 15/15 private geometries retire; active URLs, sheets, parts and loading
  return to zero. Owner/browser/server closure is preserved. Phone Light loads
  192×256 and 256×205 fitted maps; no page/WebGL/local-asset errors were recorded.
  Known external narration CORS remains separate. The publication-frozen receipt
  is **native part1/16 only**, not a whole gate pass. Build metadata names committed
  9c52; independent module hashes identify staged candidate70e176. R5 closes its
  fresh phone Face/UI cleanup gaps without rewriting R2/R4 failures or recovering
  the three missing R2 arrival IDs. Older Full/Balanced, period, reload and Town
  evidence remains on its original trees.
- Interrupted attempt: 11 genuine frames plus environmental-interruption and
  failed-inspector records. No successful reload/Remove/phone/town lifecycle is claimed.
- Layout stand-ins are real DOM/CSS layout records, **not actual actor rendering**.

`integration/` retains the narrow Movement source review, before/apply/frozen
snapshots, raw failed stash-apply log, and original rederivation log/exit **143**.
The broad 209-step rederivation did not complete and was not a validation gate.
Only the two conflicting outputs were regenerated by their owning commands
(`compile_liberties.py`, `compile_source_use.py`). The complete original native
gate must verify remaining downstream outputs; packaging ran no generator or test.
`source/candidate-b-file-hashes.json` pins all 43 staged feature files.

`producer/library-rebuild/` preserves genuine pilot (320), children (64) and
historical (27) rebuild logs/baselines/snapshots: images, meshes, face records and
runtime draw fields were invariant while lineage metadata refreshed. This is the
earlier rebuild, **not a second rebake after base refresh**. Producer reports all
133 pinned dependencies unchanged upstream. A narrowly scoped identical-replica
export fix has 15 meaningful tests and a no-in-tree-write measurement; its separate
follow-up records qualify that change without claiming full-gate acceptance.
The 15-test log is a verbatim recovery of tool output, not a contemporaneous tee or
a rerun; its original timestamp is unavailable. The existing writer log embeds no
source hash, timestamp or exit code. The producer receipt preserves these limits.

All raw packet manifests and receipts remain byte-preserved. Earlier top-level
metadata is retained under `qualification-history/`; `manifest.json` inventories
the current exact file set. `source-qualification.json` and `publication-plan.json`
state pending work. Capture clocks/screen draws were diagnostically controlled;
offscreen portraits and explicit town draws stayed native. This is appearance,
application and lifetime evidence, not hardware frame-rate acceptance or a claim
of photographic anatomical perfection. Known external narration CORS remains in
the raw records. Original photos and `.chicagoface.json` package bytes are excluded. All19 R5
files were inspected for original/package payloads and credential-like literals;
no findings were recorded (`privacy-review-r5.json`).
Old PR #2546's published evidence is separate and untouched.
