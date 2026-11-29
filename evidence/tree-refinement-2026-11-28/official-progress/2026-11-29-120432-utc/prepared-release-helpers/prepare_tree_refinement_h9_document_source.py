"""Relocate only our roadmap addition, preserving every existing byte."""
import datetime,hashlib,json,os,subprocess,tempfile
from pathlib import Path
from tree_refinement_h8_manual_source import load,W

previous=load();old=W/'tree-refinement-latest-release';root=W/'tree-refinement-roadmap-native-a'
assert old.is_dir() and not root.exists()
env=dict(os.environ)
for key in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(key,None)
def git(at,*args):return subprocess.check_output(['git',*args],cwd=at,env=env)
assert git(old,'rev-parse','HEAD').decode().strip()==previous['head']
assert not git(old,'--no-optional-locks','status','--porcelain')
name='chicago/4d/docs/ROADMAP.md'
base=git(old,'show',previous['base']+':'+name);ours=(old/name).read_bytes()
assert ours.endswith(base) and len(ours)>len(base)
addition=ours[:-len(base)];assert addition.startswith(b'## T-3740 / T-3833') and base.endswith(b'\n')
assert addition.count(b'## ')==1 and addition.endswith(b'\n\n')
changed=base+b'\n'+addition
dev='33ff151582a051d5c419e29cbf99b927be26d14a';upstream=git(old,'show',dev+':'+name)
with tempfile.TemporaryDirectory() as directory:
 paths=[]
 for label,data in [('ours',changed),('base',base),('theirs',upstream)]:
  file=Path(directory)/label;file.write_bytes(data);paths.append(str(file))
 merge=subprocess.run(['git','merge-file','-p','--diff3',*paths],capture_output=True)
 assert merge.returncode==0 and merge.stdout==upstream+b'\n'+addition
os.rename(old,root)
file=root/name;assert file.stat().st_nlink==1
file.write_bytes(changed)
subprocess.run(['git','add','--',name],cwd=root,env=env,check=True)
assert git(root,'diff','--cached','--name-only').decode().strip()==name
assert not git(root,'diff','--name-only')
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
for path,value in previous['source_sha256'].items():
 if path!=name:assert digest(root/path)==value,path
patch=git(root,'diff','--cached','--binary');pf=W/'tree-refinement-h9-working.patch';assert not pf.exists();pf.write_bytes(patch)
q={'complete':True,'phase':'manual-roadmap-conflict-resolution','previous_head':previous['head'],'previous_tree':previous['tree'],
   'dev':previous['base'],'candidate_tree':git(root,'write-tree').decode().strip(),'workspaces':[str(root)],
   'source_parent':'tree-refinement-h8-manual-source.json','source_parent_sha256':digest(W/'tree-refinement-h8-manual-source.json'),
   'owned_files':[name],'roadmap_sha256':digest(file),'unchanged_existing_roadmap_sha256':hashlib.sha256(base).hexdigest(),
   'own_section_sha256':hashlib.sha256(addition).hexdigest(),'own_section_bytes':len(addition),
   'all_previous_source_bytes_and_refs_preserved_except_owned_section_location':True,
   'no_existing_roadmap_byte_changed':True,'own_section_wording_preserved':True,
   'actual_upstream_merge_file_exit':merge.returncode,'actual_upstream':dev,
   'actual_upstream_merged_bytes_are_upstream_plus_verbatim_owned_section':True,
   'no_application_code_assertions_caps_cpu_profiles_or_workflow_files_changed':True,
   'recovery_patch':{'file':pf.name,'bytes':len(patch),'sha256':digest(pf)},
   'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
out=W/'tree-refinement-h9-working-source.json';assert not out.exists();out.write_text(json.dumps(q,indent=2)+'\n')
load();print(json.dumps(q),flush=True)
