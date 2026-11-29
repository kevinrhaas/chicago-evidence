"""Publishable current-source evidence; every historical source stays labelled."""
import datetime,hashlib,json,shutil,sys
from pathlib import Path
from tree_refinement_h3_source import load,W,R

p=load();premerge=sys.argv[1:]==['--premerge'];assert not sys.argv[1:] or premerge
target=W/'chicago-evidence/evidence/tree-refinement-2026-11-28'
def read(name):return json.loads((W/name).read_text())
qualifications={}
for kind in ('native','smoke','stock-grid','visual','auxiliary'):
 name=f'tree-refinement-h3-final-{kind}-qualification.json';q=read(name)
 assert q['complete'] and q['head']==p['head'] and q['source_tree']==p['tree'],name
 qualifications[kind]=q
manual=read('tree-refinement-h3-final-manual-visual-review.json');assert manual['complete'] and manual['head']==p['head']
merge=settle=served=None
if not premerge:
 merge=read('tree-refinement-h3-final-merge-receipt.json');settle=read('tree-refinement-h3-final-settle-receipt.json');served=read('tree-refinement-h3-final-dev-preview-verification.json')
 assert all(q['complete'] and q['pr']==2443 and q['head']==p['head'] for q in (merge,settle,served))
 assert merge['merged'] and merge['merge_sha']==settle['merge_sha']==served['merge_sha']
def copy(source,relative):
 dest=target/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
 assert hashlib.sha256(Path(source).read_bytes()).digest()==hashlib.sha256(dest.read_bytes()).digest()
for folder,dest in [('tree-refinement-h3-final-ci','current-head-ci'),('tree-refinement-h3-current-visuals','current-head-seasonal-views'),('tree-refinement-h3-visual-negatives','current-head-incomplete-visual-attempts'),('tree-refinement-h3-preflight-negatives','release/preflight-negatives'),('tree-refinement-h3-visual-limitations','visual-limitations')]:
 for file in (W/folder).rglob('*'):
  if file.is_file():copy(file,Path(dest)/file.relative_to(W/folder))
names=[
 'tree-refinement-h3-source.json','tree-refinement-h3-current-published-source.json','tree-refinement-h3-final-integration-proof.json',
 'tree-refinement-h3-observed.json','tree-refinement-h3-official-lap-handoff.json','tree-refinement-h3-own-lap-reclaim.json','tree-refinement-h3-own-lap-reclaim.log',
 'tree-refinement-h3-scoped-driver-retry.json','tree-refinement-h3-redundant-retry-retirement.json','tree-refinement-h3-storage-recovery.json',
 'tree-refinement-h3-push-dispatch.json','tree-refinement-h3-dispatch-plan.json','tree-refinement-h3-final-ci-index.json',
 'tree-refinement-h3-ci-retention-plan.json','tree-refinement-h3-ci-retention-progress.json',
 'tree-refinement-h3-final-manual-visual-review.json','tree-refinement-h3-inspected-images.json','tree-refinement-h3-final-premerge-pr.json','tree-refinement-h3-final-premerge-reviews.json','tree-refinement-h3-final-premerge-threads.json',
 *[f'tree-refinement-h3-final-{kind}-qualification.json' for kind in qualifications],
]
if not premerge:names += ['tree-refinement-h3-final-merge-guard.json','tree-refinement-h3-final-merge-response.json','tree-refinement-h3-final-merge-receipt.json','tree-refinement-h3-final-merged-pr.json','tree-refinement-h3-final-settle-receipt.json','tree-refinement-h3-final-settle.log','tree-refinement-h3-final-lap-release.log','tree-refinement-h3-final-dev-preview-verification.json']
for name in names:copy(W/name,Path('release')/name)
for file in W.glob('tree-refinement-h3-final-preflight-part2of32*'):
 if file.is_file():copy(file,Path('release/preflight')/file.name)
for file in W.glob('tree-refinement-h3-official-*'):
 if file.is_file():copy(file,Path('release/integration')/file.name)
for file in W.glob('tree-refinement-own-lap-renew-*'):
 if file.is_file():copy(file,Path('release/lease-history')/file.name)
helpers=[file for file in W.glob('*tree_refinement*h3*.py') if file.is_file()]
helpers += [W/name for name in ('vegetation_exact_note_folds.py','vegetation_smoke_log_qualification.py','vegetation_pr_final_grid.py','vegetation_stock_frame_budget_audit.py','tree-refinement-h3-street-visual.mjs')]
for file in helpers:copy(file,Path('qualification-tools')/file.name)
native=qualifications['native'];smoke=qualifications['smoke'];visual=qualifications['visual'];stock=qualifications['stock-grid'];aux=qualifications['auxiliary']
unheld=len(stock['original_frame_policy']['unheld_rows'])
if premerge:
 outcome='The current source is fully qualified and awaits the expected-head squash into Dev. No merge or served-preview claim is made in this premerge record.'
else:
 outcome=f"The expected-head squash merged to **Dev** as `{merge['merge_sha']}`, tree `{merge['merge_tree']}`. Its single parent and tree match the fresh merge guard. All four canonical tickets settled to done and the exact owned lap was released. The served Dev build at `{served['served_commit']}` contains the actual squash and serves the qualified runtime modules and planting, with its Dev banner and noindex marker."
text=f'''# Better Trees refinement — PR #2443

[PR #2443](https://github.com/kevinrhaas/chicago/pull/2443) carries T-3740, T-3833,
T-3834 and T-3835. Qualified head: `{p['head']}`, tree `{p['tree']}`.
Actual full Native CI checkout: `{native['actual_checkout']}`, tree `{native['actual_checkout_tree']}`.

{outcome}

[1871 Dev preview](https://dev.chicago.polecat.live/4d/dev/walk/?year=1871)

## What changed

- Relocate 807 of 6,693 1871 street trees to clear entrance, step, crossing and furniture
  envelopes, including five affected Water Tower stems. Preserve IDs and other tree fields.
- Vary close leaf-spray pitch and depth, join bark coordinates, and soften collars and roots
  with the existing faces and draw calls.
- Keep branches and surviving buds stable as species and variant timing gradually opens
  spring leaves and sheds autumn leaves. Winter stays bare and evergreens persist.
- Share fine wind deformation across colour and shadows, disable the extra motion in Light,
  and give non-fading detail boundaries a quiet distance band.

Placement and phenology are declared reconstructions. The source dossier distinguishes the
1866 intended Water Tower view, post-fire 1871 photograph and ca1890 photograph. It does not
use later absence to delete pre-fire planting, or claim every crown clears every roof.

## Current-source release checks

| Record | Current-source result |
| --- | --- |
| Full Native CI | All eight original parts and required summary; {native['unique_runtime_steps']} unique runtime checks |
| Supported local release preflight | Complete selected partition plus PR-only changelog/collision checks passed |
| Published smoke | All 15 sections at both viewports; {smoke['passed_assertions']} assertions, zero failures |
| Fresh seasonal integration views | {visual['completed_views']} images: Full in every year and season at both viewports, plus eight entrance views; zero page/shader errors |
| Original stock measurements | Two still-frame reports, twelve normal year/profile memory reports and one deliberate memory refusal self-test; all 15 original ZIPs retained |
| Other automatic gates | All {aux['workflow_count']} current-head workflows successful, including published moving-frame ceilings and phone/desktop upload-release assertions |

The {len(manual['inspected_current_views'])} current-source images actually inspected visually
are named in the manual review record. Machine checks cover all fresh images. The earlier H2
all-tier review has 104 images, kept separately under `h2-feature-qualification/`; its tree
modules and the own Main date/rebuild patch are preserved exactly in the integration proof.
Those images remain labelled H2 and do not count as current-source images. Current Native,
published smoke and stock measurements exercise the current source and its tier behavior.

**Visual limitation:** the 1904 winter yard has very dark building and branch shadow faces.
The manual review and `visual-limitations/` retain that observation and earlier comparisons.
Bare branching is visible, but this stand limits visual assessment. This PR does not claim
a lighting repair or photographic fidelity; zero page errors is a coverage result.

**Timing scope:** {6-unheld} of six still-frame rows have registered CPU-specific limits;
{unheld} are unheld measurements under the unchanged stock warning policy. Unheld values
are not registered-budget passes or real-device frame-rate promises. No CPU alias, limit,
measuring tool or stock invocation was changed. The self-test intentionally retains arrays
to prove the memory gate refuses that condition; it is not a normal-profile reading.

Local feature and H2 integration commits followed complete Native on their working source.
The current head is the repository's official current-Dev integration result. Its own complete
Native is qualified from its actual eight CI checkouts before merge; no new local
before-commit pass is invented for the automated integration commit.

## Archive map

- `release/`: source, current qualifications, dispatch/retention metadata, preflight,
  integration and lease records; after merge, actual squash, ticket and served Dev receipts.
- `current-head-ci/`: original raw job fields and decoded transcripts. Native and root smoke
  copies preserve the same bytes. `grid/` retains every original artifact ZIP, original
  metadata/digest, extracted JSON and source-bound job metadata.
- `current-head-seasonal-views/`: exact images, reports, source-bound receipts and logs.
  Any complete season partitions are explicit and retain their original component receipts.
- `current-head-incomplete-visual-attempts/` and `release/preflight-negatives/` retain
  interrupted captures and the disk-full publisher attempt, excluded from positive coverage.
- `h2-feature-qualification/`: the completed H2 Native/preflight/104-view feature review,
  partial stock results and explicit retirement of unfinished runs after Dev advanced.
  Incomplete captures remain retained and never count as positive coverage.
- Historical Native, preflight, source and model-review folders retain their actual source
  identity. Fixed-seed model galleries are diagnostics, not hardware performance results.
- `build-recovery/`: the first lap's actual missing-parent refusal, bounded derive/resume,
  canonical successful maintenance phases, semantic workbook check and offline parent proof.

The narrow clean-checkout repair retains two reviewed CC0 historical human parent blobs in
the app's research directory. The unchanged verifier still requires their original revision,
object IDs, lengths and SHA-256 values. They are not new runtime geometry, are excluded from
the published payload, and are not duplicated in this bundle.

Receipts preserve original workspace paths; the map above locates corresponding archived
bytes. `manifest.json` binds every file other than itself by size and SHA-256.
'''
(target/'README.md').write_text(text)
if premerge:(target/'current-premerge-record.md').write_text(text)
files={str(f.relative_to(target)):{'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size} for f in sorted(target.rglob('*')) if f.is_file() and f!=target/'manifest.json'}
manifest={'phase':'current-source-premerge' if premerge else 'merged-and-served','pr':2443,'head':p['head'],'merge_sha':None if premerge else merge['merge_sha'],'files':files,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(target/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'complete':True,'phase':manifest['phase'],'head':p['head'],'files':len(files),'bytes':sum(x['bytes'] for x in files.values()),'folder':str(target)}))
