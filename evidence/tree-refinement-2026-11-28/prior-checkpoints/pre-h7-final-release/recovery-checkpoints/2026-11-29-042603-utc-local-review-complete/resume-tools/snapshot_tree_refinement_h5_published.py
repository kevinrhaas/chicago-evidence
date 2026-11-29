"""Freeze the official post-commit publisher output for final visual review."""
import datetime,hashlib,json,shutil,subprocess
from pathlib import Path
from tree_refinement_h5_source import load

W=Path('/workspace/work');R=W/'tree-refinement-composition-native-a';A=R/'chicago/4d'
auth=load();q={'source_tree':auth['tree']}
pre=json.loads((W/'tree-refinement-h5-final-preflight-part2of32.json').read_text())
assert auth['tree']==q['source_tree'] and pre['passed'] and pre['head']==auth['head']
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==auth['head']
src=R/'site/4d';dst=Path('/tmp/tree-refinement-h5-current-published')
assert src.is_dir() and not src.is_symlink() and not dst.exists()
assert not (src/'docs/RESEARCH/charles-coat-parent-inputs').exists(),'Historical research inputs stay outside the published payload'
build=json.loads((src/'build.json').read_text());assert build['version']==auth['head'][:10]
def digest(p):return hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
bindings={}
for p in sorted((A/'renderers/web/js').rglob('*.js')):
 if p.name=='changelog.js' and p.parent==A/'renderers/web/js':
  rel='js/changelog.js';h=digest(p);assert digest(src/rel)==h,rel;bindings[rel]=h
  shim=subprocess.check_output(['/workspace/work/node22/bin/node','--input-type=module','-e',"import {WALK_SHIM} from './tools/changelog_shim.mjs';process.stdout.write(WALK_SHIM)"],cwd=A)
  assert (src/'walk/js/changelog.js').read_bytes()==shim,'The publisher must emit its exact canonical shim'
  bindings['walk/js/changelog.js']=hashlib.sha256(shim).hexdigest()
  continue
 rel='walk/js/'+p.relative_to(A/'renderers/web/js').as_posix();h=digest(p)
 assert digest(src/rel)==h,rel
 bindings[rel]=h
for p in ['data/street_trees/1871.json','data/liberties.json']:
 if p=='data/liberties.json':
  value=json.loads((A/p).read_text());assert value==json.loads((src/p).read_text()),p
  expected=(json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n').encode()
  assert (src/p).read_bytes()==expected,'The publisher must preserve every liberty value in its canonical compact encoding'
 else:assert digest(A/p)==digest(src/p),p
 bindings[p]=digest(src/p)
bindings['build.json']=digest(src/'build.json')
shutil.copytree(src,dst)  # Independent bytes: later publishes cannot mutate this snapshot.
for p,h in bindings.items():assert digest(dst/p)==h,p
receipt={'complete':True,'path':str(dst),'head':auth['head'],'source_tree':q['source_tree'],'build':build,'published_sha256':bindings,'javascript_files':len(bindings)-3,'no_source_substitution':True,'copy_is_independent_of_future_publishes':True,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h5-current-published-source.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k!='published_sha256'}))
