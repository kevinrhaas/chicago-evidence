"""Original supported preflight partition after the fully qualified manual commit."""
import datetime, hashlib, json, os, re, shutil, signal, subprocess, time
from pathlib import Path
W=Path('/workspace/work');R=W/'living-flora';A=R/'chicago/4d'
active=json.loads((W/'living-flora-request.json').read_text())
candidate=json.loads((W/active['candidate_source']).read_text())
native_path=W/active['native_qualification']
manual_name=active.get('manual_commit_receipt','living-flora-manual-commit-receipt.json')
prefix_name=active.get('preflight_prefix','living-flora-final-preflight-part2of32')
receipt_name=active.get('preflight_receipt',prefix_name+'.json')
assert all(isinstance(n,str) and re.fullmatch(r'living-flora-[a-z0-9-]+\.json',n) for n in (manual_name,receipt_name))
assert isinstance(prefix_name,str) and re.fullmatch(r'living-flora-[a-z0-9-]+',prefix_name)
native=json.loads(native_path.read_text());manual=json.loads((W/manual_name).read_text())
assert native['complete'] and native['complete_before_manual_commit'] and native['coverage32']==[1]*32
assert manual['complete'] and manual['tree']==candidate['candidate_tree'] and manual['parent']==candidate['head_before_commit']
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env.update(PATH='/tmp/tree-refinement-packages/usr/bin:/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+env['PATH'],NODE_PATH='/workspace/work/node22/lib/node_modules',NPM_CONFIG_PREFIX='/workspace/work/node22',C4D_GATE_REQUIRE_READERS='1',C4D_GATE_REQUIRE_BASE='1',CHECK_DRIVERS_STRICT='1',CHECK_JOBS='4',CHECK_PART='2/32',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',TMPDIR='/tmp/living-flora-native-tmp')
def digest(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert manual['native_qualification_sha256']==digest(native_path)
def git(*a):return subprocess.check_output(['git',*a],cwd=R,env=env,text=True).strip()
def source_ok():
    assert git('rev-parse','HEAD')==manual['head'] and git('rev-parse','HEAD^{tree}')==manual['tree']
    assert not git('status','--porcelain')
    for name,h in candidate['source_sha256'].items():assert digest(R/name)==h,name
source_ok();prefix=W/prefix_name;log=prefix.with_suffix('.log');receipt=W/receipt_name
outputs=[log,receipt,prefix.with_suffix('.timings')]+[W/(prefix.name+'-'+n+'.log') for n in ('check','cl','ids')]
assert all(not p.exists() and not p.is_symlink() for p in outputs),'Inspect an existing preflight attempt before retrying'
env['CHECK_TIMINGS']=str(prefix.with_suffix('.timings'))
start=time.monotonic();timed_out=False
with log.open('wb') as stream:
    child=subprocess.Popen(['bash','tools/preflight.sh'],cwd=A,env=env,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
    try:code=child.wait(timeout=590)
    except subprocess.TimeoutExpired:
        timed_out=True;os.killpg(child.pid,signal.SIGTERM)
        try:code=child.wait(timeout=5)
        except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
raw=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'));internal=[]
for name in ('check','cl','ids'):
    src=Path('/tmp')/f'preflight-{name}.log';dst=W/(prefix.name+'-'+name+'.log')
    if src.exists():shutil.copy2(src,dst);internal.append({'path':str(dst),'sha256':digest(dst)})
source_ok();good=code==0 and not timed_out and 'PREFLIGHT PASS' in raw and len(internal)==3
if good:
    original_check=re.sub(r'\x1b\[[0-9;]*m','',Path(internal[0]['path']).read_text(errors='replace'))
    assert re.search(r'^CHECK PASS — part 2/32: \d+ steps, none red\.$',original_check,re.M)
q={'complete':good,'kind':'preflight','part':'2/32','exit_code':code,'passed':good,'timed_out':timed_out,'seconds':round(time.monotonic()-start,2),'head':manual['head'],'tree':manual['tree'],'source_tree':manual['tree'],'log':str(log),'log_sha256':digest(log),'internal_logs':internal,'full_native_before_manual_commit':str(native_path),'full_native_qualification_sha256':digest(native_path),'source_guard_passed_before_and_after':True,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
receipt.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
raise SystemExit(0 if good else 1)
