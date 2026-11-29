"""Run the original failed full leg on pushed H8; never final-head coverage."""
import datetime,json,os,subprocess,time,urllib.request
from tree_refinement_h8_manual_source import load,W,R
from vegetation_github_api_read import read
p=load();target=W/'tree-refinement-h8-full-desktop1to4-diagnostic-request.json';assert not target.exists()
s=json.loads((W/'tree-refinement-state.json').read_text());env=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(name,None)
def remote(ref):return subprocess.check_output(['git','ls-remote','origin',ref],cwd=R,env=env,text=True).split()[0]
assert s['lap_owned'] and remote(s['lap_marker_ref'])==s['lap_marker_oid']
assert remote('refs/heads/'+s['branch'])==p['head']
pr=read('repos/kevinrhaas/chicago/pulls/2443');assert pr['draft'] and not pr['merged'] and pr['head']['sha']==p['head']
path='repos/kevinrhaas/chicago/actions/workflows/chicago-4d-smoke.yml/runs?head_sha='+p['head']+'&event=workflow_dispatch&per_page=100'
def runs():return {r['id']:r for r in read(path)['workflow_runs'] if r['head_sha']==p['head'] and r['head_branch']==s['branch']}
before=runs();q={'head':p['head'],'source_tree':p['tree'],'pr':2443,'workflow':'chicago-4d-smoke.yml',
 'inputs':{'ref':s['branch'],'inputs':{'viewport':'desktop','stage':'1-4'}},'before_run_ids':sorted(before),
 'post_attempted':False,'accepted':False,'final_release_coverage':False,
 'scope':'Original full previously failing desktop1–4 leg on pushed H8 while H9 document Native runs. Supporting diagnosis only; no later current-Dev release qualification.',
 'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def save():target.write_text(json.dumps(q,indent=2)+'\n')
save();q['post_attempted']=True;save()
request=urllib.request.Request('https://api.github.com/repos/kevinrhaas/chicago/actions/workflows/chicago-4d-smoke.yml/dispatches',data=json.dumps(q['inputs']).encode(),method='POST',headers={'Accept':'application/vnd.github+json','Content-Type':'application/json'})
with urllib.request.urlopen(request,timeout=30) as response:assert response.status==204
q['accepted']=True;save()
for attempt in range(25):
 current=runs();fresh=set(current)-set(before)
 if fresh:
  assert len(fresh)==1,('Reconcile accepted run identity before retrying',sorted(fresh))
  run=current[fresh.pop()];q.update(run_id=run['id'],run_url=run['html_url'],created_at=run['created_at']);save();break
 time.sleep(2)
else:raise RuntimeError('Accepted POST needs run-ID reconciliation; never duplicate')
print(json.dumps({k:v for k,v in q.items() if k!='before_run_ids'}),flush=True)
