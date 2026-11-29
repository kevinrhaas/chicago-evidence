import datetime,json,sys
from pathlib import Path
w=Path('work/eye-realism');p=w/'published-ci-jobs.json';d=json.loads(p.read_text())
rows=json.loads(sys.argv[1]);by={r['id']:r for r in d['runs']}
for r in rows:
 assert len(r['jobs'])==1 and r['total_count']>=1
 if 'allJobs'in r:assert len(r['allJobs'])==r['total_count']
 j=r['jobs'][0]
 assert j['name']=='smoke' and j['run_id']==r['id'] and j['head_sha']==r['head']
 assert j['status']=='completed' and j['conclusion']=='success'
 by[r['id']]=r
d['runs']=list(by.values());d['at']=datetime.datetime.now(datetime.timezone.utc).isoformat()
p.write_text(json.dumps(d,indent=2)+'\n');print('Recorded',len(rows),'successful scopes; total',len(by))
