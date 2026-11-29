"""Finish original Native on the unchanged tree after retained ENOSPC failures.

Original completed positives remain source-bound; failed and interrupted calls
never count as coverage. Only missing32-way residues are rerun, with the same
original checks, readers, job count and590s cap. No application commit here.
"""
import concurrent.futures,datetime,hashlib,json,os,queue,re,signal,subprocess,threading,time
from pathlib import Path
from tree_refinement_h6_source import load,W
load()
proof=json.loads((W/'tree-refinement-h7-working-source.json').read_text())
progress=W/'tree-refinement-h7-working-native-progress.json';old=json.loads(progress.read_text())
assert old['source']==proof and not (W/'tree-refinement-h7-working-native-qualification.json').exists()
archive=W/'tree-refinement-h7-working-native-progress-before-disk-recovery.json';assert not archive.exists();archive.write_bytes(progress.read_bytes())
roots=[Path(s) for s in proof['workspaces']];tree=proof['candidate_tree']
envbase=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):envbase.pop(name,None)
envbase.update(PATH='/tmp/tree-refinement-packages/usr/bin:/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+envbase['PATH'],NPM_CONFIG_PREFIX='/workspace/work/node22',NODE_PATH='/workspace/work/node22/lib/node_modules')
def git(root,*args):return subprocess.check_output(['git',*args],cwd=root,env=envbase,text=True).strip()
for root in (*roots,W/'better-trees-refinement',W/'tree-refinement-composition-native-a',W/'tree-refinement-composition-native-b'):
 subprocess.run(['git','update-index','--refresh'],cwd=root,env=envbase,check=True,stdout=subprocess.DEVNULL)
def digest(file):return hashlib.sha256(Path(file).read_bytes()).hexdigest()
assert digest(W/'tree-refinement-h7-working-preservation.json')==proof['preservation_sha256']
declared=[]
for line in (roots[0]/'chicago/4d/tools/check.sh').read_text().splitlines():
 m=re.match(r'^\s*(every_part\s+)?(step|selftest) ',line)
 if m:declared.append(bool(m[1]))
assert len(declared)==proof['runtime_steps'] and sum(declared)==proof['every_part_steps']
def source_ok(root):
 assert git(root,'rev-parse','HEAD')==proof['head_before_manual_commit']
 subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',tree],cwd=root,env=envbase,check=True)
 assert not git(root,'--no-optional-locks','diff','--name-only')
 load()
for root in roots:source_ok(root)
rows=old['parts'];failed=[]
for row in rows:
 assert digest(row['log'])==row['log_sha256']
 if row['passed']:
  assert row['exit_code']==0 and not row['timed_out']
  text=re.sub(r'\x1b\[[0-9;]*m','',Path(row['log']).read_text())
  assert re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$',text,re.M)==[(row['part'],str(row['steps']))]
 elif not row['timed_out']:
  text=re.sub(r'\x1b\[[0-9;]*m','',Path(row['log']).read_text())
  assert row['part'] in ('25/32','10/32') and 'No space left on device' in text
  assert re.findall(r'^CHECK FAIL — part (\d+/\d+): (\d+) of (\d+) steps failed:',text,re.M)==[(row['part'],'1','49')]
  assert text.rstrip().count('* publish the mirror the gate measures (site/4d/ is generated, T-0938)')==1
  failed.append(row['part'])
assert sorted(failed)==['10/32','25/32']
def coverage():return [sum(i%int(row['part'].split('/')[1])==int(row['part'].split('/')[0])-1 for row in rows if row['passed']) for i in range(32)]
cov=coverage();assert max(cov)==1
missing=[i+1 for i,n in enumerate(cov) if n==0];assert missing==[10,16,25,26,32],missing
resource=['tree-refinement-h7-evidence-git-rehome.json','tree-refinement-h7-historical-published-deduplication.json']
assert all(json.loads((W/name).read_text())['complete'] for name in resource)
assert __import__('shutil').disk_usage(W).free>1_200_000_000
record={'complete':False,'candidate_tree':tree,'from_head':proof['head_before_manual_commit'],'dev':proof['dev'],
        'residues_missing_at_resume':missing,'retained_resource_failures':failed,'original_progress':archive.name,
        'original_progress_sha256':digest(archive),'resource_records_sha256':{name:digest(W/name) for name in resource},
        'source_unchanged':True,'original_assertions_readers_jobs_and_caps_preserved':True,
        'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
recordfile=W/'tree-refinement-h7-native-disk-recovery.json';assert not recordfile.exists();recordfile.write_text(json.dumps(record,indent=2)+'\n')
pending=queue.Queue()
for n in (25,10,16,26,32):pending.put(n)
stop=threading.Event();lock=threading.Lock();outdir=W/'tree-refinement-h7-working-native'
def worker(root):
 env=dict(envbase);temp=Path('/tmp')/(root.name+'-h7-native-recovery-tmp');temp.mkdir(exist_ok=True)
 env.update(C4D_GATE_REQUIRE_READERS='1',C4D_GATE_REQUIRE_BASE='1',CHECK_DRIVERS_STRICT='1',CHECK_JOBS='4',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',TMPDIR=str(temp))
 while not stop.is_set():
  try:k=pending.get_nowait()
  except queue.Empty:return
  part=f'{k}/32';prefix=outdir/f'part{k}of32-disk-retry1';log=prefix.with_suffix('.log');assert not log.exists();source_ok(root)
  env['CHECK_TIMINGS']=str(prefix.with_suffix('.timings'));started=time.monotonic();timed_out=False
  print(json.dumps({'started':part,'workspace':str(root),'recovery':'disk-retry1'}),flush=True)
  with log.open('wb') as out:
   child=subprocess.Popen(['bash','tools/check.sh','--part',part],cwd=root/'chicago/4d',env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
   try:code=child.wait(timeout=590)
   except subprocess.TimeoutExpired:
    timed_out=True;os.killpg(child.pid,signal.SIGTERM)
    try:code=child.wait(timeout=5)
    except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
  plain=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
  footer=re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$',plain,re.M)
  expected=sum(every or i%32==k-1 for i,every in enumerate(declared));passed=code==0 and footer==[(part,str(expected))] and 'CHECK FAIL —' not in plain
  source_ok(root)
  row={'head_before_manual_commit':proof['head_before_manual_commit'],'candidate_tree':tree,'dev':proof['dev'],
       'workspace':str(root),'part':part,'exit_code':code,'passed':passed,'timed_out':timed_out,
       'seconds':round(time.monotonic()-started,2),'steps':int(footer[0][1]) if footer else None,
       'strict_real_readers':True,'strict_base':True,'check_jobs':4,'stock_check_sha256':digest(root/'chicago/4d/tools/check.sh'),
       'entire_index_and_tracked_source_preserved_before_and_after':True,'recovery':'disk-retry1',
       'log':str(log),'log_sha256':digest(log),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
  prefix.with_suffix('.json').write_text(json.dumps(row,indent=2)+'\n')
  with lock:
   rows.append(row);progress.write_text(json.dumps({'complete':False,'source':proof,'parts':rows,'recovery':recordfile.name},indent=2)+'\n')
  print(json.dumps(row),flush=True)
  if not passed:stop.set();raise RuntimeError('Inspect actual recovery Native result '+str(prefix))
  pending.task_done()
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 futures=[pool.submit(worker,root) for root in roots]
 for future in concurrent.futures.as_completed(futures):future.result()
assert pending.empty() and not stop.is_set() and coverage()==[1]*32
success=[row for row in rows if row['passed']]
assert sum(row['steps'] for row in success)-(len(success)-1)*sum(declared)==len(declared)
for root in roots:source_ok(root)
record.update(complete=True,residues_completed=missing,all32_residues_exactly_once=True,time_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());recordfile.write_text(json.dumps(record,indent=2)+'\n')
q={**proof,'complete':True,'coverage32':coverage(),'all32_residues_exactly_once':True,'unique_runtime_steps':len(declared),
   'parts':rows,'successful_bounded_invocations':len(success),'resource_recovery_receipt':recordfile.name,
   'resource_recovery_sha256':digest(recordfile),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-working-native-qualification.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps({key:value for key,value in q.items() if key!='parts'}),flush=True)
