"""Prepare an isolated, staged copy of the exact successful teardown experiment.

No application commit is made. The Native-qualified H7 source stays frozen.
Only after a complete successful corrected diagnostic may this add the same
hold to a new source and an independent Native reader, with private publishers.
"""
import datetime,difflib,hashlib,json,os,shutil,stat,subprocess
from pathlib import Path
from tree_refinement_h7_manual_source import load,W,R as previous
p=load();diagfile=W/'tree-refinement-h7-reload-hold-diagnostic-retry1.json'
diag=json.loads(diagfile.read_text())
assert diag['complete'] and diag['passed'] and diag['exit_code']==0 and not diag['timed_out']
assert diag['source_head']==p['head'] and diag['source_tree']==p['tree'] and not diag['source_modified']
assert not diag['final_release_coverage']
roots=[W/'tree-refinement-reload-native-a',W/'tree-refinement-reload-native-b']
assert all(not r.exists() for r in roots)
env=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(name,None)
env['PATH']=str(W/'node22/bin')+':'+env['PATH']
def git(root,*args):return subprocess.check_output(['git',*args],cwd=root,env=env)
def sha(file):
 with Path(file).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
rel='chicago/4d/tools/smoke_renderer.mjs';original=(previous/rel).read_text()
assert sha(previous/rel)==diag['original_harness_sha256']
start=original.index('  await page.evaluate(() => new Promise((done) => {',original.index('async function stillShot(page)'))
end=original.index('\n  try {',start);hold=original[start:end].replace('await page.evaluate(','await p.evaluate(',1)
needle='async function settlePictureWork(p, filesOnWire) {\n  const from = Date.now();';assert original.count(needle)==1
changed=original.replace(needle,needle+'\n'+hold,1)
tested=''.join(difflib.unified_diff(original.splitlines(keepends=True),changed.splitlines(keepends=True),fromfile='original-smoke-renderer',tofile='diagnostic-hold-before-settle'))
assert tested==(W/diag['patch']).read_text()
assert changed.replace(needle+'\n'+hold,needle,1)==original
entries=[]
for raw in git(previous,'ls-tree','-r','-z',p['head']).split(b'\0'):
 if not raw:continue
 meta,name=raw.split(b'\t',1);mode,kind,oid=meta.decode().split();assert kind=='blob'
 name=os.fsdecode(name);assert not Path(name).is_absolute() and '..' not in Path(name).parts
 entries.append((name,mode))
code={'.js','.mjs','.cjs','.py','.sh','.html','.css','.ts','.tsx','.jsx','.md'}
def private(name):return name.startswith(('site/','.github/','chicago/4d/tools/')) or Path(name).suffix in code or name in ('.gitignore','.gitattributes')
private_bytes=sum((previous/name).stat().st_size for name,mode in entries if mode!='120000' and private(name))
published=[]
for name in ('tree-refinement-h7-native-publisher-rehome.json','tree-refinement-h7-manual-publisher-rehome.json'):
 q=json.loads((W/name).read_text());assert q['complete'] and q['all_bytes_preserved'];published.append(q['bytes'])
assert shutil.disk_usage(W).free>2*private_bytes+2*max(published)+500_000_000
package=json.loads((previous/'chicago/4d/docs/RESEARCH/glessner-v4-recovery/manifest.json').read_text())
for i,root in enumerate(roots):
 source=previous if i==0 else roots[0]
 subprocess.run(['git','clone','--quiet','--shared','--no-checkout',str(source),str(root)],env=env,check=True)
 subprocess.run(['git','remote','set-url','origin',git(previous,'remote','get-url','origin').decode().strip()],cwd=root,env=env,check=True)
 subprocess.run(['git','read-tree',p['head']],cwd=root,env=env,check=True)
 subprocess.run(['git','update-ref','refs/remotes/origin/dev',p['base']],cwd=root,env=env,check=True)
 for name,mode in entries:
  src=source/name;dst=root/name;dst.parent.mkdir(parents=True,exist_ok=True)
  if mode=='120000':dst.symlink_to(os.readlink(src))
  elif private(name):shutil.copy2(src,dst)
  else:os.link(src,dst)
 for name,row in package['files'].items():
  src=previous/'chicago/4d'/name;dst=root/'chicago/4d'/name
  if not dst.exists():
   assert src.is_file() and src.stat().st_size==row['bytes'];dst.parent.mkdir(parents=True,exist_ok=True);os.link(src,dst)
 if i==0:(root/rel).write_text(changed)
 assert (root/rel).read_text()==changed
 subprocess.run(['git','add','--',rel],cwd=root,env=env,check=True)
 subprocess.run(['bash','chicago/4d/tools/setup-merge-drivers.sh'],cwd=root,env=env,stdout=subprocess.DEVNULL,check=True)
for root in (*roots,previous,W/'tree-refinement-latest-native-only',W/'better-trees-refinement',W/'tree-refinement-composition-native-a',W/'tree-refinement-composition-native-b'):
 subprocess.run(['git','update-index','--refresh'],cwd=root,env=env,stdout=subprocess.DEVNULL,check=True)
trees=[git(root,'write-tree').decode().strip() for root in roots];assert len(set(trees))==1
for root in roots:
 assert git(root,'rev-parse','HEAD').decode().strip()==p['head']
 assert git(root,'diff','--cached','--name-only').decode().splitlines()==[rel]
 assert not git(root,'diff','--name-only').strip() and not git(root,'ls-files','--others','--exclude-standard').strip()
 for name,value in p['source_sha256'].items():
  if name!=rel:assert sha(root/name)==value,name
 for name in p['source_absent']:assert not (root/name).exists(),name
load()
recovery=W/'tree-refinement-h8-working.patch';recovery.write_bytes(git(roots[0],'diff','--cached','--binary',p['head']))
record={'complete':True,'phase':'manual-smoke-lifecycle-fix','previous_head':p['head'],'previous_tree':p['tree'],'dev':p['base'],
        'candidate_tree':trees[0],'workspaces':[str(r) for r in roots],'source_parent':'tree-refinement-h7-manual-source.json',
        'source_parent_sha256':sha(W/'tree-refinement-h7-manual-source.json'),'diagnostic':diagfile.name,'diagnostic_sha256':sha(diagfile),
        'owned_files':[rel],'all_previous_source_bytes_and_refs_preserved':True,'exact_tested_teardown_addition_only':True,
        'original_assertions_caps_cpu_profiles_and_workflow_files_unchanged':True,
        'original_harness_sha256':sha(previous/rel),'new_harness_sha256':sha(roots[0]/rel),
        'recovery_patch':{'file':recovery.name,'sha256':sha(recovery),'bytes':recovery.stat().st_size},
        'private_bytes_per_workspace':private_bytes,'workspace_free_bytes':shutil.disk_usage(W).free,
        'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
output=W/'tree-refinement-h8-working-source.json';assert not output.exists();output.write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record),flush=True)
