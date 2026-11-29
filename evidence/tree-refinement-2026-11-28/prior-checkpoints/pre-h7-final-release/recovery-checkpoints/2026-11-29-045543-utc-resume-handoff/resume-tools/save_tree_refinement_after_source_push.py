"""Durably save the final local verdict and pushed heads even while Actions is blocked."""
import datetime,hashlib,json,os,shutil,subprocess,time
from pathlib import Path
W=Path('/workspace/work');completion=W/'tree-refinement-local-source-push-completion.json'
while not completion.exists():
 observer=W/'tree-refinement-local-source-push-observer.log'
 if observer.exists():assert 'Traceback (most recent call last)' not in observer.read_text(),'Inspect the stopped source-push guard'
 time.sleep(10)
q=json.loads(completion.read_text());assert q['complete']
p=json.loads((W/'tree-refinement-h6-source.json').read_text());native=json.loads((W/'tree-refinement-h5-working-native-qualification.json').read_text());assert native['complete'] and native['candidate_tree']==p['previous_manual_tree']
from tree_refinement_h6_source import load
assert load()['head']==p['head']
local_review=''
current_native_file=W/'tree-refinement-h6-final-native-qualification.json'
current_native=json.loads(current_native_file.read_text()) if current_native_file.exists() else None
if current_native:assert current_native['complete'] and current_native['head']==p['head'] and current_native['source_tree']==p['tree']
pause_file=W/'tree-refinement-h6-resume-handoff.json'
pause=json.loads(pause_file.read_text()) if pause_file.exists() else None
if pause:assert pause['checkpoint_action_complete'] and not pause['merged'] and pause['head']==p['head'] and pause['source_tree']==p['tree']
resume_note=''
if pause:
 resume_note=f'''Current Dev advanced to `{pause['latest_dev_observed']}` across {pause['latest_dev_changed_files']} paths,
including building/people work, shared declarations and Native/smoke registration. GitHub
reports this PR **dirty**. A fresh integration and source-bound requalification are required.
The tree source itself is fully pushed; no Dev merge is claimed. The PR is a draft labelled
`resume`, with a machine-readable handoff comment. Its exact owned lap was released for
the next run; read the release receipt rather than renewing the old marker.

The local collector was paused; already-requested remote workflows were not cancelled.
`current-head-ci-partial/` retains the original completed raw logs, job metadata and
available stock ZIPs. All eight Native parts passed on the same H6 checkout, while its
required summary is separately recorded; the full smoke/matrix suite is incomplete.
These results do not qualify the later Dev composition. The timestamped handoff JSON
records the observed statuses and the {pause['original_stock_reports_retained']} stock reports retained at that point.

To resume, re-read the live refs/checks and acquire a new own lap. Reconcile and retain
the nine already-accepted H6 workflow IDs before retrying any request. Keep H4, manual H5
and platform H6 immutable; use a new private integration checkout for actual current Dev.
Follow the current canonical manifest/regen sequence, preserve every own and upstream
delta and run full Native before any manually authored integration commit. Old manifest
step numbers and old policy-reference hashes belong to their original sources: newer Dev
changed registered assertions, so establish the accepted upstream baseline without
weakening assertions, budgets, CPU mappings or timing limits. Fresh release checks must
bind the resulting source before readiness or merge. All four tickets remain in review.
'''
visual_file=W/'tree-refinement-h6-final-visual-qualification.json'
if visual_file.exists():
 visual=json.loads(visual_file.read_text());assert visual['complete'] and visual['head']==p['head'] and visual['source_tree']==p['tree'] and visual['completed_views']==8
 manual=json.loads((W/'tree-refinement-h6-final-manual-visual-review.json').read_text());assert manual['complete'] and manual['head']==p['head'] and manual['source_tree']==p['tree'] and len(manual['images'])==4 and all(v['actually_viewed'] for v in manual['images'])
 pre=json.loads((W/'tree-refinement-h6-final-preflight-part2of32.json').read_text());assert pre['passed'] and pre['head']==p['head'] and pre['source_tree']==p['tree']
 local_review='''
The updated H6 head also passed the supported preflight partition 2/32 and canonical
publication checks. Eight fresh Full 1871 views cover spring, summer, fall and winter at
desktop and phone sizes, with actual dates, context handoff and zero page/shader errors
verified. Four summer/winter images were individually inspected; their hashes and findings
are in the manual review ledger. These are diagnostic views, with no performance claim.
The preflight partition is not represented as a complete H6 Native pass. Complete release
qualification requires full current-head Native CI, every published smoke section and the
original stock matrix. Any completed Native CI is recorded separately below.
'''
 extra_file=W/'tree-refinement-h6-final-spring-fall-visual-review.json'
 if extra_file.exists():
  extra=json.loads(extra_file.read_text());assert extra['complete'] and extra['head']==p['head'] and extra['source_tree']==p['tree'] and len(extra['images'])==4 and all(v['actually_viewed'] for v in extra['images'])
  local_review+='\nFour additional spring/fall images were individually inspected. All eight seasonal images have now been viewed, with source-bound findings and remaining stylized details recorded.\n'
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
repo=W/'chicago-evidence';scope=Path('evidence/tree-refinement-2026-11-28');base=repo/scope
def git(*a):return subprocess.check_output(['git',*a],cwd=repo,env=env,text=True).strip()
assert not git('status','--porcelain')
subprocess.run(['git','fetch','--quiet','origin','main'],cwd=repo,env=env,check=True)
subprocess.run(['git','merge','--ff-only','origin/main'],cwd=repo,env=env,stdout=subprocess.DEVNULL,check=True)
now=datetime.datetime.now(datetime.timezone.utc);name=now.strftime('%Y-%m-%d-%H%M%S-utc-')+('resume-handoff' if pause else 'local-review-complete' if local_review else 'local-native-complete');target=base/'recovery-checkpoints'/name;target.mkdir(parents=True,exist_ok=False)
def copy(src,rel):
 dst=target/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
def digest(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
for pattern in ('tree-refinement-h5-*','tree-refinement-h6-*','tree-refinement-local-source-push-*','tree-refinement-actions-*.json'):
 for f in W.glob(pattern):
  if f.is_file() and f.suffix in ('.json','.log','.timings','.md'):copy(f,Path('records')/f.name)
for f in (W/'tree-refinement-h5-working-native').rglob('*'):
 if f.is_file():copy(f,Path('complete-native')/f.relative_to(W/'tree-refinement-h5-working-native'))
if local_review:
 for f in (W/'tree-refinement-h6-current-visuals').rglob('*'):
  if f.is_file():copy(f,Path('current-head-seasonal-review')/f.relative_to(W/'tree-refinement-h6-current-visuals'))
if current_native:
 native_root=W/'tree-refinement-h6-final-ci/native-merge'
 for row in current_native['parts']:assert digest(row['log'])==row['log_sha256']
 for f in native_root.rglob('*'):
  if f.is_file():copy(f,Path('current-head-native-ci')/f.relative_to(native_root))
 for row in current_native['parts']:assert digest(target/'current-head-native-ci'/Path(row['log']).relative_to(native_root))==row['log_sha256']
 local_review+='\nThe new head also completed all eight original Native CI parts and the required summary: '+str(current_native['unique_runtime_steps'])+' unique checks on actual checkout `'+current_native['actual_checkout']+'`. Its complete source-bound raw job logs are in `current-head-native-ci/`. Remaining published smoke/performance qualification is still pending.\n'
if pause:
 for f in (W/'tree-refinement-h6-final-ci').rglob('*'):
  if f.is_file():copy(f,Path('current-head-ci-partial')/f.relative_to(W/'tree-refinement-h6-final-ci'))
for f in [*W.glob('*tree_refinement*h5*.py'),*W.glob('*tree_refinement*h6*.py'),W/'finish_tree_refinement_local_source_push.py',Path(__file__)]:
 if f.is_file():copy(f,Path('resume-tools')/f.name)
for helper_name in ('watch_tree_refinement_h6_ci.js','vegetation_github_api_read.py','vegetation_exact_note_folds.py','vegetation_smoke_log_qualification.py','vegetation_pr_final_grid.py','vegetation_stock_frame_budget_audit.py'):
 copy(W/helper_name,Path('resume-tools')/helper_name)
copy(W/'tree-refinement-state.json','resume-state.json')
text=f'''# Better Trees — local Native complete, source pushed

Saved {now.isoformat()}. [PR #2443](https://github.com/kevinrhaas/chicago/pull/2443),
T-3740, T-3833, T-3834 and T-3835. Dev only; merge remains conditional on green checks.
{resume_note}

The complete original local Native gate passed **{native['unique_runtime_steps']} unique checks**
on tree `{native['candidate_tree']}`, with all 32 residues covered exactly once. Its receipts,
raw transcripts and timings are in `complete-native/`; timed-out larger parts are retained
but never count positively. This gate preceded manual commit `{p['previous_manual_head']}`
and binds its exact tree `{p['previous_manual_tree']}`.

The application branch has been pushed, then updated through GitHub's standard branch-update
API to current head **`{p['head']}`**, tree `{p['tree']}`, Dev base `{p['base']}`.
All functional tree changes and upstream declarations are preserved. This automatic update
requires fresh current-head CI and published release checks; no local before-commit pass is
invented for it. **No Dev merge is claimed by this checkpoint.**

GitHub reported an internal Actions error and cancelled jobs before assigning runners.
The exact observed run/job/check/annotation records are saved. The source and this Native
proof are stored directly in Git repositories, independently of Actions artifact retention.
{local_review}

A supplemental cloud launch-screen browser test also failed at its ready/progress assertion
on both the integration and pristine Dev. The entire portal and the test have identical Git
objects in those two sources; this is inherited. Its actual negative logs and upstream control
are retained in `records/`. It is outside Native and is never counted as a pass. Recheck this
on the current release head before merge; no application test or assertion was changed.

To resume, first read the actual PR head/reviews/checks and `resume-state.json`; later work may
have advanced it. The current H6 source is in the second private checkout, while manually
qualified H5 stays in the first. Do not fetch/reset the protected earlier seasons checkout.
Re-read lap ownership before renewal/release. Never force a different owner's marker.

When Actions is healthy, use the saved H6 release plan/helpers to obtain complete original
Native CI, all 15 published smoke sections at both viewports, the original 15-report stock
matrix and moving/upload gates. Run supported preflight and fresh four-season review. Retain
accepted run identities and reconcile delayed requests before retrying. Only after green,
refresh the release guard and use the expected-head squash to Dev; verify actual parent/tree,
settle all four canonical tickets, release the exact owned lap, verify served Dev and save final
evidence. No production promotion, weakened limits, CPU aliases or sub-agents are authorized.

The earlier recovery checkpoint retains a verified Git pack for the uncommitted working tree.
The current source now also resides in the application repository at the exact head above.
'''
(target/'README.md').write_text(text)
copy(base/'README.md','previous-checkpoint-readme.md')
(base/'README.md').write_text('# Better Trees — source and complete local Native saved\n\n'+f'The application branch is pushed at `{p["head"]}`. **PR #2443 is not merged.**\n\nComplete local Native proof, exact pushed heads and resume steps are in [the latest recovery checkpoint](recovery-checkpoints/{name}/README.md). Fresh current-head Actions and published release checks remain required.\n\n'+text)
for root in (target,base):
 manifest=root/'manifest.json';files={str(f.relative_to(root)):{'sha256':digest(f),'bytes':f.stat().st_size} for f in sorted(root.rglob('*')) if f.is_file() and f!=manifest}
 manifest.write_text(json.dumps({'phase':'resume-required-new-dev-integration' if pause else 'source-pushed-local-review-complete-ci-pending' if local_review else 'source-pushed-local-native-complete-ci-pending','pr':2443,'head':p['head'],'tree':p['tree'],'manual_native_tree':native['candidate_tree'],'merged':False,'current_dev_integration_required':bool(pause),'latest_dev_observed':pause['latest_dev_observed'] if pause else None,'files':files,'time_utc':now.isoformat()},indent=2)+'\n')
subprocess.run(['git','add','--sparse','--',str(scope)],cwd=repo,env=env,check=True)
assert all(v.startswith(str(scope)+'/') for v in git('diff','--cached','--name-only').splitlines())
subprocess.run(['git','commit','-q','-m','Save complete Better Trees local Native and pushed source for resume'],cwd=repo,env=env,check=True)
subprocess.run(['git','push','origin','HEAD:main'],cwd=repo,env=env,check=True)
sha=git('rev-parse','HEAD');assert git('ls-remote','origin','refs/heads/main').split()[0]==sha
record={'complete':True,'pushed':True,'evidence_commit':sha,'application_head':p['head'],'checkpoint':name,'url':'https://github.com/kevinrhaas/chicago-evidence/tree/'+sha+'/'+str(scope)+'/recovery-checkpoints/'+name,'time_utc':now.isoformat()}
(W/'tree-refinement-after-source-push-checkpoint.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
