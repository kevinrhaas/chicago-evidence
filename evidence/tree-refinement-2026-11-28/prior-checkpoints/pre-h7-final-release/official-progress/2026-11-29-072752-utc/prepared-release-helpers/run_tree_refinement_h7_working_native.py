"""Complete the original Native on this exact staged tree BEFORE its manual commit."""
import concurrent.futures,datetime,hashlib,json,os,queue,re,signal,subprocess,threading,time
from pathlib import Path
from tree_refinement_h6_source import load,W

previous=load()
source=json.loads((W/'tree-refinement-h7-manual-working-preparation.json').read_text())
preserve=json.loads((W/'tree-refinement-h7-working-preservation.json').read_text())
reader=json.loads((W/'tree-refinement-h7-native-reader-preparation.json').read_text())
assert source['canonical_prepare_complete'] and preserve['complete'] and reader['complete']
tree=source['candidate_tree'];assert tree==preserve['candidate_tree']==reader['candidate_tree']
roots=[Path(source['workspace']),Path(reader['workspace'])]
envbase=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):envbase.pop(name,None)
envbase.update(PATH='/tmp/tree-refinement-packages/usr/bin:/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+envbase['PATH'],NPM_CONFIG_PREFIX='/workspace/work/node22',NODE_PATH='/workspace/work/node22/lib/node_modules')
def git(root,*args):return subprocess.check_output(['git',*args],cwd=root,env=envbase,text=True).strip()
declared=[]
for line in (roots[0]/'chicago/4d/tools/check.sh').read_text().splitlines():
 m=re.match(r'^\s*(every_part\s+)?(step|selftest) ',line)
 if m:declared.append(bool(m[1]))
def source_ok(root):
 assert git(root,'rev-parse','HEAD')==source['from_head']
 subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',tree],cwd=root,env=envbase,check=True)
 assert not git(root,'--no-optional-locks','diff','--name-only')
 load()
for root in roots:source_ok(root)
outdir=W/'tree-refinement-h7-working-native';outdir.mkdir(exist_ok=False)
pending=queue.Queue()
# Known expensive old residues start finer. New timing refusals may only refine
# an unpassed residue; every one of the same 32 residues must finish once.
for k in (1,2,7):pending.put((k,32));pending.put((k+16,32))
for k in range(1,17):
 if k not in (1,2,7):pending.put((k,16))
stop=threading.Event();rows=[];lock=threading.Lock()
proof={'complete_preparation':True,'head_before_manual_commit':source['from_head'],
       'previous_qualified_head':previous['head'],'candidate_tree':tree,'dev':source['dev'],
       'workspaces':[str(root) for root in roots],'runtime_steps':len(declared),
       'every_part_steps':sum(declared),'declared_steps':len(declared)-sum(declared),
       'native_before_manual_integration_commit':True,
       'working_source_preparation':'tree-refinement-h7-manual-working-preparation.json',
       'preservation_sha256':hashlib.sha256((W/'tree-refinement-h7-working-preservation.json').read_bytes()).hexdigest(),
       'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-working-source.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof),flush=True)
def worker(root):
 env=dict(envbase);temp=Path('/tmp')/(root.name+'-h7-native-tmp');temp.mkdir(exist_ok=True)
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
  expected=sum(every or i%n==k-1 for i,every in enumerate(declared))
  passed=code==0 and footer==[(part,str(expected))] and 'CHECK FAIL —' not in plain
  source_ok(root)
  row={'head_before_manual_commit':source['from_head'],'candidate_tree':tree,'dev':source['dev'],
       'workspace':str(root),'part':part,'exit_code':code,'passed':passed,'timed_out':timed_out,
       'seconds':round(time.monotonic()-started,2),'steps':int(footer[0][1]) if footer else None,
       'strict_real_readers':True,'strict_base':True,'check_jobs':4,
       'stock_check_sha256':hashlib.sha256((root/'chicago/4d/tools/check.sh').read_bytes()).hexdigest(),
       'entire_index_and_tracked_source_preserved_before_and_after':True,
       'log':str(log),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),
       'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
  prefix.with_suffix('.json').write_text(json.dumps(row,indent=2)+'\n')
  with lock:
   rows.append(row)
   (W/'tree-refinement-h7-working-native-progress.json').write_text(json.dumps({'complete':False,'source':proof,'parts':rows},indent=2)+'\n')
  print(json.dumps(row),flush=True)
  if not passed:
   if timed_out and n==16 and not re.search(r'^\s*(?:FAIL|CHECK FAIL)\b',plain,re.M):pending.put((k,32));pending.put((k+16,32))
   else:stop.set();raise RuntimeError('Inspect actual Native result '+str(prefix))
  pending.task_done()
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 futures=[pool.submit(worker,root) for root in roots]
 for future in concurrent.futures.as_completed(futures):future.result()
assert pending.empty() and not stop.is_set()
success=[row for row in rows if row['passed']]
coverage=[sum(i%int(row['part'].split('/')[1])==int(row['part'].split('/')[0])-1 for row in success) for i in range(32)]
assert coverage==[1]*32
assert sum(row['steps'] for row in success)-(len(success)-1)*sum(declared)==len(declared)
for root in roots:source_ok(root)
q={**proof,'complete':True,'coverage32':coverage,'all32_residues_exactly_once':True,
   'unique_runtime_steps':len(declared),'parts':rows,'successful_bounded_invocations':len(success),
   'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-working-native-qualification.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps({key:value for key,value in q.items() if key!='parts'}),flush=True)
