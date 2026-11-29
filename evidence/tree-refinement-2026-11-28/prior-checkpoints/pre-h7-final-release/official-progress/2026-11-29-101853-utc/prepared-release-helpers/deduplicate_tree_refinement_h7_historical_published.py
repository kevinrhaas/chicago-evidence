"""Share identical bytes only between frozen historical published snapshots.

These are standalone past publications, never application checkouts or current
publisher destinations. Every path and byte is verified before and after. They
must stay frozen; future experiments must copy files before editing them.
"""
import datetime,hashlib,json,os,stat,shutil,subprocess,sys
from pathlib import Path
W=Path('/workspace/work')
assert sys.argv[1:] in ([],['--tmp'],['--tmp-all'],['--tmp-h8'])
if sys.argv[1:]==['--tmp-h8']:
 roots=[Path('/tmp')/n for n in ('tree-refinement-h5-precommit-published','tree-refinement-h6-current-published','tree-refinement-h7-precommit-native-published','tree-refinement-h7-precommit-manual-published','tree-refinement-h8-precommit-native-published')]
 recordfile=W/'tree-refinement-h8-all-frozen-tmp-published-deduplication.json'
elif sys.argv[1:]==['--tmp-all']:
 roots=[Path('/tmp')/n for n in ('tree-refinement-h5-precommit-published','tree-refinement-h6-current-published','tree-refinement-h7-precommit-native-published','tree-refinement-h7-precommit-manual-published')]
 recordfile=W/'tree-refinement-h7-all-frozen-tmp-published-deduplication.json'
elif sys.argv[1:]==['--tmp']:
 roots=[Path('/tmp')/n for n in ('tree-refinement-h5-precommit-published','tree-refinement-h6-current-published')]
 recordfile=W/'tree-refinement-h7-frozen-tmp-published-deduplication.json'
else:
 roots=[W/n for n in ('vegetation-published-m2-driver-current-1871-before','vegetation-published-m1-448bee-ui-diagnostic','vegetation-published-m1-cone-final','vegetation-published-t3748-current','vegetation-published-t3748-dev49a','vegetation-published-t3747')]
 recordfile=W/'tree-refinement-h7-historical-published-deduplication.json'
assert not recordfile.exists(),'Preserve the existing completed resource receipt.'
def digest(file):
 with file.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def snapshot(root):
 assert root.is_dir() and not root.is_symlink() and not (root/'.git').exists()
 assert all((root/n).exists() for n in ('build.json','walk','data'))
 out={}
 for file in sorted(root.rglob('*')):
  rel=str(file.relative_to(root))
  if file.is_symlink():out[rel]={'link':os.readlink(file)}
  elif file.is_file():
   s=file.stat();out[rel]={'sha256':digest(file),'bytes':s.st_size,'mode':stat.S_IMODE(s.st_mode)}
 return out
before={str(root):snapshot(root) for root in roots};catalog={};changed=[]
storage_volume=roots[0].parent
free_before=shutil.disk_usage(storage_volume).free
for root in roots:
 for rel,row in before[str(root)].items():
  if 'sha256' not in row:continue
  file=root/rel;key=(row['sha256'],row['bytes'],row['mode'])
  if key not in catalog:catalog[key]=file;continue
  original=catalog[key]
  if os.path.samefile(original,file):continue
  old=file.stat();shared=original.stat();tmp=file.with_name(file.name+'.h7-verified-dedup')
  assert not tmp.exists();os.link(original,tmp);os.replace(tmp,file)
  assert digest(file)==row['sha256'] and stat.S_IMODE(file.stat().st_mode)==row['mode']
  changed.append({'path':str(file),'same_bytes_as':str(original),'sha256':row['sha256'],'bytes':row['bytes'],
                  'previous_mtime_ns':old.st_mtime_ns,'shared_mtime_ns':shared.st_mtime_ns})
after={str(root):snapshot(root) for root in roots};assert after==before
record={'complete':True,'roots':[str(r) for r in roots],'historical_standalone_publications_only':True,
        'all_paths_bytes_modes_and_symlink_targets_preserved':True,'application_sources_and_refs_untouched':True,
        'all_snapshots_must_remain_frozen':True,'changed':changed,'files_shared':len(changed),
        'storage_volume':str(storage_volume),'free_before':free_before,'free_after':shutil.disk_usage(storage_volume).free,
        'payload_index_sha256':hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest(),
        'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
recordfile.write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:v for k,v in record.items() if k!='changed'}),flush=True)
