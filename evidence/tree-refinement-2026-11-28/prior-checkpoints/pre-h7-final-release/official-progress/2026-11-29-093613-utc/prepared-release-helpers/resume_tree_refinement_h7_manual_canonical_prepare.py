"""Resume the canonical manifest sequence after the outer regeneration-call cap."""
import datetime,hashlib,json,os,re,signal,subprocess,time
from pathlib import Path
from tree_refinement_h6_source import load,W
p=load();prepfile=W/'tree-refinement-h7-manual-working-preparation.json';prep=json.loads(prepfile.read_text());root=Path(prep['workspace']);app=root/'chicago/4d'
progress=W/'tree-refinement-h7-manual-canonical-prepare-progress.json'
for attempt in range(90):
 if progress.exists():
  previous=json.loads(progress.read_text())['rows']
  if previous and previous[0]['timed_out']:break
  if previous and previous[0]['exit_code']!=0:raise AssertionError('Actual regeneration failure requires investigation')
 if json.loads(prepfile.read_text())['canonical_prepare_complete']:raise SystemExit('Initial canonical sequence completed; no resume needed')
 time.sleep(10)
else:raise AssertionError('No completed original regeneration result to resume')
assert len(previous)==1 and previous[0]['timed_out']
log0=W/'tree-refinement-h7-manual-canonical-prepare-1.log';text=log0.read_text();assert '  FAILED:' not in text
manifest_file=app/'tools/derived_manifest.json';manifest=json.loads(manifest_file.read_text());n=len(manifest['steps'])
started=re.findall(r'^  \[(\d+)/'+str(n)+r'\] (.+)$',text,re.M)
assert started and [int(v[0]) for v in started]==list(range(1,len(started)+1)),'Resume only an interrupted first pass; inspect any later-phase interruption'
for number,command in started:assert command==' '.join(manifest['steps'][int(number)-1]['command'])
last=int(started[-1][0]);assert last<=n and '[second pass ' not in text
commands=[('remaining-first-pass',i+1,s['command']) for i,s in enumerate(manifest['steps']) if i>=last-1]
commands += [('second-pass',i+1,s['command']) for i,s in enumerate(manifest.get('second_pass',[]))]
commands += [('settled-canonical-tail',None,['node','tools/rederive.mjs','--tail',manifest['after_the_pass']['tail_from']]),('ticket-reconcile',None,['node','tools/ticket.mjs','reconcile','--base','origin/dev']),('required-post-reconcile-tail',None,['node','tools/rederive.mjs','--tail','tools/compile_scene.py']),('canonical-publisher',None,['bash','tools/publish.sh'])]
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env.update(NPM_CONFIG_PREFIX='/workspace/work/node22',NODE_PATH='/workspace/work/node22/lib/node_modules',PATH='/tmp/tree-refinement-packages/usr/bin:/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+env['PATH'],OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
rows=[];started_at=time.monotonic()
for call,(phase,number,command) in enumerate(commands,1):
 log=W/f'tree-refinement-h7-manual-canonical-resume-{call}.log';assert not log.exists();start=time.monotonic();timed_out=False
 print(json.dumps({'phase':phase,'manifest_step':number,'command':command}),flush=True)
 with log.open('wb') as out:
  child=subprocess.Popen(command,cwd=app,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
  # These are generation calls, not Native or performance gates. Native keeps its original 590-second outer cap.
  try:code=child.wait(timeout=1800)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(child.pid,signal.SIGTERM)
   try:code=child.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
 row={'phase':phase,'manifest_step':number,'command':command,'exit_code':code,'timed_out':timed_out,'seconds':round(time.monotonic()-start,2),'log':str(log),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest()};rows.append(row)
 (W/'tree-refinement-h7-manual-canonical-resume-progress.json').write_text(json.dumps({'complete':False,'rows':rows},indent=2)+'\n');print(json.dumps(row),flush=True)
 assert code==0 and not timed_out,log
subprocess.run(['git','add','-u'],cwd=root,check=True)
tree=subprocess.check_output(['git','write-tree'],cwd=root,text=True).strip()
rec={'complete':True,'initial_interrupted_command':previous[0],'completed_initial_first_pass_steps':last-1,'resumed_from_manifest_step':last,'original_manifest_sha256':hashlib.sha256(manifest_file.read_bytes()).hexdigest(),'all_original_first_pass_commands_covered':True,'all_original_second_pass_commands_covered':True,'canonical_settled_tail_and_required_post_reconcile_tail_complete':True,'rows':rows,'seconds':round(time.monotonic()-started_at,2),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-manual-canonical-resume-qualification.json').write_text(json.dumps(rec,indent=2)+'\n')
prep.update(canonical_prepare_complete=True,generated_liberties_pending_canonical_rederive=False,candidate_tree=tree,canonical_preparation_resume='tree-refinement-h7-manual-canonical-resume-qualification.json',time_utc=rec['time_utc']);prepfile.write_text(json.dumps(prep,indent=2)+'\n')
load();print(json.dumps({'complete':True,'candidate_tree':tree,'no_commit_authored':True}),flush=True)
