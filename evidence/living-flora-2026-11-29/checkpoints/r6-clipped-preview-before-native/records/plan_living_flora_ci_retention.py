"""Retain complete raw job fields and plan connected-tool log downloads."""
import datetime,json,re
from pathlib import Path
from living_flora_source import load,W
from vegetation_github_api_read import read
p=load();index=json.loads((W/'living-flora-final-ci-index.json').read_text())
assert index['head']==p['head'] and index['tree']==p['tree'] and index['pr']==p['pr']
root=W/'living-flora-final-ci';root.mkdir(exist_ok=True);plan=[]
for name,run in index['runs'].items():
 assert re.fullmatch('[a-z0-9_]+',name) and run['head_sha']==p['head'] and run['head_branch']==p['branch']
 # The connector's normalized jobs omit head/ref and step timestamps. Preserve
 # the raw GitHub fields needed for source binding and the unmodified CI limit.
 data=read('repos/kevinrhaas/chicago/actions/runs/'+str(run['id'])+'/jobs?per_page=100');assert data['total_count']<=100
 for job in data['jobs']:
  assert job['run_id']==run['id'] and job['head_sha']==p['head'] and job['head_branch']==run['head_branch']
  folder=root/'jobs'/name/str(job['id']);folder.mkdir(parents=True,exist_ok=True)
  (folder/'job.json').write_text(json.dumps(job,indent=2)+'\n')
  match=re.fullmatch(r'gate part ([1-8])/8',job['name']) if name=='native' else None
  if match:
   canonical=root/'native-merge'/match[1];canonical.mkdir(parents=True,exist_ok=True)
   (canonical/'job.json').write_text(json.dumps(job,indent=2)+'\n')
  elif name=='native' and job['name']=='gate':canonical=root/'native-merge/gate';canonical.mkdir(parents=True,exist_ok=True);(canonical/'job.json').write_text(json.dumps(job,indent=2)+'\n')
  else:canonical=None
  plan.append({'name':name,'job_id':job['id'],'job_name':job['name'],'run_id':run['id'],'head':p['head'],'status':job['status'],'conclusion':job['conclusion'],'folder':str(folder),'log':str(folder/'job.log'),'canonical_folder':str(canonical) if canonical else None,'need_log':job['status']=='completed' and job['conclusion']!='skipped' and bool(job.get('steps')) and not (folder/'job.log').exists()})
for retired in index.get('retired_dispatch_runs',[]):
 folder=Path(retired['folder']);data=json.loads((folder/'jobs.json').read_text())
 for job in data['jobs']:
  assert job['run_id']==retired['id'] and job['head_sha']==p['head'] and job['head_branch']==retired['head_branch']
  outdir=folder/str(job['id']);outdir.mkdir(exist_ok=True);(outdir/'job.json').write_text(json.dumps(job,indent=2)+'\n')
  plan.append({'name':'retired_dispatch','retired_duplicate':True,'retirement_receipt':retired['retirement_receipt'],'job_id':job['id'],'job_name':job['name'],'run_id':job['run_id'],'head':p['head'],'status':job['status'],'conclusion':job['conclusion'],'folder':str(outdir),'log':str(outdir/'job.log'),'canonical_folder':None,'need_log':job['status']=='completed' and job['conclusion']!='skipped' and bool(job.get('steps')) and not (outdir/'job.log').exists()})
out={'head':p['head'],'tree':p['tree'],'pr':p['pr'],'jobs':plan,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'living-flora-ci-retention-plan.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'head':p['head'],'jobs':len(plan),'completed':sum(x['status']=='completed' for x in plan),'need_logs':[{'name':x['name'],'job_id':x['job_id'],'conclusion':x['conclusion']} for x in plan if x['need_log']]}))
