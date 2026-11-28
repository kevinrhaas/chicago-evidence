"""Index current-head automatic and explicitly accepted workflow runs."""
import datetime,json
from pathlib import Path
from tree_refinement_h3_source import load,W
from vegetation_github_api_read import read
p=load();path=W/'tree-refinement-h3-push-dispatch.json';push=json.loads(path.read_text());assert push['head']==p['head']
data=read('repos/kevinrhaas/chicago/actions/runs?head_sha='+p['head']+'&per_page=100');assert data['total_count']<=100
runs=[r for r in data['workflow_runs'] if r['head_sha']==p['head'] and r['head_branch']==push['branch']]
automatic={'chicago-4d-check.yml':'native','chicago-4d-moving-frames.yml':'moving_upload','chicago-4d-humans.yml':'portable_humans','chicago-4d-pr-stuck.yml':'stuck_report','chicago-4d-bake.yml':'content_build'}
ci={x['name']:x['run_id'] for x in push['dispatches'] if x.get('accepted') and x.get('run_id')}
for file,name in automatic.items():
 candidates=[r for r in runs if r['path']=='.github/workflows/'+file and r['event'] in ('pull_request','push')]
 if candidates:ci[name]=max(candidates,key=lambda x:(x['created_at'],x['run_attempt']))['id']
push['ci_runs']=ci;path.write_text(json.dumps(push,indent=2)+'\n')
byid={r['id']:r for r in runs};rows={}
for name,run_id in ci.items():
 r=byid.get(run_id) or read('repos/kevinrhaas/chicago/actions/runs/'+str(run_id))
 assert r['head_sha']==p['head'] and r['head_branch']==push['branch']
 rows[name]={k:r[k] for k in ['id','head_sha','head_branch','name','path','event','status','conclusion','run_attempt','html_url']}
out={'head':p['head'],'tree':p['tree'],'pr':2443,'missing_required_automatic':sorted({'native','moving_upload'}-ci.keys()),'runs':rows,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h3-final-ci-index.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
