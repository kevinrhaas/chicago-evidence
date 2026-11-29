"""Index current-head automatic and explicitly accepted workflow runs."""
import datetime,json
from pathlib import Path
from living_flora_source import load,W
from vegetation_github_api_read import read
p=load();path=W/'living-flora-push-dispatch.json';push=json.loads(path.read_text())
assert push['head']==p['head'] and push['pr']==p['pr'] and push['branch']==p['branch'] and push['pushed']
accepted=[x for x in push['dispatches'] if x.get('accepted') and x.get('run_id')]
assert len({x['name'] for x in accepted})==len(accepted) and len({x['run_id'] for x in accepted})==len(accepted)
data=read('repos/kevinrhaas/chicago/actions/runs?head_sha='+p['head']+'&per_page=100');assert data['total_count']<=100
runs=[r for r in data['workflow_runs'] if r['head_sha']==p['head'] and r['head_branch']==push['branch']]
automatic={'chicago-4d-check.yml':'native','chicago-4d-moving-frames.yml':'moving_upload','chicago-4d-humans.yml':'portable_humans','chicago-4d-pr-stuck.yml':'stuck_report','chicago-4d-bake.yml':'content_build'}
ci={x['name']:x['run_id'] for x in accepted}
for file,name in automatic.items():
 candidates=[r for r in runs if r['path']=='.github/workflows/'+file and r['event'] in ('pull_request','push')]
 if candidates:ci[name]=max(candidates,key=lambda x:(x['created_at'],x['run_attempt']))['id']
push['ci_runs']=ci;path.write_text(json.dumps(push,indent=2)+'\n')
byid={r['id']:r for r in runs};rows={}
for name,run_id in ci.items():
 r=byid.get(run_id) or read('repos/kevinrhaas/chicago/actions/runs/'+str(run_id))
 assert r['head_sha']==p['head'] and r['head_branch']==push['branch']
 rows[name]={k:r[k] for k in ['id','head_sha','head_branch','name','path','event','status','conclusion','run_attempt','html_url']}
retired=[]
for item in push.get('retired_dispatch_runs',[]):
 proof=json.loads((W/item['receipt']).read_text());assert proof['pr']==p['pr'] and proof['head']==p['head'] and proof['run_id']==item['run_id']
 assert proof.get('cancel_accepted') or proof.get('already_completed')=='success'
 r=byid.get(item['run_id']) or read('repos/kevinrhaas/chicago/actions/runs/'+str(item['run_id']))
 assert r['head_sha']==p['head'] and r['head_branch']==push['branch'] and r['path']=='.github/workflows/chicago-4d-smoke.yml' and r['event']=='workflow_dispatch'
 jobs=read('repos/kevinrhaas/chicago/actions/runs/'+str(r['id'])+'/jobs?per_page=100')
 folder=W/'living-flora-final-ci/retired-dispatches'/str(r['id']);folder.mkdir(parents=True,exist_ok=True)
 (folder/'run.json').write_text(json.dumps(r,indent=2)+'\n');(folder/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
 retired.append({**{k:r[k] for k in ['id','head_sha','head_branch','path','event','status','conclusion','html_url']},'folder':str(folder),'retirement_receipt':item['receipt'],'counts_as_release_coverage':False})
retired_ids={r['id'] for r in retired}
extras=[{k:r[k] for k in ['id','head_sha','head_branch','path','event','status','conclusion','html_url']} for r in runs if r['event']=='workflow_dispatch' and r['path'] in ('.github/workflows/chicago-4d-smoke.yml','.github/workflows/chicago-4d-frame-time.yml') and r['id'] not in ci.values() and r['id'] not in retired_ids]
out={'head':p['head'],'tree':p['tree'],'pr':p['pr'],'missing_required_automatic':sorted({'native','moving_upload'}-ci.keys()),'unaccounted_dispatch_runs':extras,'retired_dispatch_runs':retired,'runs':rows,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'living-flora-final-ci-index.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
