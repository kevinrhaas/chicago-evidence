"""Use the documented official lap for a newly conflicting Dev integration."""
import datetime,json,os,subprocess,urllib.request
from tree_refinement_h4_source import load,W,R,A
from vegetation_github_api_read import read
p=load();statefile=W/'tree-refinement-state.json';s=json.loads(statefile.read_text())
q=json.loads((W/'tree-refinement-h4-final-latest-dev-compatibility-qualification.json').read_text())
assert q['complete'] and q['feature_head']==p['head'] and s['lap_owned']
pr=read('repos/kevinrhaas/chicago/pulls/2443')
assert pr['state']=='open' and not pr['draft'] and not pr['merged'] and pr['head']['sha']==p['head']
assert pr['mergeable'] is False and pr['mergeable_state']=='dirty','Never release a green old head that GitHub can merge'
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env['PATH']='/workspace/work/node22/bin:'+env['PATH']
def git(*args):return subprocess.check_output(['git',*args],cwd=R,env=env,text=True).strip()
assert git('ls-remote','origin',s['lap_marker_ref']).split()[0]==s['lap_marker_oid']
status=subprocess.run(['node','tools/ticket.mjs','lap','2443','--status'],cwd=A,env=env,text=True,capture_output=True)
assert status.returncode==3 and status.stdout.strip().endswith(s['lap_status'].strip().split(' — ')[-1])
prior=read('repos/kevinrhaas/chicago/actions/workflows/chicago-4d-pr-lap.yml/runs?event=workflow_dispatch&per_page=100')
target=W/'tree-refinement-h5-official-lap-handoff.json';assert not target.exists()
record={'pr':2443,'from_head':p['head'],'dev_at_handoff':git('ls-remote','origin','refs/heads/dev').split()[0],'owned_marker':s['lap_marker_oid'],'old_head_mergeable_state':pr['mergeable_state'],'before_run_ids':[r['id'] for r in prior['workflow_runs']],'accepted':False,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Official merge-driver/re-derive integration after photo-people PR2453. H4 full gates and Dev6048 focused integration remain labelled historical. New source requires its own full CI Native/published release gates. Required checks on the new head prevent premature merge.'}
target.write_text(json.dumps(record,indent=2)+'\n')
with (W/'tree-refinement-h5-official-lap-release.log').open('w') as out:
 subprocess.run(['node','tools/ticket.mjs','lap','2443','--release'],cwd=A,env=env,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=120)
assert not git('ls-remote','origin',s['lap_marker_ref'])
s.update(lap_owned=False,stage='Official H5 lap requested for newly conflicting photo-people Dev; draft and reclaim its result before release qualification')
statefile.write_text(json.dumps(s,indent=2)+'\n')
request=urllib.request.Request('https://api.github.com/repos/kevinrhaas/chicago/actions/workflows/chicago-4d-pr-lap.yml/dispatches',data=json.dumps({'ref':s['branch'],'inputs':{'only':'2443'}}).encode(),method='POST',headers={'Accept':'application/vnd.github+json','Content-Type':'application/json'})
with urllib.request.urlopen(request,timeout=30) as response:assert response.status==204
record['accepted']=True;target.write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:v for k,v in record.items() if k!='before_run_ids'}))
