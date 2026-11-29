"""Commit and push only the fully Native-qualified exact teardown addition."""
import datetime,hashlib,json,os,subprocess
from pathlib import Path
from tree_refinement_h7_manual_source import load,W
from vegetation_github_api_read import read
previous=load();prepfile=W/'tree-refinement-h8-working-source.json';prep=json.loads(prepfile.read_text())
nf=W/'tree-refinement-h8-working-native-qualification.json';native=json.loads(nf.read_text())
assert native['complete'] and native['coverage32']==[1]*32 and native['unique_runtime_steps']==native['runtime_steps']==previous['runtime_steps']
assert native['candidate_tree']==prep['candidate_tree'] and native['head_before_manual_commit']==previous['head']==prep['previous_head']
def digest(path):
 with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
assert native['working_source_sha256']==digest(prepfile)
for row in native['parts']:
 assert digest(row['log'])==row['log_sha256']
 if row['passed']:assert row['exit_code']==0 and not row['timed_out']
root=Path(prep['workspaces'][0]);env=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(name,None)
env.update(PATH=str(W/'node22/bin')+':'+str(W/'vegetation-venv/bin')+':'+env['PATH'],NPM_CONFIG_PREFIX=str(W/'node22'),NODE_PATH=str(W/'node22/lib/node_modules'))
def git(*args):return subprocess.check_output(['git',*args],cwd=root,env=env,text=True).strip()
assert git('rev-parse','HEAD')==previous['head']
assert git('diff','--cached','--name-only')=='chicago/4d/tools/smoke_renderer.mjs'
subprocess.run(['git','diff','--cached','--quiet',native['candidate_tree']],cwd=root,env=env,check=True)
assert not git('diff','--name-only') and not git('ls-files','--others','--exclude-standard')
statefile=W/'tree-refinement-state.json';s=json.loads(statefile.read_text());branch='refs/heads/'+s['branch']
assert s['lap_owned'] and git('ls-remote','origin',s['lap_marker_ref']).split()[0]==s['lap_marker_oid']
assert git('ls-remote','origin',branch).split()[0]==previous['head']
pr=read('repos/kevinrhaas/chicago/pulls/2443');assert pr['draft'] and not pr['merged'] and pr['head']['sha']==previous['head']
with (W/'tree-refinement-h8-before-commit-contracts.log').open('w') as out:
 for command in (['node','tools/check-changelog.mjs'],['node','tools/check-changelog-entry.mjs',previous['base'],'HEAD'],['node','tools/resolve_id_collisions.mjs','--base','origin/dev','--check']):
  subprocess.run(command,cwd=root/'chicago/4d',env=env,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=120)
recordfile=W/'tree-refinement-h8-authored-fix.json';proof_file=W/'tree-refinement-h8-manual-source.json'
assert not recordfile.exists() and not proof_file.exists()
with (W/'tree-refinement-h8-manual-fix-commit.log').open('w') as out:
 subprocess.run(['git','commit','-m','Let departing smoke scenes finish texture work before reloading'],cwd=root,env=env,stdout=out,stderr=subprocess.STDOUT,check=True)
head=git('rev-parse','HEAD');tree=git('rev-parse','HEAD^{tree}');parents=git('show','-s','--format=%P','HEAD').split()
assert tree==native['candidate_tree'] and parents==[previous['head']]
assert int(git('show','-s','--format=%ct','HEAD'))>=int(datetime.datetime.fromisoformat(native['time_utc']).timestamp())
record={'complete':True,'head':head,'tree':tree,'parents':parents,'from_head':previous['head'],'dev':previous['base'],
        'method':'Only exact tested hold in departing-page texture settle; all prior feature source preserved',
        'complete_native_before_commit':True,'native_qualification':nf.name,'native_qualification_sha256':digest(nf),
        'working_source_preparation':prepfile.name,'working_source_preparation_sha256':digest(prepfile),
        'pushed':False,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
recordfile.write_text(json.dumps(record,indent=2)+'\n')
assert git('ls-remote','origin',branch).split()[0]==previous['head']
with (W/'tree-refinement-h8-manual-fix-push.log').open('w') as out:
 subprocess.run(['git','push','origin','HEAD:'+branch],cwd=root,env=env,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=180)
assert git('ls-remote','origin',branch).split()[0]==head
record['pushed']=True;recordfile.write_text(json.dumps(record,indent=2)+'\n')
proof={**previous,'phase':'manual-smoke-lifecycle-fix','head':head,'tree':tree,'base':previous['base'],
       'dev_at_pin':git('ls-remote','origin','refs/heads/dev').split()[0],
       'integration_method':'Exact diagnostic-supported retiring-renderer hold; complete unchanged original Native before one-parent manual commit',
       'previous_head':previous['head'],'previous_tree':previous['tree'],'previous_manual_head':previous['head'],'previous_manual_tree':previous['tree'],
       'previous_manual_source_receipt':'tree-refinement-h7-manual-source.json',
       'current_manual_native_qualification':nf.name,'current_manual_authored_integration':recordfile.name,
       'previous_proofs_sha256':{name:digest(W/name) for name in ['tree-refinement-h7-manual-source.json',nf.name,recordfile.name,prepfile.name,prep['diagnostic']]},
       'owned_files':sorted(set(previous['owned_files'])|set(prep['owned_files'])),
       'source_sha256':{**previous['source_sha256'],'chicago/4d/tools/smoke_renderer.mjs':digest(root/'chicago/4d/tools/smoke_renderer.mjs')},
       'original_smoke_assertions_caps_cpu_profiles_and_workflow_files_preserved':True,
       'original_harness_sha256':prep['original_harness_sha256'],'harness_sha256':prep['new_harness_sha256'],
       'declared_steps':native['declared_steps'],'every_part_steps':native['every_part_steps'],'runtime_steps':native['runtime_steps'],
       'time_utc':record['time_utc']}
for obsolete in ('previous_automation_head','official_history_receipt'):proof.pop(obsolete,None)
proof_file.write_text(json.dumps(proof,indent=2)+'\n')
s.update(head=head,source_tree=tree,base=proof['base'],repo=str(root),source_receipt=proof_file.name,current_manual_source_receipt=proof_file.name,
         stage='Tree integration and teardown fix each Native-qualified before manual commits and pushed; current-Dev canonical refresh and complete final release checks required',
         current_dev_integration_required=True,current_manual_source_immutable=True,current_head_ci_complete=False,native_ci_complete=False,
         current_head_local_preflight_complete=False,current_head_seasonal_review_complete=False,all_feature_head_release_qualifications_complete=False,
         manual_integration_native_complete=True,manual_integration_native_qualification=nf.name,current_head_required_native_checks=native['runtime_steps'],
         native_runtime_checks_expected=native['runtime_steps'],release_head=head,time_utc=record['time_utc'])
statefile.write_text(json.dumps(s,indent=2)+'\n')
from tree_refinement_h8_manual_source import load as latest_load
latest_load();print(json.dumps(record),flush=True)
