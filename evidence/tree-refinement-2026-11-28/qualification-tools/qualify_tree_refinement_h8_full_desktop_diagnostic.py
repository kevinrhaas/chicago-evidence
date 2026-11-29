"""Qualify only this earlier-source diagnostic, preserving any negative verdict."""
import datetime,hashlib,json,re
from pathlib import Path
from vegetation_smoke_log_qualification import qualify_log
from qualify_tree_refinement_h7_native import plain
W=Path('/workspace/work');prefix='tree-refinement-h8-full-desktop1to4-diagnostic'
q=json.loads((W/(prefix+'-request.json')).read_text());run=json.loads((W/(prefix+'-run.json')).read_text());jobs=json.loads((W/(prefix+'-jobs.json')).read_text())
assert run['status']=='completed' and run['head_sha']==q['head'] and run['id']==q['run_id']
assert len(jobs['jobs'])==1 and all(r['status']=='completed' for r in jobs['jobs'])
job=jobs['jobs'][0];assert job['run_id']==q['run_id'] and job['head_sha']==q['head']
file=W/f'{prefix}-job-{job["id"]}.log';raw=file.read_text();text=plain(raw)
checkouts=re.findall(r'\[command\].*git log -1 --format=%H\n([0-9a-f]{40})\s*\n',text)
assert checkouts==[q['head']],('Actual checkout binding',checkouts)
result={'complete_original_run':True,'passed':False,'head':q['head'],'source_tree':q['source_tree'],
 'run_id':q['run_id'],'job_id':job['id'],'conclusion':run['conclusion'],'actual_checkout':checkouts[0],
 'log':str(file),'log_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'final_release_coverage':False,
 'scope':q['scope'],'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
if run['conclusion']=='success' and job['conclusion']=='success':
 try:result['original_smoke_result']=qualify_log(raw,'desktop','1-4');result['passed']=True
 except (AssertionError,ValueError) as error:result['qualification_error']=str(error)
else:result['negative_original_run_retained']=True
(W/(prefix+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result),flush=True)
