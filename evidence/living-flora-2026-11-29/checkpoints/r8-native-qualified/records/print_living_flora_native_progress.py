"""Read-only compact status for the active exact-source original Native gate."""
import datetime,json,os
from pathlib import Path
W=Path('/workspace/work')
active=json.loads((W/'living-flora-request.json').read_text())
pin=json.loads((W/active['candidate_source']).read_text())
prefix=active['native_qualification'].removesuffix('-qualification.json')
progress=W/(prefix+'-progress.json');qualification=W/active['native_qualification']
d=json.loads(progress.read_text()) if progress.exists() else {'parts':[],'pending':[]}
assert not d.get('source_tree') or d['source_tree']==pin['candidate_tree']
good=[r for r in d['parts'] if r['passed']]
driver=W/active.get('native_driver',prefix+'-driver.log')
events=[]
if driver.exists():
    for line in driver.read_text(errors='replace').splitlines():
        try:events.append(json.loads(line))
        except ValueError:pass
current=next((x['started'] for x in reversed(events) if 'started' in x),None)
q=json.loads(qualification.read_text()) if qualification.exists() else None
latest=d['parts'][-1] if d['parts'] else {}
failed=bool(driver.exists() and 'Traceback (most recent call last):' in driver.read_text(errors='replace') and not (q and q['complete']))
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
     'source_tree':pin['candidate_tree'],'passed_parts':len(good),
     'unique_checks':sum(r['steps'] for r in good)-max(0,len(good)-1)*pin['every_part_steps'],
     'total_checks':pin['runtime_steps'],'current_part':current,
     'complete':bool(q and q['complete']),'stopped_on_failure':failed,
     'latest_finished_part':latest.get('part'),'latest_finished_passed':latest.get('passed'),
     'free_bytes':{p:os.statvfs(p).f_bavail*os.statvfs(p).f_frsize for p in ('/workspace','/tmp','/dev/shm')}}
print(json.dumps(out))
