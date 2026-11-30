"""Continue same-p8 R8 using original timeout split 8/32+24/32, then16/16.
Explicit r8 --execute only; prior controllers, negatives and canonical paths stay intact.
"""
import datetime, hashlib, json, os, re, shlex, shutil, signal, stat, subprocess, sys, time
from pathlib import Path
import living_flora_native_execution_layout_r8 as execution_layout_guard
W=Path('/workspace/work');MANUAL_R=W/'living-flora';R=Path('/dev/shm/living-flora-native-source-r7');A=R/'chicago/4d'
assert sys.argv[1:]==['r8','--execute']
source_path=W/'living-flora-candidate-r8-source.json';p=json.loads(source_path.read_bytes())
assert hashlib.sha256(source_path.read_bytes()).hexdigest()=='619d6fa59726f3c7b4d2e9d06da3aa99de808bbc0f1e0aebbe85980fd8cf1ce9'
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env.update(PATH='/tmp/tree-refinement-packages/usr/bin:/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+env['PATH'],NODE_PATH='/dev/shm/living-flora-native-r7-support/node_modules',NPM_CONFIG_PREFIX='/workspace/work/node22',C4D_GATE_REQUIRE_READERS='1',C4D_GATE_REQUIRE_BASE='1',CHECK_DRIVERS_STRICT='1',CHECK_JOBS='4',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',TMPDIR='/tmp/living-flora-native-tmp-r8')
Path(env['TMPDIR']).mkdir(exist_ok=True)
def digest(q):
    with Path(q).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=R,env=env,text=True).strip()
layout_reader={'path':str(W/'living_flora_native_execution_layout_r8.py'),'sha256':digest(W/'living_flora_native_execution_layout_r8.py')}
assert Path(execution_layout_guard.__file__).resolve()==Path(layout_reader['path'])
def source_ok():
    assert digest(layout_reader['path'])==layout_reader['sha256'],'execution-layout reader drift'
    ready=execution_layout_guard.verify_ready(p,p['execution_layout'])
    assert ready['complete'] is True and ready['live_epoch_guard'] is True
    assert ready['execution_environment']=={key:env[key] for key in ('NODE_PATH','TMPDIR')}
    assert ready['manual_root']==str(MANUAL_R) and ready['execution_root']==str(R)
    assert ready['publication_root']==str(R/'site/4d')
    assert ready['head_before_commit']==p['head_before_commit'] and ready['candidate_tree']==p['candidate_tree']
    assert ready['branch']==p['branch'] and ready['layout']==p['execution_layout']
    assert git('rev-parse','HEAD')==p['head_before_commit']
    subprocess.run(['git','diff','--cached','--quiet',p['candidate_tree']],cwd=R,env=env,check=True)
    assert not git('diff','--name-only'),'unstaged source drift'
    for n,h in p['source_sha256'].items():assert digest(R/n)==h,n
    return ready
initial_ready=source_ok()
declared=[]
for line in (A/'tools/check.sh').read_text().splitlines():
    m=re.match(r'^\s*(every_part\s+)?(step|selftest) ',line)
    if m:
        words=shlex.split(line.removesuffix('\\'))
        offset=1 if m[1] else 0
        declared.append((bool(m[1]),words[offset],words[offset+1]))
assert len(declared)==p['runtime_steps'] and sum(x[0] for x in declared)==p['every_part_steps']

plan_path=W/'living-flora-native-r8-plan.json';progress_path=W/'living-flora-native-r8-continuation-r1-progress.json'
driver_path=W/'living-flora-native-r8-continuation-r1-driver.log';previous_plan_path=W/'living-flora-native-r8-recovery-plan.json'
initial_controller=W/'run_living_flora_native_r8.py';previous_controller=W/'resume_living_flora_native_r8.py'
for path,expected in [(initial_controller,'4f441de723c16b5765c2ad95ad97b2ed5c14b95b448aff307a163ed6b9241987'),(previous_controller,'8be6a17afbc9197d31031d972c282cf8fe7dfa3c5d7db01b7f86f89d182f43a4'),(plan_path,'c8507b5b934da75ef1bb4894fbadb41c7982d44b932d12cf2a6de4a82bc53d94'),(previous_plan_path,'d594838ad783c8fde5affae4366da452e79c7ceeed0df05baac9e1e468101236'),(progress_path,'0d86f94c32182dd89e6023767bb3fb88e01f5421295f9548d3457f24507187f7'),(driver_path,'2c1b82b5779456e534583b45da4970c7c18e144951156d546c2e4bf106c8e307')]:assert digest(path)==expected,str(path)
plan=json.loads(plan_path.read_bytes());previous_plan=json.loads(previous_plan_path.read_bytes());prior=json.loads(progress_path.read_bytes())
assert plan['source']==previous_plan['source']==p and prior['complete'] is False and prior['source_tree']==p['candidate_tree']
assert plan['jobs']==previous_plan['jobs']==4 and plan['outer_cap_seconds_per_original_part']==previous_plan['outer_cap_seconds_per_original_part']==590
assert Path('/sys/fs/cgroup/cpu.max').read_text().strip()==plan['actual_cpu_quota']=='400000 100000'
assert plan['original_check_sha256']==digest(A/'tools/check.sh') and initial_ready==plan['execution_layout_ready']
kept=list(prior['parts']);all_attempts=list(prior['all_attempts'])
assert [r['part'] for r in kept]==['9/16','1/16','2/16','10/16','3/16','11/16','4/16','12/16','5/16','13/16','6/16','14/16','7/16','15/16']
assert [r['part'] for r in all_attempts]==['9/16','1/16','2/16','10/16','3/16','11/16','4/16','12/16','5/16','5/16','13/16','6/16','14/16','7/16','15/16','8/16']
assert prior['actual_part_start_order']==[r['part'] for r in all_attempts] and prior['pending']==['16/16']
out=W/'living-flora-native-r8';archive=W/'living-flora-native-r8-continuation-r2'
qual=W/'living-flora-native-r8-qualification.json';recovery_plan_path=W/'living-flora-native-r8-continuation-r2-plan.json'
recovery_progress_path=W/'living-flora-native-r8-continuation-r2-progress.json';pending=[(8,32),(24,32),(16,16)]
assert not any(v.exists() or v.is_symlink() for v in (archive,qual,recovery_plan_path,recovery_progress_path))
for k,n in pending:assert not any((out/f'part{k}of{n}').with_suffix(s).exists() or (out/f'part{k}of{n}').with_suffix(s).is_symlink() for s in ('.log','.json','.timings'))
execution_metadata={k:plan[k] for k in ('manual_root','execution_root','working_directory','execution_layout','execution_layout_reader','execution_environment','no_prior_native_parts_inherited')}
def binding(path):return {'path':str(path),'sha256':digest(path)}
def checked(row):
    assert digest(row['path'])==row['sha256'];return Path(row['path'])
def verify_row(row,positive):
    k,n=map(int,row['part'].split('/'));pre=out/f'part{k}of{n}'
    assert row['log']==str(pre.with_suffix('.log')) and digest(row['log'])==row['log_sha256']
    assert json.loads(pre.with_suffix('.json').read_bytes())==row
    assert all(row[key]==value for key,value in execution_metadata.items())
    assert row['source_tree']==p['candidate_tree'] and row['original_check_sha256']==plan['original_check_sha256']
    assert row['execution_layout_ready_before']==row['execution_layout_ready_after']==initial_ready
    assert row['command']==['bash','tools/check.sh','--part',row['part']] and row['jobs']==4
    assert row['strict_real_readers'] is True and row['strict_base'] is True
    if positive:
        raw=re.sub(r'\x1b\[[0-9;]*m','',Path(row['log']).read_text(errors='replace'))
        count=sum(every or i%n==k-1 for i,(every,kind,label) in enumerate(declared))
        assert row['passed'] is True and row['exit_code']==0 and row['timed_out'] is False and row['steps']==count
        assert re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$',raw,re.M)==[(row['part'],str(count))] and 'CHECK FAIL —' not in raw
for row in kept:verify_row(row,True)
for attempt in all_attempts:
    record=json.loads(checked(attempt['record']).read_bytes());checked(attempt['log'])
    assert record['part']==attempt['part'] and record['passed']==attempt['passed']==attempt['contributes_to_coverage']
    assert record['source_tree']==p['candidate_tree'] and record['log_sha256']==attempt['log']['sha256']
    assert record['original_check_sha256']==plan['original_check_sha256'] and record['jobs']==4
    if attempt['passed']:assert record==next(row for row in kept if row['part']==attempt['part'])
assert [r['part'] for r in all_attempts if not r['passed']]==['5/16','8/16']
failed=json.loads(checked(all_attempts[-1]['record']).read_bytes());verify_row(failed,False)
assert failed['part']=='8/16' and failed['passed'] is False and failed['timed_out'] is True and failed['exit_code']==-15
assert failed['log_sha256']=='5065fa0a196f644c8671561d26cc4113699e6f7c41a40f27a5c3a7ee89f596e3'
failed_raw=re.sub(r'\x1b\[[0-9;]*m','',Path(failed['log']).read_text(errors='replace'))
assert not re.search(r'^\s*(?:FAIL|CHECK FAIL)\b',failed_raw,re.M),'assertion failure cannot justify timeout adaptation'
assert previous_plan['completion_controller']==binding(previous_controller) and failed['actual_part_controller']==binding(previous_controller)
for field in ('executed_recovery_controller_copy','recovery_relocation_receipt','recovery_canonical_path_release'):checked(previous_plan[field])
for item in json.loads(checked(previous_plan['recovery_relocation_receipt']).read_bytes())['files']:
    assert checked(item['archived']) and item['archived']['sha256']==item['original']['sha256']
assert prior['recovery_relocation_receipt']==previous_plan['recovery_relocation_receipt'] and source_ok()==initial_ready
own=Path(__file__).resolve();own_bytes=own.read_bytes();completion=binding(own)
archive.mkdir();saved=[]
def preserve(path,name):
    before=binding(path);mode=stat.S_IMODE(path.stat().st_mode);dst=archive/name
    with path.open('rb') as src,dst.open('xb') as target:shutil.copyfileobj(src,target);target.flush();os.fsync(target.fileno())
    dst.chmod(0o444);assert digest(dst)==before['sha256']==digest(path)
    row={'original':before,'archived':binding(dst),'original_mode':oct(mode),'archive_mode':'0o444'};saved.append(row);return row
for path,name in [(previous_plan_path,'previous-recovery-plan.json'),(progress_path,'previous-progress.json'),(driver_path,'previous-driver.log'),(source_path,'candidate-source.json'),(own,'executed-recovery-controller.py')]:preserve(path,name)
for suffix in ('.log','.json','.timings'):preserve((out/'part8of16').with_suffix(suffix),'timeout-part8of16'+suffix)
def write_new(path,value):
    with path.open('x') as stream:json.dump(value,stream,indent=2);stream.write('\n');stream.flush();os.fsync(stream.fileno())
    return binding(path)
snapshot=write_new(archive/'prior-attempts-preservation.json',{'complete':True,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_pin':binding(source_path),'source_tree':p['candidate_tree'],'files':saved,'old_paths_modified':False,'previous_attempts':all_attempts,'completion_controller':completion})
for row in saved:assert digest(row['archived']['path'])==row['original']['sha256']==digest(row['original']['path'])
for directory in (archive,archive.parent):
    descriptor=os.open(directory,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(descriptor)
    finally:os.close(descriptor)
controllers=[{'role':'initial plan producer and first nine attempts','controller':binding(initial_controller),'plan':binding(plan_path)},{'role':'continuation1 and next seven attempts','controller':binding(previous_controller),'plan':binding(previous_plan_path),'progress':binding(progress_path),'driver':binding(driver_path)},{'role':'continuation2 and final three planned attempts','controller':completion,'executed_copy':binding(archive/'executed-recovery-controller.py')}]
adaptation={'timeout_attempt':all_attempts[-1],'original_timeout_policy_controller':binding(initial_controller),'original_part':'8/16','replacement_original_parts':['8/32','24/32'],'reason':'timed_out and n<32 and no original FAIL/CHECK FAIL line; no benchmark or assertion retry','old_timeout_paths_unchanged':True}
recovery={**previous_plan,'completion_controller':completion,'qualification_created_by':completion,'recovery_controller_file':str(own),'recovery_controller_sha256':completion['sha256'],'executed_recovery_controller_copy':binding(archive/'executed-recovery-controller.py'),'actual_controllers':controllers,'previous_completion_controller':binding(previous_controller),'previous_recovery_plan':binding(previous_plan_path),'previous_recovery_progress':binding(progress_path),'previous_recovery_driver':binding(driver_path),'previous_executed_recovery_controller_copy':previous_plan['executed_recovery_controller_copy'],'continuation2_preservation':snapshot,'timeout_adaptation':adaptation,'resumed_exact_same_candidate_positive_parts':[r['part'] for r in kept],'no_prior_native_parts_inherited_scope':'No different candidate/layout/R7 coverage; the exact fourteen positive parts of this same frozen R8 run are retained.'}
write_new(recovery_plan_path,recovery)
rows=list(kept)
while pending:
    k,n=pending.pop(0);part=f'{k}/{n}';pre=out/f'part{k}of{n}';log=pre.with_suffix('.log')
    assert not any(pre.with_suffix(s).exists() for s in ('.log','.json','.timings'))
    assert own.read_bytes()==own_bytes and digest(source_path)=='619d6fa59726f3c7b4d2e9d06da3aa99de808bbc0f1e0aebbe85980fd8cf1ce9'
    ready_before=source_ok();assert ready_before==initial_ready;env['CHECK_TIMINGS']=str(pre.with_suffix('.timings'))
    print(json.dumps({'started':part,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'completion_controller':completion}),flush=True)
    start=time.monotonic();timed_out=False
    with log.open('xb') as stream:
        child=subprocess.Popen(['bash','tools/check.sh','--part',part],cwd=A,env=env,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
        try:code=child.wait(timeout=590)
        except subprocess.TimeoutExpired:
            timed_out=True;os.killpg(child.pid,signal.SIGTERM)
            try:code=child.wait(timeout=5)
            except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
    raw=re.sub(r'\x1b\[[0-9;]*m','',log.read_text(errors='replace'))
    expected=sum(every or i%n==k-1 for i,(every,kind,label) in enumerate(declared))
    footer=re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$',raw,re.M)
    good=code==0 and not timed_out and footer==[(part,str(expected))] and 'CHECK FAIL —' not in raw
    ready_after=source_ok();assert ready_after==initial_ready
    row={**execution_metadata,'execution_layout_ready_before':ready_before,'execution_layout_ready_after':ready_after,'command':['bash','tools/check.sh','--part',part],'part':part,'source_tree':p['candidate_tree'],'exit_code':code,'passed':good,'timed_out':timed_out,'seconds':round(time.monotonic()-start,2),'steps':expected if good else None,'jobs':4,'strict_real_readers':True,'strict_base':True,'log':str(log),'log_sha256':digest(log),'original_check_sha256':plan['original_check_sha256'],'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'actual_part_controller':completion}
    record=write_new(pre.with_suffix('.json'),row);all_attempts.append({'part':part,'passed':good,'controller_role':'continuation2','record':record,'log':binding(log),'contributes_to_coverage':good})
    if good:rows.append(row)
    tmp=recovery_progress_path.with_suffix('.tmp')
    with tmp.open('w') as stream:json.dump({'complete':False,'source_tree':p['candidate_tree'],'parts':rows,'all_attempts':all_attempts,'actual_part_start_order':[r['part'] for r in all_attempts],'pending':[f'{a}/{b}' for a,b in pending],'continuation2_preservation':snapshot},stream,indent=2);stream.write('\n')
    os.replace(tmp,recovery_progress_path);print(json.dumps(row),flush=True)
    if not good:raise RuntimeError('Inspect complete original part failure; no automatic benchmark retry/splitting: '+str(log))
for row in rows:verify_row(row,True)
coverage=[sum(i%int(r['part'].split('/')[1])==int(r['part'].split('/')[0])-1 for r in rows) for i in range(32)]
assert coverage==[1]*32 and sum(r['steps'] for r in rows)-(len(rows)-1)*p['every_part_steps']==len(declared)==1475
assert len(rows)==17 and len(all_attempts)==19 and sum(not r['passed'] for r in all_attempts)==2 and all(r['passed'] is True for r in rows) and own.read_bytes()==own_bytes
for row in saved:assert digest(row['original']['path'])==row['original']['sha256'] and digest(row['archived']['path'])==row['original']['sha256']
final_ready=source_ok();assert final_ready==initial_ready
q={**recovery,'actual_part_start_order':[r['part'] for r in all_attempts],'all_attempts':all_attempts,'qualifying_part_order':[r['part'] for r in rows],'retained_nonqualifying_attempts':[r for r in all_attempts if not r['passed']],'execution_layout_ready_after':final_ready,'complete':True,'parts':rows,'coverage32':coverage,'all32_residues_exactly_once':True,'unique_runtime_steps':len(declared),'complete_before_manual_commit':True,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
write_new(qual,q)
print(json.dumps({'complete':True,'unique_steps':len(declared),'source_tree':p['candidate_tree'],'qualifying_parts':len(rows),'all_attempts':len(all_attempts),'completion_controller':completion}),flush=True)
