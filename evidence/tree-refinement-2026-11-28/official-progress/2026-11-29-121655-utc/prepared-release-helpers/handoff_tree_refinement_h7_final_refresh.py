"""Request one canonical refresh after the Native-qualified manual source save.

The caller marks the PR ready only when its exact head is still conflicting.
This script releases only our exact marker. It persists each mutation before
the one POST, then binds the accepted run without a duplicate dispatch.
"""
import datetime,json,os,subprocess,time,urllib.request
from tree_refinement_h9_manual_source import load,W,R
from vegetation_github_api_read import read

p=load();sfile=W/'tree-refinement-state.json';s=json.loads(sfile.read_text())
target=W/'tree-refinement-h7-final-refresh-request-2.json'
assert not target.exists(),'Reconcile the existing request; do not dispatch twice.'
assert s['pr']==2443 and s['head']==p['head'] and s['lap_owned']
env=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(name,None)
env['PATH']=str(W/'node22/bin')+':'+env['PATH']
def git(*args):return subprocess.check_output(['git',*args],cwd=R,env=env,text=True).strip()
pr=read('repos/kevinrhaas/chicago/pulls/2443')
assert pr['state']=='open' and not pr['draft'] and not pr['merged'] and pr['head']['sha']==p['head']
assert pr['mergeable'] is False and pr['mergeable_state']=='dirty','Keep a mergeable old head drafted and owned until its release proof is complete.'
assert git('ls-remote','origin','refs/heads/'+s['branch']).split()[0]==p['head']
assert git('ls-remote','origin',s['lap_marker_ref']).split()[0]==s['lap_marker_oid']
lap=subprocess.run(['node','tools/ticket.mjs','lap','2443','--status'],cwd=R/'chicago/4d',env=env,capture_output=True,text=True)
assert lap.returncode==3 and lap.stdout.strip().endswith(s['lap_status'].strip().split(' — ')[-1])
prior=read('repos/kevinrhaas/chicago/actions/workflows/chicago-4d-pr-lap.yml/runs?event=workflow_dispatch&per_page=100')
q={'pr':2443,'from_head':p['head'],'watch_from_head':p['head'],'manual_source': 'tree-refinement-h9-manual-source.json',
   'dev_at_request':git('ls-remote','origin','refs/heads/dev').split()[0],
   'inputs':{'ref':'dev','inputs':{'only':'2443'}},'owned_marker_before_release':s['lap_marker_oid'],
   'before_run_ids':[r['id'] for r in prior['workflow_runs']], 'accepted':False,'post_attempted':False,
   'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
   'scope':'Canonical current-Dev refresh after fully Native-qualified manual source. Earlier passes stay source-labelled; the new head requires fresh complete release gates.'}
def save():target.write_text(json.dumps(q,indent=2)+'\n')
save()
with (W/'tree-refinement-h7-final-refresh-own-lap-release.log').open('w') as out:
 subprocess.run(['node','tools/ticket.mjs','lap','2443','--release'],cwd=R/'chicago/4d',env=env,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=120)
assert not git('ls-remote','origin',s['lap_marker_ref'])
q['own_marker_released']=True;save()
s.update(lap_owned=False,official_lap_retry=target.name,stage='Canonical final refresh requested; restore draft and take a fresh free own lap after its actual push')
sfile.write_text(json.dumps(s,indent=2)+'\n')
q['post_attempted']=True;save()
req=urllib.request.Request('https://api.github.com/repos/kevinrhaas/chicago/actions/workflows/chicago-4d-pr-lap.yml/dispatches',data=json.dumps(q['inputs']).encode(),method='POST',headers={'Accept':'application/vnd.github+json','Content-Type':'application/json'})
with urllib.request.urlopen(req,timeout=30) as response:assert response.status==204
q['accepted']=True;save()
for attempt in range(25):
 rows=read('repos/kevinrhaas/chicago/actions/workflows/chicago-4d-pr-lap.yml/runs?event=workflow_dispatch&per_page=100')['workflow_runs']
 fresh=[r for r in rows if r['id'] not in q['before_run_ids'] and r['head_branch']=='dev']
 if fresh:
  assert len(fresh)==1,('Bind the actual accepted run before any retry',[r['id'] for r in fresh])
  r=fresh[0];q.update(run_id=r['id'],run_url=r['html_url'],workflow_head=r['head_sha']);save();break
 time.sleep(2)
else:raise RuntimeError('POST accepted; bind its run ID before any further dispatch.')
print(json.dumps({k:v for k,v in q.items() if k!='before_run_ids'}),flush=True)
