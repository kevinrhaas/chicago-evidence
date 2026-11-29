"""Retry the actual missing-mirror refusal, then finish every canonical command."""
import datetime,hashlib,json,os,signal,subprocess,time
from pathlib import Path
from tree_refinement_h6_source import load,W
load();f=W/'tree-refinement-h7-manual-working-preparation.json';prep=json.loads(f.read_text())
root=Path(prep['workspace']);app=root/'chicago/4d'
old=json.loads((W/'tree-refinement-h7-manual-canonical-resume-progress.json').read_text())['rows']
manifest_file=app/'tools/derived_manifest.json';manifest=json.loads(manifest_file.read_text());n=len(manifest['steps'])
assert all(row['exit_code']==0 and not row['timed_out'] for row in old[:-1])
failed=old[-1];assert failed['manifest_step']==n==209 and failed['exit_code']==1 and not failed['timed_out']
assert 'the mirror is not published' in Path(failed['log']).read_text()
assert (root/'site/4d/build.json').is_file(),'Finish the original publisher before resuming'
commands=[('retry-original-missing-mirror-step',n,manifest['steps'][-1]['command'])]
commands += [('second-pass',i+1,row['command']) for i,row in enumerate(manifest['second_pass'])]
commands += [('settled-canonical-tail',None,['node','tools/rederive.mjs','--tail',manifest['after_the_pass']['tail_from']]),
             ('ticket-reconcile',None,['node','tools/ticket.mjs','reconcile','--base','origin/dev']),
             ('required-post-reconcile-tail',None,['node','tools/rederive.mjs','--tail','tools/compile_scene.py']),
             ('canonical-publisher',None,['bash','tools/publish.sh'])]
env=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(name,None)
env.update(PATH='/tmp/tree-refinement-packages/usr/bin:/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+env['PATH'],NPM_CONFIG_PREFIX='/workspace/work/node22',NODE_PATH='/workspace/work/node22/lib/node_modules',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
rows=[]
for number,(phase,step,command) in enumerate(commands,1):
 log=W/f'tree-refinement-h7-manual-canonical-resume2-{number}.log';assert not log.exists()
 print(json.dumps({'phase':phase,'manifest_step':step,'command':command}),flush=True)
 started=time.monotonic();timed_out=False
 with log.open('wb') as out:
  child=subprocess.Popen(command,cwd=app,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
  # Canonical generation only. Every Native call retains its original 590s cap.
  try:code=child.wait(timeout=1800)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(child.pid,signal.SIGTERM)
   try:code=child.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
 row={'phase':phase,'manifest_step':step,'command':command,'exit_code':code,'timed_out':timed_out,
      'seconds':round(time.monotonic()-started,2),'log':str(log),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest()}
 rows.append(row)
 (W/'tree-refinement-h7-manual-canonical-resume2-progress.json').write_text(json.dumps({'complete':False,'rows':rows},indent=2)+'\n')
 print(json.dumps(row),flush=True)
 assert code==0 and not timed_out,log
subprocess.run(['git','add','-u'],cwd=root,check=True)
tree=subprocess.check_output(['git','write-tree'],cwd=root,text=True).strip()
q={'complete':True,'original_manifest_sha256':hashlib.sha256(manifest_file.read_bytes()).hexdigest(),
   'initial_timeout_receipt':'tree-refinement-h7-manual-canonical-prepare-progress.json',
   'first_resume_with_retained_setup_negative':'tree-refinement-h7-manual-canonical-resume-progress.json',
   'failed_original_step_retried_successfully':True,'no_original_command_skipped':True,
   'all_original_first_and_second_pass_commands_covered':True,
   'canonical_settled_and_post_reconcile_tails_complete':True,
   'setup_negative_never_counted_as_a_pass':failed,'rows':rows,
   'candidate_tree':tree,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-manual-canonical-recovery-qualification.json').write_text(json.dumps(q,indent=2)+'\n')
prep.update(canonical_prepare_complete=True,generated_outputs_pending_rebuild=False,candidate_tree=tree,
            canonical_preparation_resume='tree-refinement-h7-manual-canonical-recovery-qualification.json',time_utc=q['time_utc'])
temp=f.with_suffix('.json.pending');temp.write_text(json.dumps(prep,indent=2)+'\n');temp.replace(f)
load();print(json.dumps({'complete':True,'candidate_tree':tree,'no_application_commit_authored':True}),flush=True)
