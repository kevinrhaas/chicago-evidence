"""Hand the H2 PR to the documented current-Dev generated integration workflow."""
import datetime,hashlib,json,os,subprocess,urllib.request
from pathlib import Path
from tree_refinement_final_source import load,W,R,A
from vegetation_github_api_read import read

p=load();assert p['head']=='32e1dbc55d0d13e15d0f5255c9835efcbd44cf27'
s=json.loads((W/'tree-refinement-state.json').read_text())
assert s['pr']==2443 and s['lap_owned']
env=dict(os.environ)
for key in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(key,None)
env['PATH']='/workspace/work/node22/bin:'+env['PATH']
def git(*args):return subprocess.check_output(['git',*args],cwd=R,env=env,text=True).strip()
pr=read('repos/kevinrhaas/chicago/pulls/2443')
assert pr['state']=='open' and not pr['draft'] and pr['head']['sha']==p['head']
assert pr['base']['ref']=='dev' and pr['mergeable'] is False and pr['mergeable_state']=='dirty'
assert git('ls-remote','origin',s['lap_marker_ref']).split()[0]==s['lap_marker_oid']
status=subprocess.run(['node','tools/ticket.mjs','lap','2443','--status'],cwd=A,env=env,capture_output=True,text=True)
assert status.returncode==3 and status.stdout.strip().endswith(s['lap_status'].strip().split(' — ')[-1])
target=W/'tree-refinement-h3-official-lap-handoff.json';assert not target.exists()
prior=read('repos/kevinrhaas/chicago/actions/workflows/chicago-4d-pr-lap.yml/runs?event=workflow_dispatch&per_page=100')
receipt={'pr':2443,'from_head':p['head'],'dev_at_handoff':git('ls-remote','origin','refs/heads/dev').split()[0],
         'own_marker':s['lap_marker_oid'],'before_run_ids':[x['id'] for x in prior['workflow_runs']],
         'previous_complete_native':'tree-refinement-final-native-qualification.json','previous_complete_visuals':'tree-refinement-final-visual-qualification.json',
         'scope':'Official current-Dev integration. H2 qualification remains labelled H2. The new source requires fresh qualification before merge.',
         'requested_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'accepted':False}
target.write_text(json.dumps(receipt,indent=2)+'\n')
released=subprocess.run(['node','tools/ticket.mjs','lap','2443','--release'],cwd=A,env=env,capture_output=True,text=True)
(W/'tree-refinement-h3-official-lap-release.log').write_text(released.stdout+released.stderr)
assert released.returncode==0,released.stdout+released.stderr
assert not git('ls-remote','origin',s['lap_marker_ref'])
s.update(lap_owned=False,stage='Official H3 current-Dev integration requested; reclaim immediately after its result')
(W/'tree-refinement-state.json').write_text(json.dumps(s,indent=2)+'\n')
request=urllib.request.Request('https://api.github.com/repos/kevinrhaas/chicago/actions/workflows/chicago-4d-pr-lap.yml/dispatches',
 data=json.dumps({'ref':s['branch'],'inputs':{'only':'2443'}}).encode(),method='POST',headers={'Accept':'application/vnd.github+json','Content-Type':'application/json'})
with urllib.request.urlopen(request,timeout=30) as response:assert response.status==204
receipt['accepted']=True;target.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
