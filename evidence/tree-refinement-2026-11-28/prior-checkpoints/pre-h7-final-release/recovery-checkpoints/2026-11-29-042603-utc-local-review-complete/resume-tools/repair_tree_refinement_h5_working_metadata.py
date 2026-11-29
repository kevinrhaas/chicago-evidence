"""Restore original modes and semantically unchanged generated containers before gating."""
import datetime,gzip,hashlib,io,json,shutil,stat,subprocess
from pathlib import Path
import openpyxl
W=Path('/workspace/work');root=W/'tree-refinement-composition-native-a';prepfile=W/'tree-refinement-h5-manual-working-preparation.json';prep=json.loads(prepfile.read_text());oldtree=prep['candidate_tree'];dev=prep['dev'];h4=json.loads((W/'tree-refinement-h4-source.json').read_text())
negative=W/'tree-refinement-h5-working-native-setup-negative';negative.mkdir(exist_ok=False)
for name in ('tree-refinement-h5-working-native','tree-refinement-h5-working-native-driver.log','tree-refinement-h5-working-source.json'):
 f=W/name;assert f.exists();f.rename(negative/f.name)
shutil.copy2(prepfile,negative/'preparation-before-mode-repair.json')
def git(*a):return subprocess.check_output(['git',*a],cwd=root)
def modes(ref):return {line.split(b'\t',1)[1].decode():line.split(b' ',1)[0].decode() for line in git('ls-tree','-r',ref).splitlines()}
expected=modes(h4['head']);expected.update(modes(dev));current=modes(oldtree);restored=[]
for path,mode in current.items():
 want=expected.get(path,mode)
 if mode!=want:
  assert mode in ('100644','100755') and want in ('100644','100755')
  f=root/path;existing=stat.S_IMODE(f.stat().st_mode);f.chmod((existing|0o111) if want=='100755' else (existing&~0o111));restored.append(path)
paths=['chicago/4d/data/research/convergence_coverage.json.gz','chicago/4d/data/research/location_reconciliation.json.gz','chicago/4d/data/research/research_spend_ledger.json.gz']
paths += [p.decode() for p in git('diff','--cached','--name-only',dev).splitlines() if p.endswith(b'.xlsx')]
containers=[]
for rel in paths:
 f=root/rel;up=git('show',dev+':'+rel);body=f.read_bytes();assert up!=body
 if rel.endswith('.gz'):
  assert gzip.decompress(body)==gzip.decompress(up),rel;equivalence='identical uncompressed bytes'
 else:
  left=openpyxl.load_workbook(io.BytesIO(up),read_only=True,data_only=False);right=openpyxl.load_workbook(io.BytesIO(body),read_only=True,data_only=False)
  assert left.sheetnames==right.sheetnames,rel
  for name in left.sheetnames:
   x=left[name];y=right[name];assert (x.max_row,x.max_column)==(y.max_row,y.max_column),(rel,name)
   assert list(x.values)==list(y.values),(rel,name)
  left.close();right.close();equivalence='identical sheet names, dimensions, cell values and formulas'
 backup=negative/'regenerated-containers'/Path(rel).name;backup.parent.mkdir(exist_ok=True);backup.write_bytes(body)
 private=f.with_name(f.name+'.metadata-private');assert not private.exists();private.write_bytes(up);private.chmod(stat.S_IMODE(f.stat().st_mode));private.replace(f)
 containers.append({'path':rel,'equivalence':equivalence,'upstream_sha256':hashlib.sha256(up).hexdigest(),'regenerated_sha256':hashlib.sha256(body).hexdigest(),'regenerated_copy':str(backup)})
prefire=[]
for rel in git('ls-files','site/pre-fire').decode().splitlines():
 f=root/rel;up=git('show',dev+':'+rel)
 if f.read_bytes()!=up:
  private=f.with_name(f.name+'.metadata-private');assert not private.exists();private.write_bytes(up);private.chmod(stat.S_IMODE(f.stat().st_mode));private.replace(f);prefire.append(rel)
subprocess.run(['git','add','-u'],cwd=root,check=True)
tree=git('write-tree').decode().strip();prep.update(candidate_tree=tree,canonical_generated_tree_before_metadata_repair=oldtree,metadata_repair='tree-refinement-h5-native-setup-metadata-repair.json');prepfile.write_text(json.dumps(prep,indent=2)+'\n')
record={'complete':True,'before_tree':oldtree,'after_tree':tree,'restored_original_executable_modes':restored,'restored_semantically_identical_generated_containers':containers,'repaired_partial_prefire_copies':prefire,'native_attempt_retained':str(negative),'complete_native_pass_claimed_for_old_attempt':False,'scope':'Restore original executable metadata and upstream container bytes with equal uncompressed data/workbook cells; application code, policies and assertions unchanged. Full Native restarts on the corrected source.','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h5-native-setup-metadata-repair.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({'complete':True,'mode_repairs':len(restored),'container_repairs':len(containers),'prefire_repairs':len(prefire),'candidate_tree':tree}))
