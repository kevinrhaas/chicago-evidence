"""Dispatch unchanged stock release workflows once, with guarded source and intent receipts."""
import datetime, json, os, subprocess, time, urllib.request
from living_flora_source import load, W, R, A
from vegetation_github_api_read import read
p=load();head=p['head'];branch=p['branch'];pr=p['pr']
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env.update(PATH='/workspace/work/node22/bin:'+env['PATH'])
plan=json.loads((W/'living-flora-dispatch-plan.json').read_text())
assert plan['branch']==branch and len(plan['dispatches'])==9
def remote():return subprocess.check_output(['git','ls-remote','origin','refs/heads/'+branch],cwd=R,env=env,text=True).split()[0]
assert remote()==head
meta=read(f'repos/kevinrhaas/chicago/pulls/{pr}')
assert meta['draft'] and meta['head']['sha']==head and meta['head']['ref']==branch and meta['base']['ref']=='dev'
lap=subprocess.run(['node','tools/ticket.mjs','lap',str(pr),'--status'],cwd=A,env=env,capture_output=True,text=True)
assert lap.returncode==3 and p['lap_owner'] in lap.stdout,'A current owned PR lap is required'
marker=p['lap_marker_ref']
assert subprocess.check_output(['git','ls-remote','origin',marker],cwd=R,env=env,text=True).split()[0]==p['lap_marker_oid']
target=W/'living-flora-push-dispatch.json'
if target.exists():
    receipt=json.loads(target.read_text());assert receipt['head']==head and receipt['pr']==pr
else:receipt={'head':head,'tree':p['tree'],'branch':branch,'pr':pr,'pushed':True,'plan':'living-flora-dispatch-plan.json','dispatches':[],'complete_dispatches':False}
def save():target.write_text(json.dumps(receipt,indent=2)+'\n')
def runs(workflow):
    data=read('repos/kevinrhaas/chicago/actions/workflows/'+workflow+'/runs?head_sha='+head+'&event=workflow_dispatch&per_page=100')
    assert data['total_count']<=100
    return {r['id']:r for r in data['workflow_runs'] if r['head_sha']==head and r['head_branch']==branch}
for row in plan['dispatches']:
    assert row['workflow'] in ('chicago-4d-smoke.yml','chicago-4d-frame-time.yml') and row['input']['ref']==branch
    prior=next((r for r in receipt['dispatches'] if r['name']==row['name']),None)
    if prior:
        assert prior.get('accepted') and prior.get('run_id'),'Reconcile uncertain prior POST before retrying'
        continue
    assert remote()==head;before=set(runs(row['workflow']))
    item={**row,'before_run_ids':sorted(before),'requested_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'accepted':False}
    receipt['dispatches'].append(item);save()
    request=urllib.request.Request('https://api.github.com/repos/kevinrhaas/chicago/actions/workflows/'+row['workflow']+'/dispatches',data=json.dumps(row['input']).encode(),method='POST',headers={'Accept':'application/vnd.github+json','Content-Type':'application/json'})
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
print('All nine original stock workflow dispatches bound to the guarded head.',flush=True)
