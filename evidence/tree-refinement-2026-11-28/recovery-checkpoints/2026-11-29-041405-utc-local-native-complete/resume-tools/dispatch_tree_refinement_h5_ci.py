"""Dispatch this qualified group's stock CI; never guess a workflow run's identity."""
import datetime,json,os,subprocess,time,urllib.request
from pathlib import Path
from vegetation_github_api_read import read

W=Path('/workspace/work');R=W/'tree-refinement-composition-native-a';A=R/'chicago/4d'
state=json.loads((W/'tree-refinement-state.json').read_text())
from tree_refinement_h5_source import load
proof=load()
plan=json.loads((W/'tree-refinement-h5-dispatch-plan.json').read_text())
head=proof['head'];branch=state['branch'];pr=state['pr']
assert pr==2443 and head==state['head'] and proof['feature_changes_preserved']
# The official lap's commit is verified here, while the independent Native CI,
# supported preflight and browser measurements run concurrently. All must pass
# on this exact tree before readiness or merge; earlier Native is never reused.
assert plan['branch']==branch and len(plan['dispatches'])==9
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env['PATH']='/workspace/work/node22/bin:'+env['PATH']
def remote_head():
 return subprocess.check_output(['git','ls-remote','origin','refs/heads/'+branch],cwd=R,env=env,text=True).split()[0]
assert remote_head()==head
lap=subprocess.run(['node','tools/ticket.mjs','lap',str(pr),'--status'],cwd=A,env=env,capture_output=True,text=True)
assert lap.returncode==3 and state['owner']+' ' in lap.stdout,'A live owned lap is required'
assert lap.stdout.strip().endswith(state['lap_status'].strip().split(' — ')[-1])
assert subprocess.check_output(['git','ls-remote','origin',state['lap_marker_ref']],cwd=R,env=env,text=True).split()[0]==state['lap_marker_oid']
p=read('repos/kevinrhaas/chicago/pulls/2443');assert p['draft'] and p['head']['sha']==head
target=W/'tree-refinement-h5-push-dispatch.json'
if target.exists():
 receipt=json.loads(target.read_text());assert receipt['head']==head and receipt['pr']==pr
else:
 receipt={'head':head,'branch':branch,'pr':pr,'pushed':True,'plan':'tree-refinement-h5-dispatch-plan.json','dispatches':[]}
def save():target.write_text(json.dumps(receipt,indent=2)+'\n')
def runs(workflow):
 data=read('repos/kevinrhaas/chicago/actions/workflows/'+workflow+'/runs?head_sha='+head+'&event=workflow_dispatch&per_page=100')
 assert data['total_count']<=100
 return {x['id']:x for x in data['workflow_runs'] if x['head_sha']==head and x['head_branch']==branch}
for row in plan['dispatches']:
 assert row['workflow'] in ('chicago-4d-smoke.yml','chicago-4d-frame-time.yml')
 assert row['input']['ref']==branch
 prior=next((x for x in receipt['dispatches'] if x['name']==row['name']),None)
 if prior:
  assert prior.get('run_id') and prior.get('accepted'),'Reconcile an uncertain prior request before retrying'
  continue
 assert remote_head()==head
 before=set(runs(row['workflow']))
 item={**row,'before_run_ids':sorted(before),'requested_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'accepted':False}
 receipt['dispatches'].append(item);save()
 request=urllib.request.Request('https://api.github.com/repos/kevinrhaas/chicago/actions/workflows/'+row['workflow']+'/dispatches',data=json.dumps(row['input']).encode(),method='POST',headers={'Accept':'application/vnd.github+json','Content-Type':'application/json'})
 # One request, no automatic POST retries. A lost response is reconciled before retrying.
 with urllib.request.urlopen(request,timeout=30) as response:assert response.status==204
 item['accepted']=True;save()
 for attempt in range(20):
  current=runs(row['workflow']);new=set(current)-before
  if new:
   assert len(new)==1,('Ambiguous new runs',row['name'],sorted(new))
   run=current[next(iter(new))];item.update(run_id=run['id'],html_url=run['html_url'],created_at=run['created_at']);save();break
  time.sleep(2)
 else:raise RuntimeError('Accepted dispatch needs run-ID reconciliation: '+row['name'])
 print(json.dumps({'dispatched':row['name'],'run_id':item['run_id'],'head':head}),flush=True)
receipt['complete_dispatches']=True;save()
print('All nine stock workflow dispatches are bound to this exact qualified head.',flush=True)
