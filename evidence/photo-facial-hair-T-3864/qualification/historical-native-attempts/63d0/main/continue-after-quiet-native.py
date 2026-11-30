"""Resume both original lanes immediately after the isolated drape scope passes."""
import datetime,hashlib,json,subprocess,time
from pathlib import Path
app=Path('/workspace/work/chicago-historical-photo-deployment/chicago/4d')
w=app/'work/facial-hair-eyelids-3864'
tree=json.loads((w/'frozen.json').read_text())['tree']
plan=json.loads((w/'qualification-plan.json').read_text())
k,n=plan['quietFirst'].split('/')
receipt=w/f'native-{k}-of{n}.json'
while True:
    try:
        first=json.loads(receipt.read_text())
        break
    except (FileNotFoundError,json.JSONDecodeError):
        time.sleep(5)
assert first['source_tree']==tree and first['cap_seconds']==600 and first['jobs']==1
assert first['passed'] and first['exit_code']==0,'Isolated original drape scope failed; inspect before continuing.'
for key in ['log','timings']:
    assert hashlib.sha256(Path(first[key]).read_bytes()).hexdigest()==first[key+'_sha256']
print('QUIET_ORIGINAL_PASS',plan['quietFirst'],first['seconds'],flush=True)
processes={};streams={}
for lane in ['main','aux']:
    streams[lane]=(w/f'native-{lane}-lane.log').open('w')
    processes[lane]=subprocess.Popen(['python3',str(w/'resume-native-lane.py'),lane],cwd=app,stdout=streams[lane],stderr=subprocess.STDOUT)
stopped=False
while True:
    status={lane:process.poll()for lane,process in processes.items()}
    row={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceTree':tree,'quietScopePassed':True,'lanes':{lane:{'pid':processes[lane].pid,'exit':value}for lane,value in status.items()}}
    (w/'native-run-status.json').write_text(json.dumps(row,indent=2)+'\n')
    if not stopped and any(value is not None and value!=0 for value in status.values()):
        (w/'PAUSE').write_text('A source lane failed. Preserve current scope and stop before the next original partition.\n')
        print('LANE_FAILURE_STOP_AFTER_ACTIVE_SCOPE',status,flush=True);stopped=True
    if all(value is not None for value in status.values()):
        break
    time.sleep(10)
for stream in streams.values():stream.close()
assert all(value==0 for value in status.values()),status
with (w/'full-native-verification.log').open('w')as output:
    subprocess.run(['python3',str(w/'verify-full-gate.py')],cwd=app,stdout=output,stderr=subprocess.STDOUT,check=True)
proof=json.loads((w/'complete-native-gate.json').read_text())
assert proof['all_original_checks_passed'] and proof['source_tree']==tree and proof['source_declarations']==plan['declarations']
print('ALL_ORIGINAL_NATIVE_PASS',proof['source_declarations'],tree,'scopes',len(proof['parts']),flush=True)
