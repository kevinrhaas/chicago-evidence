"""Save only the exact fully Native-qualified staged manual integration."""
import datetime,hashlib,json,os,subprocess
from pathlib import Path
from tree_refinement_h6_source import load as previous_load,W
from vegetation_github_api_read import read

previous=previous_load()
nativefile=W/'tree-refinement-h7-working-native-qualification.json'
native=json.loads(nativefile.read_text())
assert native['complete'] and native['native_before_manual_integration_commit']
assert native['coverage32']==[1]*32 and native['unique_runtime_steps']==native['runtime_steps']
prep=json.loads((W/'tree-refinement-h7-manual-working-preparation.json').read_text())
preservefile=W/'tree-refinement-h7-working-preservation.json';preserve=json.loads(preservefile.read_text())
assert preserve['complete'] and native['candidate_tree']==prep['candidate_tree']==preserve['candidate_tree']
assert hashlib.sha256(preservefile.read_bytes()).hexdigest()==native['preservation_sha256']
root=Path(prep['workspace']);app=root/'chicago/4d'
env=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(name,None)
env.update(PATH='/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+env['PATH'],NPM_CONFIG_PREFIX='/workspace/work/node22',NODE_PATH='/workspace/work/node22/lib/node_modules')
def git(*args):return subprocess.check_output(['git',*args],cwd=root,env=env,text=True).strip()
assert git('rev-parse','HEAD')==native['head_before_manual_commit']==prep['from_head']
assert git('rev-parse','MERGE_HEAD')==native['dev']==prep['dev']
assert not git('ls-files','--others','--exclude-standard')
subprocess.run(['git','diff','--cached','--quiet',native['candidate_tree']],cwd=root,env=env,check=True)
assert not git('diff','--name-only')
for row in native['parts']:
 assert hashlib.sha256(Path(row['log']).read_bytes()).hexdigest()==row['log_sha256']
 if row['passed']:assert row['exit_code']==0 and not row['timed_out']
sfile=W/'tree-refinement-state.json';s=json.loads(sfile.read_text());branch='refs/heads/'+s['branch']
assert s['lap_owned'] and git('ls-remote','origin',s['lap_marker_ref']).split()[0]==s['lap_marker_oid']
assert git('ls-remote','origin',branch).split()[0]==prep['from_head']
pr=read('repos/kevinrhaas/chicago/pulls/2443')
assert pr['draft'] and not pr['merged'] and pr['head']['sha']==prep['from_head']
base=git('merge-base','origin/dev','HEAD')
with (W/'tree-refinement-h7-before-manual-commit-contracts.log').open('w') as out:
 for command in (['node','tools/check-changelog.mjs'],['node','tools/check-changelog-entry.mjs',base,'HEAD'],['node','tools/resolve_id_collisions.mjs','--base','origin/dev','--check']):
  subprocess.run(command,cwd=app,env=env,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=120)
subprocess.run(['git','diff','--cached','--quiet',native['candidate_tree']],cwd=root,env=env,check=True)
assert not git('diff','--name-only')
recordfile=W/'tree-refinement-h7-authored-integration.json';proof_file=W/'tree-refinement-h7-manual-source.json'
assert not recordfile.exists() and not proof_file.exists()
message='Merge current Dev into Better Trees; preserve clearances and Huntoon grove'
with (W/'tree-refinement-h7-manual-integration-commit.log').open('w') as out:
 subprocess.run(['git','commit','-m',message],cwd=root,env=env,stdout=out,stderr=subprocess.STDOUT,check=True)
head=git('rev-parse','HEAD');tree=git('rev-parse','HEAD^{tree}');parents=git('show','-s','--format=%P','HEAD').split()
assert tree==native['candidate_tree'] and parents==[prep['from_head'],prep['dev']]
assert int(git('show','-s','--format=%ct','HEAD'))>=int(datetime.datetime.fromisoformat(native['time_utc']).timestamp())
record={'complete':True,'head':head,'tree':tree,'parents':parents,'from_head':prep['from_head'],
        'dev':prep['dev'],'complete_native_before_commit':True,'native_qualification':nativefile.name,
        'native_qualification_sha256':hashlib.sha256(nativefile.read_bytes()).hexdigest(),
        'pushed':False,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
recordfile.write_text(json.dumps(record,indent=2)+'\n')
assert git('ls-remote','origin',branch).split()[0]==prep['from_head']
with (W/'tree-refinement-h7-manual-integration-push.log').open('w') as out:
 subprocess.run(['git','push','origin','HEAD:'+branch],cwd=root,env=env,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=180)
assert git('ls-remote','origin',branch).split()[0]==head
record['pushed']=True;recordfile.write_text(json.dumps(record,indent=2)+'\n')
paths=set(previous['source_sha256'])|set(previous['source_absent'])|set(git('diff','--name-only',previous['head'],head).splitlines())
present=sorted(path for path in paths if (root/path).is_file());absent=sorted(path for path in paths if not (root/path).exists())
names=['tree-refinement-h6-source.json','tree-refinement-h5-source.json','tree-refinement-h5-authored-integration.json',
       'tree-refinement-h5-working-native-qualification.json','tree-refinement-h5-working-preservation.json',
       'tree-refinement-official-snow-integration.json','tree-refinement-h7-manual-canonical-recovery-qualification.json',
       'tree-refinement-h7-canonical-metadata-normalization.json',nativefile.name,preservefile.name,recordfile.name]
proof={'phase':'manual-current-dev-integration','integration_method':'manual source-conflict resolution and canonical regeneration, complete original Native before commit',
       'head':head,'tree':tree,'base':prep['dev'],'dev_at_pin':git('ls-remote','origin','refs/heads/dev').split()[0],
       'previous_head':previous['head'],'previous_manual_head':previous['previous_manual_head'],'previous_manual_tree':previous['previous_manual_tree'],
       'previous_automation_head':prep['from_head'],'official_history_receipt':'tree-refinement-official-snow-integration.json',
       'current_manual_native_qualification':nativefile.name,'current_manual_authored_integration':recordfile.name,
       'previous_proofs_sha256':{name:hashlib.sha256((W/name).read_bytes()).hexdigest() for name in names},
       'feature_changes_preserved':True,'owned_files':preserve['owned_files'],'exact_preserved_files':preserve['exact_preserved_tree_files'],
       'accepted_upstream_extensions':preserve['accepted_upstream_extensions'],
       'source_sha256':{path:hashlib.sha256((root/path).read_bytes()).hexdigest() for path in present},'source_absent':absent,
       'includes_1871_seasons_and_snow':True,'all_upstream_liberties_preserved':True,'compiled_liberty_count':preserve['compiled_liberty_count'],
       'upstream_ground_tree_positions_and_cards_preserved':True,'street_tree_records':preserve['renderer_tree_records'],
       'street_trees':preserve['street_trees'],'ground_trees':preserve['ground_trees'],'street_trees_relocated':preserve['street_trees_relocated_against_current_dev'],
       'declared_steps':native['declared_steps'],'every_part_steps':native['every_part_steps'],'runtime_steps':native['runtime_steps'],
       'preflight_prefix':'tree-refinement-h7-manual-preflight','native_before_authored_integration_commit':True,
       'time_utc':record['time_utc']}
proof_file.write_text(json.dumps(proof,indent=2)+'\n')
s.update(head=head,source_tree=tree,base=prep['dev'],repo=str(root),source_receipt=proof_file.name,release_active_prefix='tree-refinement-h7',
         release_head=head,current_dev_integration_required=True,current_manual_source_receipt=proof_file.name,integration_method=proof['integration_method'],stage='Manual integration fully Native-gated before commit and pushed; canonical refresh must add later Dev before final release qualification',
         manual_integration_native_complete=True,manual_integration_native_qualification=nativefile.name,
         current_head_ci_complete=False,native_ci_complete=False,current_head_local_preflight_complete=False,current_head_seasonal_review_complete=False,
         current_head_individually_inspected_images=0,all_feature_head_release_qualifications_complete=False,
         current_head_required_native_checks=native['runtime_steps'],native_runtime_checks_expected=native['runtime_steps'],native_passed_parts=[],
         current_head_release_dispatches='tree-refinement-h7-push-dispatch.json',native_prefix='tree-refinement-h7-final-ci/native-merge',
         final_native_qualification='tree-refinement-h7-final-native-qualification.json',final_visual_qualification='tree-refinement-h7-final-visual-qualification.json',
         manual_visual_review='tree-refinement-h7-final-manual-visual-review.json',current_head_supplemental_visual_review='tree-refinement-h7-final-spring-fall-visual-review.json',
         release_ci_index='tree-refinement-h7-final-ci-index.json',release_visuals='tree-refinement-h7-current-visuals',
         stock_reports_retained=0,stock_reports_expected=15,current_native_status='Complete staged-source Native passed before the actual manual commit; post-push source-bound CI/release qualification remains required.',time_utc=record['time_utc'])
sfile.write_text(json.dumps(s,indent=2)+'\n')
from tree_refinement_h7_manual_source import load
load();print(json.dumps(record),flush=True)
