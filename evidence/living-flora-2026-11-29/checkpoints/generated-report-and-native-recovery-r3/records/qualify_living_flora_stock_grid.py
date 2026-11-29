"""Qualify all original stock report artifacts and label held/unheld timings honestly."""
import datetime,hashlib,json,re
from pathlib import Path
from living_flora_source import load,W
from vegetation_pr_final_grid import qualify as grid
from vegetation_stock_frame_budget_audit import qualify as audit
from qualify_living_flora_native import plain
p=load();proof=json.loads((W/'living-flora-final-integration-proof.json').read_text())
assert proof['complete'] and proof['final_head']==p['head'] and proof['final_tree']==p['tree'] and proof['pr']==p['pr']
q=grid('living-flora');a=audit('living-flora');assert q['head']==p['head']
memory=[];logs=[]
if q['complete']:
 for row in q['reports']:
  name=row['name']
  job_id=row['job_id'];file=W/'living-flora-final-ci/jobs/standard_grid'/str(job_id)/'job.log'
  raw=file.read_text(errors='replace');text=plain(raw)
  checkout=re.findall(r'\[command\].*git log -1 --format=%H\n([0-9a-f]{40})\s*\n',text)
  assert checkout==[p['head']],(name,checkout)
  if name.startswith('still-frame-'):
   command=f'node tools/measure_still_frame.mjs --gate --only {name.removeprefix("still-frame-")} --json {name}.json'
  elif name=='memory-1835-self-test':command=f'node tools/measure_memory.mjs --self-test --json {name}.json'
  else:
   _,year,profile=name.split('-',2)
   command=f'node tools/measure_memory.mjs --gate --year {year} --only {profile} --json {name}.json'
  assert command in text,(name,'original invocation missing')
  assert p['head'][:8] in text,(name,'published build missing')
  logs.append({'name':name,'job_id':job_id,'actual_checkout':checkout[0],'original_command':command,'log_sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
  if not name.startswith('memory-'):continue
  report=json.loads((W/'living-flora-final-ci/grid'/name/(name+'.json')).read_text())
  assert report['measured']['build']==p['head'][:8],name
  assert report['rows'] and all(x.get('errors',[])==[] for x in report['rows']),name
  memory.append({'name':name,'build':report['measured']['build'],'machine':report['measured']['machine'],'rows':len(report['rows'])})
 assert len(memory)==13
out={'complete':q['complete'] and a['complete_audit'],'head':p['head'],'source_tree':p['tree'],'pr':p['pr'],'stock_reports':q,'original_frame_policy':a,'memory_source_bindings':memory,'original_job_log_bindings':logs,'scope':'Original stock invocations and limits. Unregistered-CPU timings remain unheld measurements under the existing warning policy; no registered-budget pass is inferred for them.','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'living-flora-final-stock-grid-qualification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'complete':out['complete'],'head':p['head'],'reports':len(q['reports']),'missing_reports':q['missing_reports'],'all_six_timing_rows_have_registered_limits':a['all_six_frame_rows_have_registered_limits'],'unheld_rows':len(a['unheld_rows'])}))
raise SystemExit(0 if out['complete'] else 1)
