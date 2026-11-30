"""Original complete Native on the immutable staged candidate, before its commit."""
import datetime, hashlib, heapq, json, os, re, shlex, signal, subprocess, sys, time
from pathlib import Path
W=Path('/workspace/work');R=W/'living-flora';A=R/'chicago/4d'
tag='r5'
assert sys.argv[1:]==['r5']
assert tag == 'r5'
source_name=f'living-flora-candidate-{tag}-source.json' if tag else 'living-flora-candidate-source.json'
prefix=f'living-flora-native-{tag}' if tag else 'living-flora-native'
p=json.loads((W/source_name).read_text())
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env.update(PATH='/tmp/tree-refinement-packages/usr/bin:/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+env['PATH'],NODE_PATH='/workspace/work/node22/lib/node_modules',NPM_CONFIG_PREFIX='/workspace/work/node22',C4D_GATE_REQUIRE_READERS='1',C4D_GATE_REQUIRE_BASE='1',CHECK_DRIVERS_STRICT='1',CHECK_JOBS='4',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',TMPDIR='/tmp/living-flora-native-tmp')
Path(env['TMPDIR']).mkdir(exist_ok=True)
def digest(q):
    with Path(q).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=R,env=env,text=True).strip()
def source_ok():
    assert git('rev-parse','HEAD')==p['head_before_commit']
    subprocess.run(['git','diff','--cached','--quiet',p['candidate_tree']],cwd=R,env=env,check=True)
    assert not git('diff','--name-only'),'unstaged source drift'
    for n,h in p['source_sha256'].items():assert digest(R/n)==h,n
source_ok()
declared=[]
for line in (A/'tools/check.sh').read_text().splitlines():
    m=re.match(r'^\s*(every_part\s+)?(step|selftest) ',line)
    if m:
        words=shlex.split(line.removesuffix('\\'))
        offset=1 if m[1] else 0
        declared.append((bool(m[1]),words[offset],words[offset+1]))
assert len(declared)==p['runtime_steps'] and sum(x[0] for x in declared)==p['every_part_steps']
history={}
for f in (W/'tree-refinement-h9-working-native').glob('*.timings'):
    for line in f.read_text().splitlines():
        parts=line.split('\t',3)
        if len(parts)==4:history.setdefault((parts[1],parts[3]),[]).append(float(parts[0]))
costs=[max(history.get((kind,label),[5.0])) for every,kind,label in declared]
def estimate(k,n):
    slots=[0.0]*4
    for i,((every,kind,label),seconds) in enumerate(zip(declared,costs)):
        if every or i%n==k-1:heapq.heappush(slots,heapq.heappop(slots)+seconds)
    return round(max(slots)*1.15+30,2)
pending=[]
for k in range(1,9):
    if estimate(k,8)>430:pending.extend([(k,16),(k+8,16)])
    else:pending.append((k,8))
out=W/prefix
assert out.is_dir()
prior_plan=json.loads((W/(prefix+'-plan.json')).read_text())
prior_progress_path=W/(prefix+'-progress.json')
prior_progress=json.loads(prior_progress_path.read_text())
assert prior_plan['source']==p and prior_progress['source_tree']==p['candidate_tree']
restored_rows=prior_progress['parts']
assert [r['part'] for r in restored_rows if not r['passed']]==['14/16']
assert 'beyond a symbolic link' in Path(restored_rows[-1]['log']).read_text(errors='replace')
for r in restored_rows:
    assert r['source_tree']==p['candidate_tree'] and digest(r['log'])==r['log_sha256']
passed_parts={r['part'] for r in restored_rows if r['passed']}
pending=[(int(r['part'].split('/')[0]),int(r['part'].split('/')[1])) for r in prior_plan['parts'] if r['part'] not in passed_parts]
assert pending[0]==(14,16) and len(passed_parts)==11
repair=json.loads((W/'living-flora-native-layout-repair.json').read_text())
assert repair['complete'] and repair['app_source_and_index_unchanged'] and repair['real_directory_mount']
assert os.path.ismount(R/'site/4d') and not (R/'site/4d').is_symlink()
backup=W/(prefix+'-progress-before-layout-recovery.json')
assert not backup.exists();backup.write_bytes(prior_progress_path.read_bytes())
plan={'controller_file':str(Path(__file__).resolve()),'controller_sha256':digest(__file__),'source':p,'original_check_sha256':digest(A/'tools/check.sh'),'actual_cpu_quota':Path('/sys/fs/cgroup/cpu.max').read_text().strip(),'jobs':4,'outer_cap_seconds_per_original_part':590,'parts':[{'part':f'{k}/{n}','historically_estimated_seconds':estimate(k,n)} for k,n in pending],'estimated_from':'prior original Native timings by unchanged step label; no assertion, cap, CPU policy or workflow is modified','complete':False}
assert plan['source']==prior_plan['source'] and plan['original_check_sha256']==prior_plan['original_check_sha256']
plan={**prior_plan,'layout_repair_receipt':'living-flora-native-layout-repair.json','resumed_exact_same_source_positive_parts':sorted(passed_parts),'recovery_controller_file':str(Path(__file__).resolve()),'recovery_controller_sha256':digest(__file__)}
(W/(prefix+'-recovery-plan.json')).write_text(json.dumps(plan,indent=2)+'\n')
print(json.dumps({'plan':plan['parts'],'steps':len(declared),'source_tree':p['candidate_tree']}),flush=True)
rows=list(restored_rows)
while pending:
    k,n=pending.pop(0);part=f'{k}/{n}';pre=out/f'part{k}of{n}';log=pre.with_suffix('.log')
    attempt=1
    while log.exists():
        pre=out/f'part{k}of{n}-retry{attempt}';log=pre.with_suffix('.log');attempt+=1
    source_ok();env['CHECK_TIMINGS']=str(pre.with_suffix('.timings'))
    print(json.dumps({'started':part,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}),flush=True)
    start=time.monotonic();timed_out=False
    with log.open('wb') as stream:
        child=subprocess.Popen(['bash','tools/check.sh','--part',part],cwd=A,env=env,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
        try:code=child.wait(timeout=590)
        except subprocess.TimeoutExpired:
            timed_out=True;os.killpg(child.pid,signal.SIGTERM)
            try:code=child.wait(timeout=5)
            except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
    raw=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
    expected=sum(every or i%n==k-1 for i,(every,kind,label) in enumerate(declared))
    footer=re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$',raw,re.M)
    good=code==0 and footer==[(part,str(expected))] and 'CHECK FAIL —' not in raw
    source_ok()
    row={'part':part,'source_tree':p['candidate_tree'],'exit_code':code,'passed':good,'timed_out':timed_out,'seconds':round(time.monotonic()-start,2),'steps':expected if good else None,'jobs':4,'strict_real_readers':True,'strict_base':True,'log':str(log),'log_sha256':digest(log),'original_check_sha256':plan['original_check_sha256'],'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    pre.with_suffix('.json').write_text(json.dumps(row,indent=2)+'\n');rows.append(row)
    (W/(prefix+'-progress.json')).write_text(json.dumps({'complete':False,'source_tree':p['candidate_tree'],'parts':rows,'pending':[f'{a}/{b}' for a,b in pending]},indent=2)+'\n')
    print(json.dumps(row),flush=True)
    if not good:
        if timed_out and n<32 and not re.search(r'^\s*(?:FAIL|CHECK FAIL)\b',raw,re.M):pending[0:0]=[(k,n*2),(k+n,n*2)]
        else:raise RuntimeError('Inspect actual Native failure: '+str(log))
positive=[r for r in rows if r['passed']]
coverage=[sum(i%int(r['part'].split('/')[1])==int(r['part'].split('/')[0])-1 for r in positive) for i in range(32)]
assert coverage==[1]*32
assert sum(r['steps'] for r in positive)-(len(positive)-1)*p['every_part_steps']==len(declared)
source_ok()
q={**plan,'complete':True,'parts':rows,'coverage32':coverage,'all32_residues_exactly_once':True,'unique_runtime_steps':len(declared),'complete_before_manual_commit':True,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/(prefix+'-qualification.json')).write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps({'complete':True,'unique_steps':len(declared),'source_tree':p['candidate_tree'],'parts':len(positive)}),flush=True)
