"""Keep upstream container bytes when canonical regenerated payloads are identical."""
import datetime,gzip,hashlib,io,json,os,shutil,stat,subprocess
from pathlib import Path
import openpyxl
from tree_refinement_h6_source import load,W
load()
prepfile=W/'tree-refinement-h7-manual-working-preparation.json';p=json.loads(prepfile.read_text())
assert p['canonical_prepare_complete']
root=Path(p['workspace']);before=p['candidate_tree'];saved=W/'tree-refinement-h7-canonical-container-metadata'
assert not saved.exists()
def git(*args):return subprocess.check_output(['git',*args],cwd=root)
assert git('rev-parse','HEAD').decode().strip()==p['from_head']
assert git('write-tree').decode().strip()==before
changed=git('diff','--cached','--name-only',p['dev']).decode().splitlines()
rows=[]
for name in changed:
 if not name.endswith(('.gz','.xlsx')):continue
 file=root/name
 old=subprocess.run(['git','show',p['dev']+':'+name],cwd=root,capture_output=True)
 if old.returncode:continue
 up=old.stdout;new=file.read_bytes()
 if up==new:continue
 same=False;meaning=''
 if name.endswith('.gz'):
  same=gzip.decompress(up)==gzip.decompress(new);meaning='identical uncompressed bytes'
 else:
  a=openpyxl.load_workbook(io.BytesIO(up),read_only=True,data_only=False)
  b=openpyxl.load_workbook(io.BytesIO(new),read_only=True,data_only=False)
  same=a.sheetnames==b.sheetnames
  if same:
   for sheet in a.sheetnames:
    x,y=a[sheet],b[sheet]
    if (x.max_row,x.max_column)!=(y.max_row,y.max_column) or list(x.values)!=list(y.values):same=False;break
  a.close();b.close();meaning='identical sheet names, dimensions, cell values and formulas'
 if not same:continue  # A real payload difference needs normal source review.
 backup=saved/name;backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(new)
 private=file.with_name(file.name+'.h7-container-private');assert not private.exists()
 private.write_bytes(up);private.chmod(stat.S_IMODE(file.stat().st_mode));private.replace(file)
 rows.append({'path':name,'equivalence':meaning,'upstream_sha256':hashlib.sha256(up).hexdigest(),
              'regenerated_sha256':hashlib.sha256(new).hexdigest(),'regenerated_copy':str(backup)})
subprocess.run(['git','add','-u'],cwd=root,check=True)
after=git('write-tree').decode().strip()
p.update(candidate_tree=after,canonical_generated_tree_before_metadata_normalization=before,
         metadata_normalization='tree-refinement-h7-canonical-metadata-normalization.json')
prepfile.write_text(json.dumps(p,indent=2)+'\n')
q={'complete':True,'before_tree':before,'after_tree':after,'restored_semantically_identical_generated_containers':rows,
   'no_application_code_or_assertions_changed':True,'no_native_pass_claimed':True,
   'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-canonical-metadata-normalization.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps({'complete':True,'candidate_tree':after,'normalized_containers':len(rows)}),flush=True)
