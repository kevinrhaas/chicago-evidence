"""Run one unchanged, capped native partition against the frozen eye candidate."""
import datetime, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path

APPS={'main':Path('/workspace/work/chicago-historical-photo-deployment/chicago/4d'),
      'aux':Path('/workspace/work/photo-qual-a/chicago/4d')}
TREE=json.loads(Path('/workspace/work/chicago-historical-photo-deployment/chicago/4d/work/facial-hair-eyelids-3864/frozen.json').read_text())['tree']
if Path('/workspace/work/chicago-historical-photo-deployment/chicago/4d/work/facial-hair-eyelids-3864/PAUSE').exists():
 print('Native queue paused by the coordinator before the next original partition.',flush=True);sys.exit(75)
app=APPS[sys.argv[1]]; scope=sys.argv[2]; k,n=map(int,scope.split('/'))
assert 1<=k<=n<=32
routing=Path('/workspace/work/chicago-historical-photo-deployment/chicago/4d/work/facial-hair-eyelids-3864/NATIVE_16_LANE')
assigned=routing.read_text().strip() if routing.exists() else 'main'
assert assigned in ['main','aux']
if scope=='16/16' and sys.argv[1]!=assigned:
 print('Final16/16 scope is assigned to the other identical owned checkout; the full-gate verifier requires its actual passing receipt.',flush=True);sys.exit(0)
def frozen():
 subprocess.run(['git','diff','--quiet'],cwd=app,check=True)
 assert subprocess.check_output(['git','write-tree'],cwd=app,text=True).strip()==TREE
frozen()
out=app/'work/facial-hair-eyelids-3864';out.mkdir(exist_ok=True)
refinement=Path('/workspace/work/chicago-historical-photo-deployment/chicago/4d/work/facial-hair-eyelids-3864/native-refinement-plan.json')
if refinement.exists():
 plan=json.loads(refinement.read_text());assert plan['sourceTree']==TREE
 if scope in plan['refineBeforeRunning']:
  assert n==16
  for child in [f'{k}/32',f'{k+16}/32']:
   ck,cn=map(int,child.split('/'));prior=out/f'native-{ck}-of{cn}.json'
   if prior.exists():
    row=json.loads(prior.read_text())
    assert row['source_tree']==TREE and row['passed'] and row['exit_code']==0 and row['cap_seconds']==600 and row['required_readers_and_base']
    for field in ['log','timings']:assert hashlib.sha256(Path(row[field]).read_bytes()).hexdigest()==row[field+'_sha256']
   else:
    print('Original native refinement',scope,'->',child,flush=True)
    r=subprocess.run([sys.executable,str(Path(__file__).resolve()),sys.argv[1],child])
    if r.returncode:raise SystemExit(r.returncode)
  frozen();raise SystemExit(0)
stem=f'native-{k}-of{n}';log=out/(stem+'.log');timings=out/(stem+'-timings.tsv');receipt=out/(stem+'.json')
assert not log.exists() and not timings.exists() and not receipt.exists()
env=dict(os.environ)
# Inherit the current verified cloud GitHub credential.
env.update(PATH='/workspace/work/chicago-historical-photo-deployment/chicago/4d/work/facial-hair-eyelids-3864/bc/local/usr/bin:/workspace/chicago/chicago/4d/work/node22/node_modules/node/bin:'+env['PATH'],CHECK_JOBS=os.environ.get('PHOTO_NATIVE_JOBS', '3' if sys.argv[1]=='main' else '2'),
 C4D_GATE_REQUIRE_READERS='1',C4D_GATE_REQUIRE_BASE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',CHECK_TIMINGS=str(timings))
catalog=json.loads(Path('/workspace/work/chicago-historical-photo-deployment/chicago/4d/work/facial-hair-eyelids-3864/step-catalog.json').read_text())
if any('test_human_drape.mjs' in row['command'] and (row['every_part'] or (row['ordinal']-1)%n==k-1) for row in catalog['steps']):env['CHECK_JOBS']='1'
start=time.monotonic();began=datetime.datetime.now(datetime.timezone.utc).isoformat()
with log.open('w') as f:
 f.write('Photo likeness candidate tree: '+TREE+'\n');f.flush()
 result=subprocess.run(['timeout','--kill-after=15s','600s','bash','tools/check.sh','--part',scope],cwd=app,env=env,stdout=f,stderr=subprocess.STDOUT)
# A timeout can leave the original harness's detached workers alive. Stop only
# descendants carrying THIS exact owned timing path before a refined scope runs.
if result.returncode==124:
 for proc in Path('/proc').iterdir():
  if not proc.name.isdigit():continue
  try:
   entries=proc.joinpath('environ').read_bytes().split(b'\0')
   if ('CHECK_TIMINGS='+str(timings)).encode() in entries:
    os.kill(int(proc.name),9)
  except (FileNotFoundError,PermissionError,ProcessLookupError):pass
frozen();text=re.sub(r'\x1b\[[0-9;]*m','',log.read_text())
passed=result.returncode==0 and bool(re.search(rf'^CHECK PASS — part {k}/{n}: \d+ steps, none red\.$',text,re.M))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r={'part':scope,'app':str(app),'source_tree':TREE,'tree_after':TREE,'began':began,'seconds':round(time.monotonic()-start,2),
   'exit_code':result.returncode,'passed':passed,'cap_seconds':600,'jobs':int(env['CHECK_JOBS']),'required_readers_and_base':True,
   'log':str(log),'log_sha256':sha(log),'timings':str(timings),'timings_sha256':sha(timings),'check_sh_sha256':sha(app/'tools/check.sh')}
receipt.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)
sys.exit(0 if passed else result.returncode or 1)
