"""Bind retained decoded transcripts to current raw job identities and qualifiers."""
import datetime,hashlib,json,shutil
from pathlib import Path
from tree_refinement_h3_source import load,W
p=load();plan=json.loads((W/'tree-refinement-h3-ci-retention-plan.json').read_text());assert plan['head']==p['head']
root=W/'tree-refinement-h3-final-ci';rows=[]
smokes={'desktop_13','phone_1to5','phone_6to10','phone_11to15','desktop_1to4','desktop_5','desktop_6to10','desktop_11to12_14to15'}
for row in plan['jobs']:
 log=Path(row['log'])
 if not log.exists():continue
 digest=hashlib.sha256(log.read_bytes()).hexdigest();job=json.loads((Path(row['folder'])/'job.json').read_text())
 assert job['id']==row['job_id'] and job['run_id']==row['run_id'] and job['head_sha']==p['head']
 if row['canonical_folder']:
  out=Path(row['canonical_folder']);shutil.copy2(log,out/'job.log')
 if row['name'] in smokes:
  assert job['name']=='smoke'
  shutil.copy2(log,root/(row['name']+'.log'))
  (root/(row['name']+'.json')).write_text(json.dumps({'head':p['head'],'run_id':row['run_id'],'job_id':row['job_id'],'job_metadata':str(Path(row['folder'])/'job.json'),'conclusion':job['conclusion'],'log_sha256':digest},indent=2)+'\n')
 rows.append({'name':row['name'],'job_id':row['job_id'],'run_id':row['run_id'],'conclusion':job['conclusion'],'log':str(log),'log_sha256':digest})
out={'head':p['head'],'retained_logs':rows,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h3-ci-retention-progress.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'head':p['head'],'retained_logs':len(rows)}))
