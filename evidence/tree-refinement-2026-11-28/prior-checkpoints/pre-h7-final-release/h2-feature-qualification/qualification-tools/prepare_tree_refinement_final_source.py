"""Pin the official lap's result, preserving earlier Native proofs as earlier proofs."""
import datetime,hashlib,json,os,re,subprocess
from pathlib import Path
from vegetation_github_api_read import read
W=Path('/workspace/work');R=W/'better-trees-refinement';A=R/'chicago/4d'
s=json.loads((W/'tree-refinement-state.json').read_text());h=json.loads((W/'tree-refinement-release-authored.json').read_text())
reclaimed=json.loads((W/'tree-refinement-official-lap-reclaim.json').read_text());head=reclaimed['head']
assert not reclaimed.get('failed_lap_unchanged_head') and head!=h['head'],'An unchanged failed lap is never a new qualified source'
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env['PATH']='/workspace/work/node22/bin:'+env['PATH']
def git(*args):return subprocess.check_output(['git',*args],cwd=R,env=env)
def txt(*args):return git(*args).decode().strip()
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
p=read('repos/kevinrhaas/chicago/pulls/2443');assert p['draft'] and p['state']=='open' and p['head']['sha']==head
assert txt('rev-parse','HEAD')==h['head'] and not txt('status','--porcelain')
subprocess.run(['git','fetch','origin','+refs/heads/'+s['branch']+':refs/remotes/origin/'+s['branch'],'+refs/heads/dev:refs/remotes/origin/dev'],cwd=R,env=env,check=True)
assert txt('rev-parse','origin/'+s['branch'])==head
subprocess.run(['git','merge','--ff-only','origin/'+s['branch']],cwd=R,env=env,check=True)
assert txt('rev-parse','HEAD')==head and not txt('status','--porcelain')
subprocess.run(['git','merge-base','--is-ancestor',h['head'],head],cwd=R,env=env,check=True)
base=txt('merge-base',head,'origin/dev')
old=json.loads((W/'tree-refinement-native-source.json').read_text())
for path,sha in old['source_sha256'].items():
 if '/renderers/web/js/' in path and not path.endswith(('/main.js','/changelog.js')):
  assert digest(R/path)==sha,path
path='chicago/4d/data/street_trees/1871.json';assert digest(R/path)==old['source_sha256'][path]
def changes(raw):return [x for x in raw.decode().splitlines() if x.startswith(('+','-')) and not x.startswith(('+++','---'))]
path='chicago/4d/renderers/web/js/main.js'
assert changes(git('diff',h['upstream'],h['head'],'--',path))==changes(git('diff',base,head,'--',path))
path='chicago/4d/docs/STATUS.md';assert (R/path).read_bytes().endswith(git('show',base+':'+path))
path='chicago/4d/docs/LIBERTIES.md'
prior_base=git('show',h['upstream']+':'+path);prior=git('show',h['head']+':'+path)
assert prior.startswith(prior_base)
assert (R/path).read_bytes()==git('show',base+':'+path)+prior[len(prior_base):]
paths=set(old['source_sha256'])|set(old.get('source_absent',[]))|set(txt('diff','--name-only',h['head'],head).splitlines())
present=sorted(x for x in paths if (R/x).is_file());absent=sorted(x for x in paths if not (R/x).exists())
assert len(present)+len(absent)==len(paths)
counter="import fs from 'node:fs';import {declaredSteps} from './tools/measure_step_isolation.mjs';console.log(declaredSteps(fs.readFileSync('tools/check.sh','utf8')).length)"
ordinary=int(subprocess.check_output(['node','--input-type=module','-e',counter],cwd=A,env=env,text=True).strip())
prereq=len(re.findall(r'^every_part (?:step|selftest) ',(A/'tools/check.sh').read_text(),re.M));assert prereq==3
proof={'phase':'official-generated-lap-result','head':head,'tree':txt('rev-parse','HEAD^{tree}'),'base':base,'previous_qualified_head':h['head'],
 'previous_native_qualification':'tree-refinement-native-qualification.json','previous_native_qualification_sha256':digest(W/'tree-refinement-native-qualification.json'),
 'feature_native_qualification':'tree-refinement-feature-native-qualification.json','official_lap_handoff':'tree-refinement-official-lap-handoff.json',
 'source_sha256':{x:digest(R/x) for x in present},'source_absent':absent,'declared_steps':ordinary,'every_part_steps':prereq,'runtime_steps':ordinary+prereq,
 'feature_changes_preserved':True,'current_source_native':'PENDING: only complete CI on this exact source may qualify it',
 'preflight_prefix':'tree-refinement-final-preflight','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
target=W/'tree-refinement-final-source.json';assert not target.exists();target.write_text(json.dumps(proof,indent=2)+'\n')
s.update(head=head,source_tree=proof['tree'],base=base,stage='official lap source pinned; fresh Native CI, preflight, browser and stock measurements required')
(W/'tree-refinement-state.json').write_text(json.dumps(s,indent=2)+'\n')
print(json.dumps({k:proof[k] for k in ['head','tree','base','declared_steps','every_part_steps','runtime_steps','current_source_native']}))
