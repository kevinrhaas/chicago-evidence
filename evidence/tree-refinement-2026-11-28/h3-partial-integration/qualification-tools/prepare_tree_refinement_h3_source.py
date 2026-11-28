"""Pin the official integration without relabelling any H2 qualification."""
import datetime,hashlib,json,os,re,subprocess
from pathlib import Path
from vegetation_github_api_read import read
from tree_refinement_final_source import load as h2load
from tree_refinement_h3_source import W,R,A,digest

old=json.loads((W/'tree-refinement-final-source.json').read_text());assert old['head']=='32e1dbc55d0d13e15d0f5255c9835efcbd44cf27'
observed=json.loads((W/'tree-refinement-h3-observed.json').read_text());head=observed['head']
state=json.loads((W/'tree-refinement-state.json').read_text())
assert state['lap_owned'] and state['head']==head and head!=old['head']
env=dict(os.environ)
for key in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(key,None)
env['PATH']='/workspace/work/node22/bin:'+env['PATH']
def git(*args):return subprocess.check_output(['git',*args],cwd=R,env=env)
def txt(*args):return git(*args).decode().strip()
if txt('rev-parse','HEAD')==old['head']:h2load()
else:assert txt('rev-parse','HEAD')==head and not txt('status','--porcelain')
pr=read('repos/kevinrhaas/chicago/pulls/2443')
assert pr['state']=='open' and pr['draft'] and pr['head']['sha']==head
assert txt('ls-remote','origin',state['lap_marker_ref']).split()[0]==state['lap_marker_oid']
subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin',head],cwd=R,env=env,check=True)
subprocess.run(['git','merge-base','--is-ancestor',old['head'],head],cwd=R,env=env,check=True)
dev=txt('ls-remote','origin','refs/heads/dev').split()[0]
subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin',dev],cwd=R,env=env,check=True)
base=txt('merge-base',head,dev)
assert base!=old['head']
subprocess.run(['git','merge','--ff-only',head],cwd=R,env=env,check=True)
assert txt('rev-parse','HEAD')==head and not txt('status','--porcelain')
fixed=[]
for path in txt('diff','--name-only',old['base'],old['head']).splitlines():
 if path.startswith('chicago/4d/renderers/web/js/') and not path.endswith('/main.js'):
  assert git('show',old['head']+':'+path)==(R/path).read_bytes(),path
  fixed.append(path)
for path in ['chicago/4d/data/street_trees/1871.json','chicago/4d/changelog.d/T-3740.json',
             'chicago/4d/tools/lay_1871_street_furniture.py','chicago/4d/tools/test_tree_phenology.mjs','chicago/4d/tools/test_tree_motion.mjs',
             'chicago/4d/docs/RESEARCH/tree-refinement-3833/README.md',
             'chicago/4d/docs/RESEARCH/charles-coat-parent-inputs/README.md',
             'chicago/4d/docs/RESEARCH/charles-coat-parent-inputs/nelson_charles_1904_coachman.lod0.glb',
             'chicago/4d/docs/RESEARCH/charles-coat-parent-inputs/nelson_charles_1904_coachman.lod1.glb',
             'chicago/4d/tools/test_human_charles_coat_inputs.mjs']:
 assert git('show',old['head']+':'+path)==(R/path).read_bytes(),path
 fixed.append(path)
def changes(raw):return [line for line in raw.splitlines() if line.startswith((b'+',b'-')) and not line.startswith((b'+++',b'---'))]
main='chicago/4d/renderers/web/js/main.js'
assert changes(git('diff',old['base'],old['head'],'--',main))==changes(git('diff',base,head,'--',main)),'Own main.js date/rebuild patch must survive verbatim'
narratives=[]
for path in ('chicago/4d/docs/STATUS.md','chicago/4d/docs/ROADMAP.md'):
 oldbase=git('show',old['base']+':'+path);prior=git('show',old['head']+':'+path)
 assert prior.endswith(oldbase)
 prefix=prior[:-len(oldbase)];current=(R/path).read_bytes();upstream=git('show',base+':'+path)
 assert current.count(prefix)==1 and current.replace(prefix,b'',1)==upstream,path
 narratives.append(path)
path='chicago/4d/docs/LIBERTIES.md';oldbase=git('show',old['base']+':'+path);prior=git('show',old['head']+':'+path)
assert prior.startswith(oldbase)
own=prior[len(oldbase):];current=(R/path).read_bytes();upstream=git('show',base+':'+path)
assert current.count(own)==1 and current.replace(own,b'',1)==upstream,'Every own liberty and every upstream byte must survive; append order may follow the supported union merge'
paths=set(old['source_sha256'])|set(old['source_absent'])|set(txt('diff','--name-only',old['head'],head).splitlines())
present=sorted(x for x in paths if (R/x).is_file());absent=sorted(x for x in paths if not (R/x).exists())
counter="import fs from 'node:fs';import {declaredSteps} from './tools/measure_step_isolation.mjs';console.log(declaredSteps(fs.readFileSync('tools/check.sh','utf8')).length)"
ordinary=int(subprocess.check_output(['node','--input-type=module','-e',counter],cwd=A,env=env,text=True).strip())
shared=len(re.findall(r'^every_part (?:step|selftest) ',(A/'tools/check.sh').read_text(),re.M));assert shared==3
previous=['tree-refinement-current-authored.json','tree-refinement-current-native-qualification.json',
          'tree-refinement-final-native-qualification.json','tree-refinement-final-visual-qualification.json','tree-refinement-final-manual-visual-review.json']
proof={'phase':'official-current-dev-integration','head':head,'tree':txt('rev-parse','HEAD^{tree}'),'base':base,'dev_at_pin':dev,
       'previous_qualified_head':old['head'],'previous_proofs_sha256':{name:digest(W/name) for name in previous},
       'feature_changes_preserved':True,'exact_preserved_files':fixed,'own_main_patch_preserved':True,'upstream_and_own_narratives_preserved':narratives,
       'source_sha256':{path:digest(R/path) for path in present},'source_absent':absent,
       'declared_steps':ordinary,'every_part_steps':shared,'runtime_steps':ordinary+shared,
       'preflight_prefix':'tree-refinement-h3-final-preflight',
       'native_status':'PENDING: the new source requires its own complete CI Native',
       'visual_review_plan':'Fresh Full views in all four years and seasons at both viewports plus entrance views; H2 all-tier diagnostics remain labelled H2, with exact tree-module preservation proved.',
       'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
target=W/'tree-refinement-h3-source.json';assert not target.exists();target.write_text(json.dumps(proof,indent=2)+'\n')
state.update(head=head,source_tree=proof['tree'],base=base,release_active_prefix='tree-refinement-h3',stage='Official H3 source pinned; fresh current-source release qualification required')
(W/'tree-refinement-state.json').write_text(json.dumps(state,indent=2)+'\n')
print(json.dumps({k:proof[k] for k in ('head','tree','base','runtime_steps','feature_changes_preserved','native_status')}))
