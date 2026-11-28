"""Reproduce the actual missing-object failure and verify retained inputs offline."""
import datetime,hashlib,importlib.util,json,os,subprocess,tempfile
from pathlib import Path
W=Path('/workspace/work');R=W/'better-trees-refinement';A=R/'chicago/4d'
receipt=json.loads((W/'tree-refinement-reviewed-parent-retention.json').read_text())
recipe=json.loads((A/'data/humans/materials/charles-coat-woven-v1.json').read_text());ref=recipe['parent_revision']
rows=[x for x in recipe['parents'] if x['lod']<2 and '/web/' not in x['file']];assert len(rows)==2
env=dict(os.environ,GIT_NO_LAZY_FETCH='1')
def git(root,*args,body=None):return subprocess.check_output(['git',*args],cwd=root,env=env,input=body)
active={x['file']:hashlib.sha256((A/x['file']).read_bytes()).hexdigest() for x in rows}
with tempfile.TemporaryDirectory(prefix='tree-refinement-parent-retention-',dir='/tmp') as temp:
 root=Path(temp);git(root,'init','--quiet');app=root/'chicago/4d';app.mkdir(parents=True)
 spec=importlib.util.spec_from_file_location('retained_parent_real_owner',A/'tools/human_charles_coat.py');owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner);owner.APP=app
 # Preserve the exact reviewed commit and path trees, but no historical blobs.
 objects=[('commit',ref)]+[('tree',git(R,'rev-parse',ref+suffix).decode().strip()) for suffix in ['^{tree}',':chicago',':chicago/4d',':chicago/4d/assets',':chicago/4d/assets/humans']]
 for kind,oid in objects:
  raw=git(R,'cat-file',kind,oid);assert git(root,'hash-object','-t',kind,'-w','--stdin',body=raw).decode().strip()==oid
 negative=[]
 for row in rows:
  try:owner.parent_bytes(row,recipe)
  except ValueError as error:
   assert 'immutable parent unavailable offline/shallow' in str(error);negative.append({'file':row['file'],'refused':str(error)})
  else:raise AssertionError('The missing-parent control did not refuse')
 verified=[]
 for row in rows:
  path=A/'docs/RESEARCH/charles-coat-parent-inputs'/Path(row['file']).name;raw=path.read_bytes()
  assert git(root,'hash-object','-w','--stdin',body=raw).decode().strip()==row['gitBlob']
 for row in rows:
  raw=owner.parent_bytes(row,recipe);assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256']
  verified.append({'file':row['file'],'git_blob':row['gitBlob'],'sha256':row['sha256'],'bytes':len(raw)})
 assert not list(app.rglob('*.glb')),'Parent lookup must not write active assets'
assert active=={x['file']:hashlib.sha256((A/x['file']).read_bytes()).hexdigest() for x in rows}
out={'complete':True,'reviewed_parent_revision':ref,'exact_commit_and_path_trees':len(objects),'missing_parent_controls':negative,'offline_reads_after_checkout_equivalent_blob_materialization':verified,'network_used':False,'active_assets_written':0,'existing_runtime_assets_unchanged':True,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-reviewed-parent-retention-qualification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
