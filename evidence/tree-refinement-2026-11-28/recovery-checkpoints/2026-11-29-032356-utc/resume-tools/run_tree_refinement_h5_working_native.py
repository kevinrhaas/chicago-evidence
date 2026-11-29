"""Complete stock Native before the manual integration commit; preserve every refusal."""
import concurrent.futures,datetime,hashlib,json,os,queue,re,signal,subprocess,threading,time
from pathlib import Path
from tree_refinement_h4_source import load,W,R
p=load();sourcefile=W/'tree-refinement-h5-manual-working-preparation.json'
for attempt in range(180):
 source=json.loads(sourcefile.read_text())
 if source['canonical_prepare_complete']:break
 progress=W/'tree-refinement-h5-canonical-prepare-progress.json'
 if progress.exists():
  rows=json.loads(progress.read_text())['rows']
  if any(r['exit_code']!=0 or r['timed_out'] for r in rows):
   assert len(rows)==1 and rows[0]['timed_out'],'Actual canonical generation failure requires investigation'
   resume=W/'tree-refinement-h5-canonical-resume-progress.json'
   if resume.exists():
    assert all(r['exit_code']==0 and not r['timed_out'] for r in json.loads(resume.read_text())['rows']),'Canonical resume refused'
 time.sleep(10)
else:raise AssertionError('Canonical preparation is still pending; do not run an unprepared source')
tree=source['candidate_tree'];a=Path(source['workspace']);b=W/'tree-refinement-composition-native-b';roots=[a,b]
envbase=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):envbase.pop(k,None)
envbase['PATH']='/tmp/tree-refinement-packages/usr/bin:/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+envbase['PATH']
def git(root,*args):return subprocess.check_output(['git',*args],cwd=root,env=envbase,text=True).strip()
assert git(a,'rev-parse','HEAD')==p['head'] and git(a,'write-tree')==tree
alternates=b/'.git/objects/info/alternates';lines=alternates.read_text().splitlines();extra=str(a/'.git/objects')
if extra not in lines:alternates.write_text('\n'.join(lines+[extra])+'\n')
subprocess.run(['git','read-tree','--reset','-u',tree],cwd=b,env=envbase,check=True)
subprocess.run(['git','update-ref','refs/remotes/origin/dev',source['dev']],cwd=b,check=True)
subprocess.run(['bash','chicago/4d/tools/setup-merge-drivers.sh'],cwd=b,env=envbase,stdout=subprocess.DEVNULL,check=True)
# A publisher copies the tracked pre-fire mirror: each clone keeps private files.
for root in roots:
 for rel in git(root,'ls-files','site/pre-fire').splitlines():
  f=root/rel
  if f.is_file() and f.stat().st_nlink>1:
   tmp=f.with_name(f.name+'.h5-private');tmp.write_bytes(f.read_bytes());tmp.chmod(0o644);tmp.replace(f)
declared=[]
for line in (a/'chicago/4d/tools/check.sh').read_text().splitlines():
 m=re.match(r'^\s*(every_part\s+)?(step|selftest) ',line)
 if m:declared.append(bool(m[1]))
assert sum(declared)==3
def source_ok(root):
 assert git(root,'rev-parse','HEAD')==p['head']
 subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',tree],cwd=root,check=True)
 subprocess.run(['git','--no-optional-locks','diff','--quiet'],cwd=root,check=True)
 load()
for root in roots:source_ok(root)
outdir=W/'tree-refinement-h5-working-native';outdir.mkdir(exist_ok=True);assert not list(outdir.glob('part*.json'))
pending=queue.Queue()
# Split the known heavy first residue using supported partitions; all 32 residues remain covered once.
for part in [(1,32),(17,32)]+[(k,16) for k in range(2,17)]:pending.put(part)
stop=threading.Event();rows=[];lock=threading.Lock()
proof={'complete_preparation':True,'feature_head':p['head'],'feature_tree':p['tree'],'candidate_tree':tree,'dev':source['dev'],'workspaces':[str(r) for r in roots],'runtime_steps':len(declared),'every_part_steps':sum(declared),'declared_steps':len(declared)-sum(declared),'native_before_manual_integration_commit':True,'working_source_preparation':sourcefile.name,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h5-working-source.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof),flush=True)
def worker(root):
 env=dict(envbase);temp=Path('/tmp')/(root.name+'-h5-native-tmp');temp.mkdir(exist_ok=True)
 env.update(C4D_GATE_REQUIRE_READERS='1',C4D_GATE_REQUIRE_BASE='1',CHECK_DRIVERS_STRICT='1',CHECK_JOBS='2',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NODE_PATH='/workspace/work/node22/lib/node_modules',TMPDIR=str(temp))
 while not stop.is_set():
  try:k,n=pending.get_nowait()
  except queue.Empty:return
  part=f'{k}/{n}';prefix=outdir/f'part{k}of{n}';log=prefix.with_suffix('.log');assert not log.exists();source_ok(root)
  env['CHECK_TIMINGS']=str(prefix.with_suffix('.timings'));started=time.monotonic();timed_out=False
  print(json.dumps({'started':part,'workspace':str(root)}),flush=True)
  with log.open('wb') as out:
   child=subprocess.Popen(['bash','tools/check.sh','--part',part],cwd=root/'chicago/4d',env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
   try:code=child.wait(timeout=590)
   except subprocess.TimeoutExpired:
    timed_out=True;os.killpg(child.pid,signal.SIGTERM)
    try:code=child.wait(timeout=5)
    except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
  plain=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'));footer=re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$',plain,re.M)
  expected=sum(every or i%n==k-1 for i,every in enumerate(declared));passed=code==0 and footer==[(part,str(expected))] and 'CHECK FAIL —' not in plain
  source_ok(root)
  row={'feature_head':p['head'],'candidate_tree':tree,'dev':source['dev'],'workspace':str(root),'part':part,'exit_code':code,'passed':passed,'timed_out':timed_out,'seconds':round(time.monotonic()-started,2),'steps':int(footer[0][1]) if footer else None,'strict_real_readers':True,'strict_base':True,'stock_check_sha256':hashlib.sha256((root/'chicago/4d/tools/check.sh').read_bytes()).hexdigest(),'entire_index_and_tracked_source_preserved_before_and_after':True,'log':str(log),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
  prefix.with_suffix('.json').write_text(json.dumps(row,indent=2)+'\n')
  with lock:rows.append(row)
  print(json.dumps(row),flush=True)
  if not passed:
   if timed_out and n==16 and not re.search(r'^\s*(?:FAIL|CHECK FAIL)\b',plain,re.M):pending.put((k,32));pending.put((k+16,32))
   else:stop.set();raise RuntimeError(f'Inspect actual Native result {prefix}')
  pending.task_done()
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 futures=[pool.submit(worker,root) for root in roots]
 for future in concurrent.futures.as_completed(futures):future.result()
assert pending.empty() and not stop.is_set();success=[r for r in rows if r['passed']]
coverage=[sum(i%int(r['part'].split('/')[1])==int(r['part'].split('/')[0])-1 for r in success) for i in range(32)]
assert coverage==[1]*32 and sum(r['steps'] for r in success)-(len(success)-1)*sum(declared)==len(declared)
for root in roots:source_ok(root)
result={**proof,'complete':True,'coverage32':coverage,'all32_residues_exactly_once':True,'unique_runtime_steps':len(declared),'parts':rows,'successful_bounded_invocations':len(success),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h5-working-native-qualification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='parts'}),flush=True)
