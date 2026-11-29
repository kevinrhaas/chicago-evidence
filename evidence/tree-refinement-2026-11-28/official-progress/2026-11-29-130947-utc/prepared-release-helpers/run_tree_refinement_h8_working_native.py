"""Full original Native on the staged teardown fix, before any manual commit."""
import concurrent.futures,datetime,hashlib,json,os,queue,re,signal,subprocess,threading,time
from pathlib import Path
from tree_refinement_h7_manual_source import load,W
previous=load();sourcefile=W/'tree-refinement-h8-working-source.json';source=json.loads(sourcefile.read_text())
assert source['complete'] and source['previous_head']==previous['head'] and source['exact_tested_teardown_addition_only']
roots=[Path(r) for r in source['workspaces']];tree=source['candidate_tree']
envbase=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):envbase.pop(name,None)
envbase.update(PATH='/tmp/tree-refinement-packages/usr/bin:/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+envbase['PATH'],NPM_CONFIG_PREFIX='/workspace/work/node22',NODE_PATH='/workspace/work/node22/lib/node_modules')
def digest(path):
 with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def git(root,*args):return subprocess.check_output(['git',*args],cwd=root,env=envbase,text=True).strip()
def source_ok(root):
 assert git(root,'rev-parse','HEAD')==source['previous_head']
 subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',tree],cwd=root,env=envbase,check=True)
 assert not git(root,'--no-optional-locks','diff','--name-only')
 for name,value in previous['source_sha256'].items():
  if name!='chicago/4d/tools/smoke_renderer.mjs':assert digest(root/name)==value,name
 assert digest(root/'chicago/4d/tools/smoke_renderer.mjs')==source['new_harness_sha256']
 load()
for root in roots:source_ok(root)
declared=[]
for line in (roots[0]/'chicago/4d/tools/check.sh').read_text().splitlines():
 m=re.match(r'^\s*(every_part\s+)?(step|selftest) ',line)
 if m:declared.append(bool(m[1]))
assert len(declared)==previous['runtime_steps']
old=json.loads((W/previous['current_manual_native_qualification']).read_text())
stock=digest(roots[0]/'chicago/4d/tools/check.sh');assert stock==old['parts'][0]['stock_check_sha256']
outdir=W/'tree-refinement-h8-working-native';outdir.mkdir(exist_ok=False)
pending=queue.Queue()
# Use the completed prior tree's measured cuts, starting its near-cap6/16
# finer as well. Every original command and every32-way residue stays present.
for k in (1,2,6,7,9,10,16):pending.put((k,32));pending.put((k+16,32))
for k in range(1,17):
 if k not in (1,2,6,7,9,10,16):pending.put((k,16))
stop=threading.Event();lock=threading.Lock();rows=[]
proof={'head_before_manual_commit':source['previous_head'],'candidate_tree':tree,'dev':source['dev'],
       'workspaces':[str(r) for r in roots],'runtime_steps':len(declared),'every_part_steps':sum(declared),
       'declared_steps':len(declared)-sum(declared),'native_before_manual_integration_commit':True,
       'working_source_preparation':sourcefile.name,'working_source_sha256':digest(sourcefile),
       'entire_previous_source_and_refs_preserved':True,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h8-working-native-source.json').write_text(json.dumps(proof,indent=2)+'\n')
def worker(root):
 env=dict(envbase);temp=Path('/tmp')/(root.name+'-h8-native-tmp');temp.mkdir(exist_ok=True)
 env.update(C4D_GATE_REQUIRE_READERS='1',C4D_GATE_REQUIRE_BASE='1',CHECK_DRIVERS_STRICT='1',CHECK_JOBS='4',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',TMPDIR=str(temp))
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
  plain=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
  footer=re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$',plain,re.M)
  expected=sum(every or i%n==k-1 for i,every in enumerate(declared));passed=code==0 and footer==[(part,str(expected))] and 'CHECK FAIL —' not in plain
  source_ok(root)
  row={'head_before_manual_commit':source['previous_head'],'candidate_tree':tree,'dev':source['dev'],'workspace':str(root),
       'part':part,'exit_code':code,'passed':passed,'timed_out':timed_out,'seconds':round(time.monotonic()-started,2),
       'steps':int(footer[0][1]) if footer else None,'strict_real_readers':True,'strict_base':True,'check_jobs':4,
       'stock_check_sha256':stock,'entire_index_and_tracked_source_preserved_before_and_after':True,
       'log':str(log),'log_sha256':digest(log),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
  prefix.with_suffix('.json').write_text(json.dumps(row,indent=2)+'\n')
  with lock:
   rows.append(row);(W/'tree-refinement-h8-working-native-progress.json').write_text(json.dumps({'complete':False,'source':proof,'parts':rows},indent=2)+'\n')
  print(json.dumps(row),flush=True)
  if not passed:
   if timed_out and n==16 and not re.search(r'^\s*(?:FAIL|CHECK FAIL)\b',plain,re.M):pending.put((k,32));pending.put((k+16,32))
   else:stop.set();raise RuntimeError('Inspect actual H8 Native result '+str(prefix))
  pending.task_done()
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 futures=[pool.submit(worker,root) for root in roots]
 for future in concurrent.futures.as_completed(futures):future.result()
assert pending.empty() and not stop.is_set()
success=[row for row in rows if row['passed']]
coverage=[sum(i%int(row['part'].split('/')[1])==int(row['part'].split('/')[0])-1 for row in success) for i in range(32)]
assert coverage==[1]*32 and sum(row['steps'] for row in success)-(len(success)-1)*sum(declared)==len(declared)
for root in roots:source_ok(root)
q={**proof,'complete':True,'coverage32':coverage,'all32_residues_exactly_once':True,'unique_runtime_steps':len(declared),
   'parts':rows,'successful_bounded_invocations':len(success),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h8-working-native-qualification.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps({k:v for k,v in q.items() if k!='parts'}),flush=True)
