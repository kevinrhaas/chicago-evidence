"""Fresh read-only release guard; only the separately authorized API call merges."""
import datetime,hashlib,json,os,subprocess,time
from pathlib import Path
from tree_refinement_h7_source import load,W,R,A
from vegetation_github_api_read import read
from vegetation_exact_note_folds import verify_folds
p=load();checks={}
def receipt(name):
 f=W/name;q=json.loads(f.read_text());checks[name]=hashlib.sha256(f.read_bytes()).hexdigest();return q
for kind in ('native','smoke','stock-grid','visual','auxiliary'):
 q=receipt(f'tree-refinement-h7-final-{kind}-qualification.json');assert q['complete'] and q['head']==p['head'] and q['source_tree']==p['tree'],kind
native=receipt('tree-refinement-h7-final-native-qualification.json')
visual=receipt('tree-refinement-h7-final-visual-qualification.json');assert visual['completed_views']==8 and visual['all4seasons_both_viewports'] and visual['actual_dates_verified']
manual=receipt('tree-refinement-h7-final-manual-visual-review.json');assert manual['complete'] and manual['head']==p['head'] and manual['source_tree']==p['tree']
images=manual['images'];assert len(images)==4 and {(i['viewport'],i['season']) for i in images}=={(v,s) for v in ('desktop','mobile') for s in ('summer','winter')}
for row in images:assert row['actually_viewed'] and hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256']
pre=receipt('tree-refinement-h7-final-preflight-part2of32.json');assert pre['passed'] and pre['exit_code']==0 and not pre['timed_out'] and pre['head']==p['head'] and pre['source_tree']==p['tree']
index=receipt('tree-refinement-h7-final-ci-index.json');assert index['head']==p['head'] and not index['missing_required_automatic'] and not index.get('unaccounted_dispatch_runs')
assert all(r['status']=='completed' and r['conclusion']=='success' for r in index['runs'].values())
assert all(r['status']=='completed' and r['conclusion'] in ('cancelled','success') for r in index.get('retired_dispatch_runs',[]))
authored=receipt('tree-refinement-h5-authored-integration.json');assert authored['complete'] and authored['pushed'] and authored['head']==p['previous_manual_head'] and authored['tree']==p['previous_manual_tree'] and authored['complete_native_before_commit']
from tree_refinement_official_provenance import verify as verify_official
if p['phase']=='manual-current-dev-integration':
 current_native=receipt(p['current_manual_native_qualification'])
 current_authored=receipt(p['current_manual_authored_integration'])
 assert current_native['complete'] and current_native['coverage32']==[1]*32 and current_native['candidate_tree']==p['tree']
 assert current_authored['complete_native_before_commit'] and current_authored['pushed'] and current_authored['head']==p['head'] and current_authored['tree']==p['tree']
 assert current_authored['native_qualification_sha256']==checks[p['current_manual_native_qualification']]
 updated=receipt(p['official_history_receipt'])
 assert updated==verify_official(R,W,p['official_history_receipt']) and updated['head']==p['previous_automation_head']
 assert current_authored['parents']==[updated['head'],p['base']]
else:
 updated=receipt('tree-refinement-h7-official-integration.json')
 assert updated==verify_official(R,W,'tree-refinement-h7-official-integration.json')
 assert updated['head']==p['head'] and updated['tree']==p['tree'] and updated['base']==p['base']
extra=receipt('tree-refinement-h7-final-spring-fall-visual-review.json')
assert extra['complete'] and extra['head']==p['head'] and extra['source_tree']==p['tree']
assert len(extra['images'])==4 and {(i['viewport'],i['season']) for i in extra['images']}=={(v,s) for v in ('desktop','mobile') for s in ('spring','fall')}
for row in extra['images']:assert row['actually_viewed'] and hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256']
threads=json.loads((W/'tree-refinement-h7-final-premerge-threads.json').read_text())['review_threads']
assert all(t.get('isResolved') is True or t.get('is_resolved') is True for t in threads),'Unresolved review threads'
reviews=read('repos/kevinrhaas/chicago/pulls/2443/reviews?per_page=100');assert not any(r['state']=='CHANGES_REQUESTED' for r in reviews)
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env['PATH']='/workspace/work/node22/bin:'+env['PATH']
def git(*a):return subprocess.check_output(['git',*a],cwd=R,env=env,text=True).strip()
s=json.loads((W/'tree-refinement-state.json').read_text())
refs=dict(line.split()[::-1] for line in git('ls-remote','origin','refs/heads/dev','refs/pull/2443/head','refs/pull/2443/merge',s['lap_marker_ref']).splitlines())
assert refs['refs/pull/2443/head']==p['head'] and s['lap_owned'] and refs[s['lap_marker_ref']]==s['lap_marker_oid']
status=subprocess.run(['node','tools/ticket.mjs','lap','2443','--status'],cwd=A,env=env,text=True,capture_output=True);holder=s['lap_status'].strip().split(' — ')[-1]
assert status.returncode==3 and status.stdout.strip().endswith(holder)
for sha in set([refs['refs/heads/dev'],refs['refs/pull/2443/merge']]):
 subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin',sha],cwd=R,env=env,check=True)
tree=git('merge-tree','--write-tree',refs['refs/heads/dev'],p['head']).splitlines()[0]
folds=verify_folds(R,native['actual_checkout_tree'],tree)
for attempt in range(3):
 pr=read('repos/kevinrhaas/chicago/pulls/2443')
 if pr['mergeable'] is not None:break
 time.sleep(2)
assert pr['state']=='open' and not pr['draft'] and not pr['merged'] and pr['head']['sha']==p['head'] and pr['base']['ref']=='dev'
assert pr['mergeable'] is True and pr['mergeable_state']=='clean' and not any(l['name']=='hold' for l in pr['labels'])
assert pr['head']['repo']['full_name']==pr['base']['repo']['full_name']=='kevinrhaas/chicago'
merge_ref=refs['refs/pull/2443/merge'];parents=git('show','-s','--format=%P',merge_ref).split();assert len(parents)==2 and parents[1]==p['head']
out={'complete':True,'pr':2443,'head':p['head'],'head_tree':p['tree'],'dev':refs['refs/heads/dev'],'actual_green_ci_merge':native['actual_checkout'],'actual_green_ci_tree':native['actual_checkout_tree'],'github_merge_ref_at_guard':merge_ref,'github_merge_ref_parents':parents,'qualified_composition_tree':tree,'current_composition_calculated_from_fresh_live_refs':True,'only_exact_official_folds':folds,'qualifications':checks,'workflow_ids':{n:r['id'] for n,r in index['runs'].items()},'owned_lap':{'ref':s['lap_marker_ref'],'oid':s['lap_marker_oid'],'holder':holder,'status':status.stdout.strip()},'pr_mergeable_state':pr['mergeable_state'],'pr_base_sha_snapshot':pr['base']['sha'],'live_base_bound_by_fresh_ref_and_computed_composition':True,'complete_native_before_manual_integration_commit':True,'scope':'Expected-head squash to Dev only, after complete working Native, fresh current-head release CI and published seasonal review.','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-final-merge-guard.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('qualifications','workflow_ids','only_exact_official_folds')}))
