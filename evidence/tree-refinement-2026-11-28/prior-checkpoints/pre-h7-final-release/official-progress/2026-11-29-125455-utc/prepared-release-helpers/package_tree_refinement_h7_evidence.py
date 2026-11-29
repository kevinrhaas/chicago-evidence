"""Publish current-head proof while retaining every earlier checkpoint by source."""
import datetime,hashlib,json,shutil,sys
from pathlib import Path
from tree_refinement_h7_source import load,W
p=load();premerge=sys.argv[1:]==['--premerge'];assert premerge or not sys.argv[1:]
target=W/'chicago-evidence/evidence/tree-refinement-2026-11-28';historical=target/'prior-checkpoints'
def read(name):return json.loads((W/name).read_text())
def digest(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
qual={}
for kind in ('native','smoke','stock-grid','visual','auxiliary'):
 name=f'tree-refinement-h7-final-{kind}-qualification.json';q=read(name);assert q['complete'] and q['head']==p['head'] and q['source_tree']==p['tree'];qual[kind]=q
manual=read('tree-refinement-h7-final-manual-visual-review.json');assert manual['complete'] and manual['head']==p['head'] and len(manual['images'])==4
extra_visual=read('tree-refinement-h7-final-spring-fall-visual-review.json');assert extra_visual['complete'] and extra_visual['head']==p['head'] and extra_visual['source_tree']==p['tree'] and len(extra_visual['images'])==4
assert {(v['viewport'],v['season']) for v in extra_visual['images']}=={(v,s) for v in ('desktop','mobile') for s in ('spring','fall')}
for row in extra_visual['images']:assert row['actually_viewed'] and digest(row['path'])==row['sha256']
pre=read('tree-refinement-h7-final-preflight-part2of32.json');assert pre['passed'] and pre['head']==p['head'] and pre['source_tree']==p['tree']
working=read(p['current_manual_native_qualification']);assert working['complete'] and working['candidate_tree']==p['previous_manual_tree'] and working['coverage32']==[1]*32
authored=read(p['current_manual_authored_integration']);assert authored['complete_native_before_commit'] and authored['head']==p['previous_manual_head'] and authored['tree']==p['previous_manual_tree'] and authored['pushed']
from tree_refinement_official_provenance import verify as verify_official
from tree_refinement_h7_source import R
updated=read(p['integration_receipt'])
assert updated==verify_official(R,W,p['integration_receipt'])
assert updated['previous_head']==authored['head'] and updated['head']==p['head'] and updated['tree']==p['tree'] and updated['base']==p['base']
merge=settle=served=None
if not premerge:
 merge=read('tree-refinement-h7-final-merge-receipt.json');settle=read('tree-refinement-h7-final-settle-receipt.json');served=read('tree-refinement-h7-final-dev-preview-verification.json')
 assert all(r['complete'] and r['pr']==2443 and r['head']==p['head'] for r in (merge,settle,served))
 assert merge['merged'] and merge['merge_sha']==settle['merge_sha']==served['merge_sha'] and settle['own_lap_absent_after']
if not (historical/'pre-h7-final-release').exists():
 old=json.loads((target/'manifest.json').read_text());assert old['pr']==2443 and not old.get('merged',False)
 for rel,row in old['files'].items():assert digest(target/rel)==row['sha256'],rel
 tmp=target.with_name(target.name+'-retained-pre-h7');assert not tmp.exists();target.rename(tmp);target.mkdir();historical.mkdir();tmp.rename(historical/'pre-h7-final-release')
 for rel,row in old['files'].items():assert digest(historical/'pre-h7-final-release'/rel)==row['sha256'],rel
def copy(src,rel):
 dst=target/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert digest(src)==digest(dst)
folders={
 'tree-refinement-h7-final-ci':'current-head-ci',
 'tree-refinement-h7-working-native':'working-native-before-commit',
 'tree-refinement-h8-working-native':'working-native-before-harness-commit',
 'tree-refinement-h9-working-native':'working-native-before-roadmap-commit',
 'tree-refinement-h7-current-visuals':'current-head-seasonal-views',
 'tree-refinement-h5-working-native-setup-negative':'prior-checkpoints/h5-setup-negatives/native-publication',
 'tree-refinement-h7-canonical-container-metadata':'source-preparation/regenerated-container-copies',
 'tree-refinement-h4-latest-dev-checks':'prior-checkpoints/later-dev-compatibility/focused-checks',
 'tree-refinement-h4-latest-dev-visuals':'prior-checkpoints/later-dev-compatibility/seasonal-views',
 'tree-refinement-h4-latest-dev-render-negatives':'prior-checkpoints/later-dev-compatibility/render-negatives',
 'tree-refinement-h4-retired-local-composition':'prior-checkpoints/retired-local-composition',
}
for folder,rel in folders.items():
 for f in (W/folder).rglob('*'):
  if f.is_file():copy(f,Path(rel)/f.relative_to(W/folder))
for f in W.glob('tree-refinement-h7-*'):
 if f.is_file() and f.suffix in ('.json','.log','.timings','.md'):
  if premerge and any(s in f.name for s in ('final-merge-response','final-merge-receipt','final-merged-pr','final-settle','final-lap-release','final-dev-preview-verification')):continue
  copy(f,Path('release')/f.name)
for f in W.glob('tree-refinement-h5-*'):
 if f.is_file() and f.suffix in ('.json','.log','.timings','.md'):copy(f,Path('release/manual-integration')/f.name)
for f in W.glob('tree-refinement-h8-*'):
 if f.is_file() and f.suffix in ('.json','.log','.timings','.md','.patch'):copy(f,Path('release/manual-harness-fix')/f.name)
for f in W.glob('tree-refinement-h9-*'):
 if f.is_file() and f.suffix in ('.json','.log','.timings','.md','.patch','.diff3'):copy(f,Path('release/manual-document-resolution')/f.name)
for suffix in ('latest-dev-compatibility-source.json','final-latest-dev-compatibility-qualification.json','latest-dev-focused-qualification.json','latest-dev-render-qualification.json','latest-dev-published-source.json','latest-dev-inspected-images.json','latest-dev-memory-1835-shared.json','latest-dev-memory-1835-shared.log','latest-dev-render-resume-driver.log','composition-space-recovery.json','composition-storage-recovery.json'):
 name='tree-refinement-h4-'+suffix;copy(W/name,Path('prior-checkpoints/later-dev-compatibility')/name)
for f in W.glob('tree-refinement-own-lap-renew-*'):
 if f.is_file():copy(f,Path('release/lease-history')/f.name)
helpers=list(W.glob('*tree_refinement*h7*.py'))+list(W.glob('*tree_refinement*h8*.py'))+list(W.glob('*tree_refinement*h8*.js'))+list(W.glob('*tree_refinement*h9*.py'))+list(W.glob('*tree_refinement*h9*.js'))+[W/'watch_tree_refinement_h7_ci.js']+[W/n for n in ('tree_refinement_official_provenance.py','pin_tree_refinement_official_source.py','materialize_tree_refinement_official_tree.py','vegetation_exact_note_folds.py','vegetation_smoke_log_qualification.py','vegetation_pr_final_grid.py','vegetation_stock_frame_budget_audit.py')]
helpers += [W/n for n in ('tree_refinement_h5_source.py','prepare_tree_refinement_h5_manual_working.py','run_tree_refinement_h5_canonical_prepare.py','resume_tree_refinement_h5_canonical_prepare.py','run_tree_refinement_h5_working_native.py','qualify_tree_refinement_h5_working_preservation.py','repair_tree_refinement_h5_working_metadata.py','commit_tree_refinement_h5_qualified_integration.py')]
helpers += [W/'tree_refinement_h4_source.py',W/'tree_refinement_h6_source.py']
helpers += [W/'prepare_tree_refinement_final_checkout.py',W/'pin_tree_refinement_final_official_source.py',W/'tree_refinement_h7_manual_source.py']
for f in helpers:copy(f,Path('qualification-tools')/f.name)
for name in p['previous_proofs_sha256']:
 copy(W/name,Path('release/previous-proofs')/name)
for link in updated['chain']:
 for name,h in link['records_sha256'].items():
  assert digest(W/name)==h,name
  copy(W/name,Path('release/canonical-integration')/name)
if premerge:outcome='All current-source release checks are complete. This premerge checkpoint awaits the expected-head squash into Dev; it makes no merge, settlement or served-preview claim.'
else:outcome=f"Merged to **Dev** by expected-head squash `{merge['merge_sha']}`, tree `{merge['merge_tree']}`. Its single parent and tree match the fresh release guard. All four canonical tickets are done and the owned lap ref is verified absent. Served Dev `{served['served_commit']}` contains the actual squash and serves the qualified runtime modules and planting with its Dev banner and noindex marker."
native=qual['native'];smoke=qual['smoke'];aux=qual['auxiliary']
text=f'''# Better Trees refinement — PR #2443

[PR #2443](https://github.com/kevinrhaas/chicago/pull/2443) carries T-3740, T-3833,
T-3834 and T-3835. Final head `{p['head']}`, source tree `{p['tree']}`.
The fully Native-qualified manual integration incorporates Dev `{working['dev']}`
after two earlier canonical updates. A later canonical refresh incorporates
Dev `{p['base']}` into the final head. Real job logs, commit parents and the
manual commits' complete before-commit Native proofs are retained separately.
The final manual source also includes the bounded diagnostic-supported teardown
fix: the departing renderer holds new frames while existing texture work drains,
then the original harness navigates. Its later document-only resolution relocates
the verbatim tree progress section to avoid an inherited-encoding merge conflict,
preserving all other roadmap bytes. The original assertions, caps and performance
profiles are preserved, and full Native preceded each manual commit separately.

{outcome}

[1871 Dev preview](https://dev.chicago.polecat.live/4d/dev/walk/?year=1871)

## Changes and limits

- Relocate {p['street_trees_relocated']} of 6,693 1871 street trees, including five affected Water Tower stems,
  to clear entrance, step, crossing and furniture envelopes; preserve IDs and other fields.
- Vary leaf-spray orientation and depth, join bark coordinates and soften collars/roots
  with the same tree geometry counts and draw calls.
- Gradually open spring foliage and shed autumn leaves using species/variant timing;
  retain branches and surviving buds, bare winter deciduous trees and persistent evergreens.
- Share fine wind deformation across colour and shadows and steady non-fading detail boundaries.
- Preserve the accepted Dev street walls and all 24 Huntoon Place ground trees,
  including their positions and evidence cards; the renderer now reads 6,717 street/ground records.

Placement and timing are declared reconstructions. The dossier distinguishes an 1866
intended Water Tower view, a post-fire 1871 photograph and a ca1890 photograph. The full
period-photo placement audit remains partial. No unsupported pre-fire purge is claimed.
The 1904 winter yard retains very dark building/branch shadows in the earlier review;
tree forms remain stylized. Fine bark/twigs, stronger species silhouettes and seasonal
colour polish remain future work. Photographic fidelity and a lighting repair are not claimed.

## Current-source checks

| Record | Result |
| --- | --- |
| Before manual integration commit | Complete stock Native: {working['unique_runtime_steps']} unique runtime checks, all 32 residues once, original real readers/base and 590-second call caps |
| Final-head Native CI | All eight original parts and required summary; {native['unique_runtime_steps']} unique runtime checks; actual checkout `{native['actual_checkout']}` |
| Published smoke | All 15 original sections at both viewports; {smoke['passed_assertions']} assertions, zero failures |
| Original stock reports | All 15 original ZIPs: two still-frame, twelve normal memory and one deliberate memory refusal self-test |
| Other release workflows | All {aux['workflow_count']} selected workflows successful, including original moving-frame and upload-release gates; skipped authoring jobs remain skipped |
| Release preflight | Complete selected supported partition plus PR-only changelog/collision questions passed |
| Fresh seasonal review | Eight Full 1871 views: all four seasons, desktop and phone, actual dates verified, zero page/shader errors; all eight images individually inspected |

All functional tree changes and every upstream declaration survive the manual merge.
The compiled liberty count grows by four. Regenerated containers retain upstream
bytes only after their uncompressed payloads or workbook sheet names, dimensions,
values and formulas match; raw generated copies and hashes remain retained. No measuring code, invocation,
assertion, CPU alias or timing/memory limit was weakened. Registered timing rows and
unheld measurements remain distinct under the original stock policy; no physical-device
frame-rate promise is made.

The local Native verdict precedes manual commit `{authored['head']}` and binds its exact
tree `{authored['tree']}`. The later canonical final head received independent complete
CI and published release qualification. No local before-commit pass is invented for
any canonical PR-lap commit. Accepted upstream changes remain present in this combined
source, including email/visibility defaults, building and people work, and the newer
1871 seasonal street/snow behavior and registered assertions.
The actual Native CI merge tree may include only strictly verified official changelog folds.

## Retained history and setup repairs

- `release/`: immutable source, before-commit proof, current-head qualifications, original
  dispatch/run identities, reviews, preflight and lease history; after merge, actual squash,
  settlement and served Dev receipts.
- `working-native-before-commit/`: every original bounded transcript, timing file and receipt,
  including any timed-out supported residue before its complete finer partition.
- `current-head-ci/`: raw job metadata/logs and every original stock ZIP with digests and
  source/job bindings. Redundant or cancelled work never counts as positive coverage.
- `current-head-seasonal-views/`: all eight new-head images, reports, receipts and logs.
  These supplement the separately labelled earlier 40-view feature review.
- `source-preparation/` and `release/`: the actual canonical regeneration and container
  normalization records. The first bounded full regeneration call reached its cap; the
  continuation retained a missing-mirror refusal, published the required mirror and retried
  the exact failed command. All original first-pass and seven second-pass commands,
  canonical settled tail, ticket reconciliation, required post-reconcile tail and final
  publisher completed before Native. Neither the interrupted call nor the setup refusal
  is relabelled successful. Every Native/performance gate kept its original caps.
- `prior-checkpoints/h5-setup-negatives/`: earlier Native publication and input-mode repairs,
  explicitly historical. Original modes and independent mutable publication targets were
  restored before the complete fresh H5 Native run; no partial attempt counted as a full pass.
- `prior-checkpoints/`: the entire previous public checkpoint, preserved byte for byte
  with its original manifest and source labels, including H2/H3 history and H4's full Native,
  full smoke, 15 stock reports and 40 views (14 inspected). The added `later-dev-compatibility/`
  records passed nine focused suites, publication/contracts, eight fresh dated views (four
  inspected) and the original sensitive shared-memory case on tree
  `439e686937cf48b421dc3920df3c76ba89b629f9` before photo-people/cloud-boot Dev changes.
  The earlier `retired-local-composition/` sweep is explicitly partial, with nine successful
  parts and retained timeouts/interruption. None of these results is relabelled as a new run.

The narrow clean-checkout repair retains two exact reviewed CC0 human parent blobs in
app research. Their original revision, object IDs, lengths and SHA-256 values remain
required by the unchanged verifier. They stay outside the published payload and are not
duplicated in this evidence bundle.

Receipts preserve original workspace paths; the map above locates their archived bytes.
`manifest.json` binds every file except itself by size and SHA-256. Historical manifests
retain their original checkpoint meaning; the root manifest also covers later additions.
'''
(target/'README.md').write_text(text)
if premerge:(target/'current-premerge-record.md').write_text(text)
files={str(f.relative_to(target)):{'sha256':digest(f),'bytes':f.stat().st_size} for f in sorted(target.rglob('*')) if f.is_file() and f!=target/'manifest.json'}
manifest={'phase':'current-source-premerge' if premerge else 'merged-and-served','pr':2443,'head':p['head'],'source_tree':p['tree'],'merge_sha':None if premerge else merge['merge_sha'],'merged':not premerge,'files':files,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(target/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({'complete':True,'phase':manifest['phase'],'files':len(files),'bytes':sum(v['bytes'] for v in files.values()),'folder':str(target)}))
