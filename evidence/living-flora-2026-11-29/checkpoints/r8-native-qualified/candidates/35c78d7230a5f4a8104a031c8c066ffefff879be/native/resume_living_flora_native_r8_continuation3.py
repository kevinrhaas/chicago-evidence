"""Continue SAME-p8 R8 only after actual Root-approved immutable-evidence memory relief.
Archive failed24 before canonical reuse; original16/16 then24/32 with original4/590/300.
"""
import datetime, hashlib, json, os, re, shlex, shutil, signal, stat, subprocess, sys, time
from pathlib import Path
import living_flora_native_execution_layout_r8 as execution_layout_guard
W=Path('/workspace/work');MANUAL_R=W/'living-flora';R=Path('/dev/shm/living-flora-native-source-r7');A=R/'chicago/4d'
assert len(sys.argv)==7 and sys.argv[1:4]==['r8','--execute','--approved-memory-relief']
relief_path=Path(sys.argv[4]);approved_relief_sha=sys.argv[5];minimum_freed=int(sys.argv[6])
assert relief_path.is_absolute() and relief_path.parent==W and not relief_path.is_symlink() and relief_path.name.startswith('living-flora-')
assert re.fullmatch(r'[0-9a-f]{64}',approved_relief_sha) and minimum_freed>0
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
def memory_relief_ok():
    assert not relief_path.is_symlink() and digest(relief_path)==approved_relief_sha
    proof=json.loads(relief_path.read_bytes())
    assert proof['schema']=='living-flora-immutable-shm-evidence-deduplication/v1' and proof['complete'] is True
    assert all(proof.get(key,False) is False for key in ('dry_run','proposal','prepared_only'))
    assert proof['inode_sharing_disclosed'] is True and proof['noNative_or_source_change'] is True
    assert proof['allocated_bytes_before']-proof['allocated_bytes_after']==proof['allocated_bytes_freed']>=minimum_freed
    before=proof['memory_before'];after=proof['memory_after']
    assert int(before['max'])==int(after['max'])>0 and 0<int(after['current'])<=int(after['max']) and 0<int(before['current'])<=int(before['max'])
    assert int(after['stat']['shmem'])<int(before['stat']['shmem'])  # File/cache includes shmem; never add them.
    assert int(before['events']['oom_kill'])==int(after['events']['oom_kill'])
    utc=datetime.datetime.fromisoformat(proof['utc']);assert utc.utcoffset() is not None
    assert datetime.datetime.fromisoformat('2026-11-30T01:53:19.038942+00:00')<utc<=datetime.datetime.now(datetime.timezone.utc)
    return {'path':str(relief_path),'sha256':approved_relief_sha}
relief_binding=memory_relief_ok()
initial_ready=source_ok()
declared=[]
for line in (A/'tools/check.sh').read_text().splitlines():
    m=re.match(r'^\s*(every_part\s+)?(step|selftest) ',line)
    if m:
        words=shlex.split(line.removesuffix('\\'))
        offset=1 if m[1] else 0
        declared.append((bool(m[1]),words[offset],words[offset+1]))
assert len(declared)==p['runtime_steps'] and sum(x[0] for x in declared)==p['every_part_steps']

plan_path=W/'living-flora-native-r8-plan.json';progress_path=W/'living-flora-native-r8-continuation-r2-progress.json'
driver_path=W/'living-flora-native-r8-continuation-r2-driver.log';previous_plan_path=W/'living-flora-native-r8-continuation-r2-plan.json'
initial_controller=W/'run_living_flora_native_r8.py';previous_controller=W/'resume_living_flora_native_r8_continuation2.py'
for path,expected in [(initial_controller,'4f441de723c16b5765c2ad95ad97b2ed5c14b95b448aff307a163ed6b9241987'),(previous_controller,'4bb156cbaf3e6c279742a31c3bfa1bbe8d57d37421516ef8f4dacba52d4222b7'),(plan_path,'c8507b5b934da75ef1bb4894fbadb41c7982d44b932d12cf2a6de4a82bc53d94'),(previous_plan_path,'4a75c7a69c12845908e9a135662f848262c0a6dcfac539f15eaa27a06063db30'),(progress_path,'c2f04827170fd5eae0aa8e2a956a894d6a408d9c751c26904b8c53bf5fc4acd2'),(driver_path,'0ee9f9019b6d6341d22f75ba504c4b84980e4e1bf14e1395a38537a1a9a52893')]:assert digest(path)==expected,str(path)
plan=json.loads(plan_path.read_bytes());previous_plan=json.loads(previous_plan_path.read_bytes());prior=json.loads(progress_path.read_bytes())
assert plan['source']==previous_plan['source']==p and prior['complete'] is False and prior['source_tree']==p['candidate_tree']
assert plan['jobs']==previous_plan['jobs']==4 and plan['outer_cap_seconds_per_original_part']==previous_plan['outer_cap_seconds_per_original_part']==590
assert Path('/sys/fs/cgroup/cpu.max').read_text().strip()==plan['actual_cpu_quota']=='400000 100000'
assert plan['original_check_sha256']==digest(A/'tools/check.sh') and initial_ready==plan['execution_layout_ready']
kept=list(prior['parts']);all_attempts=list(prior['all_attempts'])
assert [r['part'] for r in kept]==['9/16','1/16','2/16','10/16','3/16','11/16','4/16','12/16','5/16','13/16','6/16','14/16','7/16','15/16','8/32']
assert [r['part'] for r in all_attempts]==['9/16','1/16','2/16','10/16','3/16','11/16','4/16','12/16','5/16','5/16','13/16','6/16','14/16','7/16','15/16','8/16','8/32','24/32']
assert prior['actual_part_start_order']==[r['part'] for r in all_attempts] and prior['pending']==['16/16']
out=W/'living-flora-native-r8';archive=W/'living-flora-native-r8-continuation-r3'
qual=W/'living-flora-native-r8-qualification.json';recovery_plan_path=W/'living-flora-native-r8-continuation-r3-plan.json'
recovery_progress_path=W/'living-flora-native-r8-continuation-r3-progress.json';pending=[(16,16),(24,32)]
assert not any(v.exists() or v.is_symlink() for v in (archive,qual,recovery_plan_path,recovery_progress_path))
for suffix in ('.log','.json','.timings'):assert not (out/'part16of16').with_suffix(suffix).exists() and not (out/'part16of16').with_suffix(suffix).is_symlink()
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
assert [r['part'] for r in all_attempts if not r['passed']]==['5/16','8/16','24/32']
failed=json.loads(checked(all_attempts[-1]['record']).read_bytes());verify_row(failed,False)
assert failed['part']=='24/32' and failed['passed'] is False and failed['timed_out'] is True and failed['exit_code']==-15
assert failed['log_sha256']=='8bbe1d0908e14eb423ba9da5b47b5d675fab3cfe2016d4bb2f3396bd295471f8'
failed_raw=re.sub(r'\x1b\[[0-9;]*m','',Path(failed['log']).read_text(errors='replace'))
assert not re.search(r'^\s*(?:FAIL|CHECK FAIL)\b',failed_raw,re.M),'assertion failure cannot justify resource retry'
assert previous_plan['completion_controller']==binding(previous_controller) and failed['actual_part_controller']==binding(previous_controller)
for controller in previous_plan['actual_controllers']:
    for key in ('controller','plan','progress','driver','executed_copy'):
        if key in controller:checked(controller[key])
for field in ('executed_recovery_controller_copy','recovery_relocation_receipt','recovery_canonical_path_release','continuation2_preservation'):checked(previous_plan[field])
for field in ('recovery_relocation_receipt','continuation2_preservation'):
    for item in json.loads(checked(previous_plan[field]).read_bytes())['files']:
        assert checked(item['archived']) and item['archived']['sha256']==item['original']['sha256']
assert prior['continuation2_preservation']==previous_plan['continuation2_preservation'] and source_ok()==initial_ready and memory_relief_ok()==relief_binding
own=Path(__file__).resolve();own_bytes=own.read_bytes();completion=binding(own)
archive.mkdir();saved=[]
def preserve(path,name):
    before=binding(path);mode=stat.S_IMODE(path.stat().st_mode);dst=archive/name
    with path.open('rb') as src,dst.open('xb') as target:shutil.copyfileobj(src,target);target.flush();os.fsync(target.fileno())
    dst.chmod(0o444);assert digest(dst)==before['sha256']==digest(path)
    row={'original':before,'archived':binding(dst),'original_mode':oct(mode),'archive_mode':'0o444'};saved.append(row);return row
failed_files=[out/'part24of32.log',out/'part24of32.json',out/'part24of32.timings']
for path,expected in zip(failed_files,['8bbe1d0908e14eb423ba9da5b47b5d675fab3cfe2016d4bb2f3396bd295471f8','bfd661e3f07ff8c8828bdf2b139081e740ed568eda8fd8b418b62d6f8ee953ce','c7f71eb17e5c7f47bb741a80f8dd045aa9da90272dc80f062951cfe6eb4704ff']):
    assert digest(path)==expected;preserve(path,'failed-initial-'+path.name)
for path,name in [(previous_plan_path,'previous-recovery-plan.json'),(progress_path,'previous-progress.json'),(driver_path,'previous-driver.log'),(source_path,'candidate-source.json'),(relief_path,'approved-memory-relief-receipt.json'),(own,'executed-recovery-controller.py')]:preserve(path,name)
def write_new(path,value):
    with path.open('x') as stream:json.dump(value,stream,indent=2);stream.write('\n');stream.flush();os.fsync(stream.fileno())
    return binding(path)
relocation=write_new(archive/'relocation-receipt.json',{'complete':True,'phase':'archive-verified-before-canonical-path-release','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_pin':binding(source_path),'source_tree':p['candidate_tree'],'files':saved,'previous_attempts':all_attempts,'failure':failed,'failure_contributes_to_coverage':False,'approved_memory_relief':relief_binding,'minimum_approved_freed_bytes':minimum_freed,'completion_controller':completion})
for row in saved:assert digest(row['archived']['path'])==row['original']['sha256']==digest(row['original']['path'])
for directory in (archive,archive.parent):
    descriptor=os.open(directory,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(descriptor)
    finally:os.close(descriptor)
for path in failed_files:
    expected=next(row for row in saved if row['original']['path']==str(path))
    assert digest(path)==expected['original']['sha256'];path.unlink()
release=write_new(archive/'canonical-path-release.json',{'complete':True,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'relocation_receipt':relocation,'released_exact_failed_paths':[str(v) for v in failed_files]})
all_attempts[-1]={**all_attempts[-1],'log':binding(archive/'failed-initial-part24of32.log'),'record':binding(archive/'failed-initial-part24of32.json')}
controllers=[{**row,'actual_attempts':count} for row,count in zip(previous_plan['actual_controllers'],[9,7,2])]
controllers.append({'role':'continuation3 and final two planned attempts','controller':completion,'planned_attempts':2,'executed_copy':binding(archive/'executed-recovery-controller.py')})
recovery={**previous_plan,'completion_controller':completion,'qualification_created_by':completion,'recovery_controller_file':str(own),'recovery_controller_sha256':completion['sha256'],'executed_recovery_controller_copy':binding(archive/'executed-recovery-controller.py'),'actual_controllers':controllers,'previous_completion_controller':binding(previous_controller),'previous_recovery_plan':binding(previous_plan_path),'previous_recovery_progress':binding(progress_path),'previous_recovery_driver':binding(driver_path),'previous_executed_recovery_controller_copy':previous_plan['executed_recovery_controller_copy'],'continuation3_relocation_receipt':relocation,'continuation3_canonical_path_release':release,'approved_memory_relief':relief_binding,'retained_memory_relief':binding(archive/'approved-memory-relief-receipt.json'),'minimum_approved_freed_bytes':minimum_freed,'resource_retry':{'previous_negative':all_attempts[-1],'unchanged_original_parts':['16/16','24/32'],'reason':'Actual timeout/OOM resource failure; exact Root-approved byte-preserving immutable-evidence memory relief required, no benchmark/assertion/CPU/cap/source change.'},'resumed_exact_same_candidate_positive_parts':[r['part'] for r in kept],'no_prior_native_parts_inherited_scope':'No different candidate/layout/R7 coverage; exact fifteen positives of this same frozen R8 run retained.'}
write_new(recovery_plan_path,recovery)
rows=list(kept)
while pending:
    k,n=pending.pop(0);part=f'{k}/{n}';pre=out/f'part{k}of{n}';log=pre.with_suffix('.log')
    assert not any(pre.with_suffix(s).exists() for s in ('.log','.json','.timings'))
    assert memory_relief_ok()==relief_binding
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
    record=write_new(pre.with_suffix('.json'),row);all_attempts.append({'part':part,'passed':good,'controller_role':'continuation3','record':record,'log':binding(log),'contributes_to_coverage':good})
    if good:rows.append(row)
    tmp=recovery_progress_path.with_suffix('.tmp')
    with tmp.open('w') as stream:json.dump({'complete':False,'source_tree':p['candidate_tree'],'parts':rows,'all_attempts':all_attempts,'actual_part_start_order':[r['part'] for r in all_attempts],'pending':[f'{a}/{b}' for a,b in pending],'continuation3_relocation_receipt':relocation},stream,indent=2);stream.write('\n')
    os.replace(tmp,recovery_progress_path);print(json.dumps(row),flush=True)
    if not good:raise RuntimeError('Inspect complete original part failure; no automatic benchmark retry/splitting: '+str(log))
for row in rows:verify_row(row,True)
coverage=[sum(i%int(r['part'].split('/')[1])==int(r['part'].split('/')[0])-1 for r in rows) for i in range(32)]
assert coverage==[1]*32 and sum(r['steps'] for r in rows)-(len(rows)-1)*p['every_part_steps']==len(declared)==1475
assert len(rows)==17 and len(all_attempts)==20 and sum(not r['passed'] for r in all_attempts)==3 and all(r['passed'] is True for r in rows) and own.read_bytes()==own_bytes
for row in saved:
    assert digest(row['archived']['path'])==row['original']['sha256']
    if row['original']['path'] not in [str(path) for path in failed_files]:assert digest(row['original']['path'])==row['original']['sha256']
assert memory_relief_ok()==relief_binding
final_ready=source_ok();assert final_ready==initial_ready
q={**recovery,'actual_controllers':[{**row,'actual_attempts':count} for row,count in zip(controllers,[9,7,2,2])],'actual_part_start_order':[r['part'] for r in all_attempts],'all_attempts':all_attempts,'qualifying_part_order':[r['part'] for r in rows],'retained_nonqualifying_attempts':[r for r in all_attempts if not r['passed']],'execution_layout_ready_after':final_ready,'complete':True,'parts':rows,'coverage32':coverage,'all32_residues_exactly_once':True,'unique_runtime_steps':len(declared),'complete_before_manual_commit':True,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
write_new(qual,q)
print(json.dumps({'complete':True,'unique_steps':len(declared),'source_tree':p['candidate_tree'],'qualifying_parts':len(rows),'all_attempts':len(all_attempts),'completion_controller':completion}),flush=True)
