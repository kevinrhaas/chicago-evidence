"""Run one supported gate partition in the foreground and retain its real verdict."""
import datetime,hashlib,json,os,re,signal,subprocess,sys,time
from pathlib import Path
W=Path('/workspace/work'); R=W/'tree-refinement-official-current'; A=R/'chicago/4d'
kind,part=sys.argv[1:];assert kind in ('native','preflight')
k,n=map(int,part.split('/'));assert 1<=k<=n and n in (4,8,16,32)
from tree_refinement_h7_source import load
proof=load();proof['candidate_tree']=proof['tree']
assert kind=='preflight', 'Final Native is separately qualified from the actual required CI logs'
def digest(p):return hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def source_ok():
 for p,h in proof['source_sha256'].items():assert digest(R/p)==h,p
 for p in proof.get('source_absent',[]):assert not (R/p).exists(),p
 assert not subprocess.check_output(['git','diff','--name-only'],cwd=R).strip(),'unstaged drift'
source_ok();prefix=(proof.get('native_prefix', 'tree-refinement-h7-native') if kind=='native' else proof.get('preflight_prefix','tree-refinement-h7-preflight'))+f'-part{k}of{n}'
log=W/(prefix+'.log');receipt=W/(prefix+'.json');assert not log.exists() and not receipt.exists()
env=dict(os.environ)
for v in ('CHICAGO_TICKETS_DIR','GH_TOKEN','GITHUB_TOKEN'):env.pop(v,None)
env['PATH']='/tmp/tree-refinement-packages/usr/bin:/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+env.get('PATH','')
env.update(NPM_CONFIG_PREFIX='/workspace/work/node22',NODE_PATH='/workspace/work/node22/lib/node_modules',PW_EXECUTABLE='/workspace/work/pw-browsers/chromium-1194/chrome-linux/chrome')
env.update(C4D_GATE_REQUIRE_READERS='1',CHECK_JOBS='4',CHECK_DRIVERS_STRICT='1',CHECK_TIMINGS=str(W/(prefix+'.timings')))
env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
if kind=='preflight':env['CHECK_PART']=part;command=['bash','tools/preflight.sh']
else:command=['bash','tools/check.sh','--part',part]
start=time.monotonic();timed_out=False
with log.open('wb') as out:
 child=subprocess.Popen(command,cwd=A,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
 try:code=child.wait(timeout=590)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(child.pid,signal.SIGTERM)
  try:code=child.wait(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
raw=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
if kind=='preflight':
 import shutil
 for p in ['check','cl','ids']:
  f=Path('/tmp')/f'preflight-{p}.log'
  if f.exists():shutil.copy2(f,W/(prefix+'-'+p+'.log'))
 passed=code==0 and 'PREFLIGHT PASS' in raw
else:passed=code==0 and f'CHECK PASS — part {part}:' in raw and 'CHECK FAIL —' not in raw
source_ok();r={'kind':kind,'part':part,'exit_code':code,'passed':passed,'timed_out':timed_out,'elapsed_s':round(time.monotonic()-start,2),'source_tree':proof['candidate_tree'],'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),'source_sha256':proof['source_sha256'],'log':str(log),'log_sha256':digest(log),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
receipt.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({a:b for a,b in r.items() if a!='source_sha256'}),flush=True)
raise SystemExit(0 if passed else 1)
