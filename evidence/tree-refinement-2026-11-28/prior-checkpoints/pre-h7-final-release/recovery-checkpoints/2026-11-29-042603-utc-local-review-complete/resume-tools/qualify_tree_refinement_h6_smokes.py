"""Require every stock published smoke section, both viewports, on this head."""
import datetime,hashlib,json,re
from pathlib import Path
from tree_refinement_h6_source import load,W
from vegetation_smoke_log_qualification import qualify_log
from qualify_tree_refinement_h6_native import plain
p=load();push=json.loads((W/'tree-refinement-h6-push-dispatch.json').read_text());plan=json.loads((W/'tree-refinement-h6-dispatch-plan.json').read_text());index=json.loads((W/'tree-refinement-h6-final-ci-index.json').read_text())
assert push['head']==index['head']==p['head'] and push['complete_dispatches']
assert len(push['dispatches'])==len(plan['dispatches'])==9
for expected,actual in zip(plan['dispatches'],push['dispatches']):
 assert expected['name']==actual['name'] and expected['input']==actual['input'] and actual['accepted']
smokes=[x for x in push['dispatches'] if x['workflow']=='chicago-4d-smoke.yml'];assert len(smokes)==8
for vp in ('desktop','mobile'):
 covered=[k for x in smokes if x['input']['inputs']['viewport']==vp for k in x['parts']];assert sorted(covered)==list(range(1,16)),vp
missing=[];rows=[];root=W/'tree-refinement-h6-final-ci'
for row in smokes:
 name=row['name'];log=root/(name+'.log');meta=root/(name+'.json');run=index['runs'].get(name)
 if not log.exists() or not meta.exists() or not run or run['status']!='completed':missing.append(name);continue
 assert run['conclusion']=='success' and run['id']==row['run_id']==push['ci_runs'][name]
 assert run['head_sha']==p['head'] and run['path']=='.github/workflows/chicago-4d-smoke.yml' and run['event']=='workflow_dispatch'
 bound=json.loads(meta.read_text());digest=hashlib.sha256(log.read_bytes()).hexdigest()
 assert bound['head']==p['head'] and bound['run_id']==row['run_id'] and bound['log_sha256']==digest and bound['conclusion']=='success'
 job=json.loads(Path(bound['job_metadata']).read_text());assert job['id']==bound['job_id'] and job['head_sha']==p['head'] and job['conclusion']=='success'
 raw=log.read_text(errors='replace');text=plain(raw)
 checkouts=re.findall(r'\[command\].*git log -1 --format=%H\n([0-9a-f]{40})\s*\n',text);assert checkouts==[p['head']],(name,'checkout binding',checkouts)
 result=qualify_log(raw,row['input']['inputs']['viewport'],row['input']['inputs']['stage'])
 rows.append({**result,'name':name,'run_id':row['run_id'],'job_id':bound['job_id'],'log':str(log),'log_sha256':digest})
out={'complete':not missing and len(rows)==8,'head':p['head'],'source_tree':p['tree'],'all15_sections_exactly_once_at_both_viewports':not missing and len(rows)==8,'passed_assertions':sum(x['passed_assertions'] for x in rows),'failed_assertions':0,'missing':missing,'reports':rows,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h6-final-smoke-qualification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='reports'}))
raise SystemExit(0 if out['complete'] else 1)
