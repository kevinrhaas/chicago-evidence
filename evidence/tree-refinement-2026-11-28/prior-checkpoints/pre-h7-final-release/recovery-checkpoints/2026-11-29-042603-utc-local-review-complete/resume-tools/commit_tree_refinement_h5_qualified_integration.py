"""Commit and push the exact fully Native-qualified manual working tree."""
import datetime,hashlib,json,os,subprocess
from pathlib import Path
from tree_refinement_h4_source import load,W,R as original
from vegetation_github_api_read import read
p=load();nativefile=W/'tree-refinement-h5-working-native-qualification.json';q=json.loads(nativefile.read_text())
assert q['complete'] and q['native_before_manual_integration_commit'] and q['coverage32']==[1]*32
assert q['unique_runtime_steps']==q['runtime_steps'] and q['feature_head']==p['head']
root=Path(q['workspaces'][0]);app=root/'chicago/4d';env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env['PATH']='/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+env['PATH']
env.update(NPM_CONFIG_PREFIX='/workspace/work/node22',NODE_PATH='/workspace/work/node22/lib/node_modules',PW_EXECUTABLE='/workspace/work/pw-browsers/chromium-1194/chrome-linux/chrome')
def git(*a,at=root):return subprocess.check_output(['git',*a],cwd=at,env=env,text=True).strip()
assert git('rev-parse','HEAD')==p['head'] and git('rev-parse','MERGE_HEAD')==q['dev']
assert not git('ls-files','--others','--exclude-standard'),'Unexpected untracked inputs must be reviewed before committing'
subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',q['candidate_tree']],cwd=root,check=True)
subprocess.run(['git','--no-optional-locks','diff','--quiet'],cwd=root,check=True)
for row in q['parts']:
 assert hashlib.sha256(Path(row['log']).read_bytes()).hexdigest()==row['log_sha256']
 if row['passed']:assert row['exit_code']==0 and not row['timed_out']
subprocess.run(['python',str(W/'qualify_tree_refinement_h5_working_preservation.py')],env=env,check=True)
sfile=W/'tree-refinement-state.json';s=json.loads(sfile.read_text());branch='refs/heads/'+s['branch']
assert s['lap_owned'] and git('ls-remote','origin',s['lap_marker_ref']).split()[0]==s['lap_marker_oid']
assert git('ls-remote','origin',branch).split()[0]==p['head']
pr=read('repos/kevinrhaas/chicago/pulls/2443');assert pr['draft'] and not pr['merged'] and pr['head']['sha']==p['head']
base=git('merge-base','origin/dev','HEAD')
# The supplemental browser check is outside Native. Its actual failure is
# reproduced on pristine Dev with identical test and portal Git objects. Keep
# that negative result for release review; it does not prevent this source save.
control_file=W/'tree-refinement-h5-cloud-boot-upstream-control.json'
control=json.loads(control_file.read_text())
assert control['complete'] and control['exit_code']==1 and control['upstream_dev']==q['dev']
assert control['tree_integration']==q['candidate_tree']
assert all(len(set(v.values()))==1 for v in control['test_and_entire_portal_identical_git_objects'].values())
assert hashlib.sha256(Path(control['log']).read_bytes()).hexdigest()==control['log_sha256']
assert 'ready, yet' in Path(control['log']).read_text()
commands=[['node','tools/check-changelog.mjs'],['node','tools/check-changelog-entry.mjs',base,'HEAD'],['node','tools/resolve_id_collisions.mjs','--base','origin/dev','--check']]
with (W/'tree-refinement-h5-before-commit-contracts.log').open('w') as out:
 for command in commands:subprocess.run(command,cwd=app,env=env,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=120)
subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',q['candidate_tree']],cwd=root,check=True)
for key in ('user.name','user.email'):
 if not subprocess.run(['git','config','--get',key],cwd=root,env=env,stdout=subprocess.DEVNULL).returncode:continue
 value=git('config','--get',key,at=original);assert value
 subprocess.run(['git','config',key,value],cwd=root,env=env,check=True)
receipt=W/'tree-refinement-h5-authored-integration.json';assert not receipt.exists()
with (W/'tree-refinement-h5-integration-commit.log').open('w') as out:
 subprocess.run(['git','commit','-m','Merge dev into Better Trees refinement; preserve shared research entries'],cwd=root,env=env,stdout=out,stderr=subprocess.STDOUT,check=True)
head=git('rev-parse','HEAD');tree=git('rev-parse','HEAD^{tree}');parents=git('show','-s','--format=%P','HEAD').split()
assert tree==q['candidate_tree'] and parents==[p['head'],q['dev']]
assert int(git('show','-s','--format=%ct','HEAD'))>=int(datetime.datetime.fromisoformat(q['time_utc']).timestamp())
record={'complete':True,'head':head,'tree':tree,'parents':parents,'previous_feature_head':p['head'],'dev':q['dev'],'complete_native_before_commit':True,'native_qualification':nativefile.name,'native_qualification_sha256':hashlib.sha256(nativefile.read_bytes()).hexdigest(),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
record.update(supplemental_cloud_boot='Failed both the integration and pristine unchanged Dev; retained as a negative, never counted as a pass. Source save only; current-head release checks still required.',supplemental_upstream_control=control_file.name)
receipt.write_text(json.dumps(record,indent=2)+'\n')
paths=set(p['source_sha256'])|set(p['source_absent'])|set(git('diff','--name-only',p['head'],head).splitlines())
present=sorted(x for x in paths if (root/x).is_file());absent=sorted(x for x in paths if not (root/x).exists())
previous=['tree-refinement-h4-source.json',*[f'tree-refinement-h4-final-{k}-qualification.json' for k in ('native','smoke','stock-grid','visual','auxiliary')],'tree-refinement-h4-final-latest-dev-compatibility-qualification.json','tree-refinement-h5-working-native-qualification.json','tree-refinement-h5-working-preservation.json','tree-refinement-h5-canonical-resume-qualification.json',control_file.name]
proof={'phase':'manual-current-dev-integration','integration_method':'manual additive-conflict resolution and canonical regeneration after complete working-source Native','head':head,'tree':tree,'base':q['dev'],'dev_at_pin':q['dev'],'previous_qualified_head':p['head'],'previous_proofs_sha256':{n:hashlib.sha256((W/n).read_bytes()).hexdigest() for n in previous},'feature_changes_preserved':True,'exact_preserved_files':p['exact_preserved_files'],'source_sha256':{x:hashlib.sha256((root/x).read_bytes()).hexdigest() for x in present},'source_absent':absent,'declared_steps':q['declared_steps'],'every_part_steps':q['every_part_steps'],'runtime_steps':q['runtime_steps'],'preflight_prefix':'tree-refinement-h5-final-preflight','native_before_authored_integration_commit':True,'time_utc':record['time_utc']}
target=W/'tree-refinement-h5-source.json';assert not target.exists();target.write_text(json.dumps(proof,indent=2)+'\n')
assert git('ls-remote','origin',branch).split()[0]==p['head']
with (W/'tree-refinement-h5-integration-push.log').open('w') as out:
 subprocess.run(['git','push','origin','HEAD:'+branch],cwd=root,env=env,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=180)
assert git('ls-remote','origin',branch).split()[0]==head
record['pushed']=True;receipt.write_text(json.dumps(record,indent=2)+'\n')
s.update(head=head,source_tree=tree,base=q['dev'],repo=str(root),release_active_prefix='tree-refinement-h5',source_receipt=target.name,manual_integration_native_complete=True,manual_integration_native_qualification=nativefile.name,stage='Fully Native-qualified manual integration pushed; fresh H5 release CI, preflight and published seasonal checks required',time_utc=record['time_utc']);sfile.write_text(json.dumps(s,indent=2)+'\n')
from tree_refinement_h5_source import load as newload
newload();print(json.dumps(record))
