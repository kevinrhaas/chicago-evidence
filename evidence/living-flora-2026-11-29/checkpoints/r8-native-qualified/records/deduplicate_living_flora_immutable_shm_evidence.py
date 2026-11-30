"""One-use verified hardlink sharing ONLY in the eleven audited cold evidence roots.

All roots become permanently immutable by contract. No source/worktree/runtime,
publication/input links, content deletion, directory removal, or ref writes.
"""
import datetime,gzip,hashlib,json,os,re,shutil,stat,subprocess,sys
from pathlib import Path
W=Path('/workspace/work');E=W/'chicago-evidence';BASE=E/'evidence/living-flora-2026-11-29'
OUT=W/'living-flora-immutable-shm-dedup-audit'
RECEIPT=W/'living-flora-immutable-shm-evidence-deduplication.json'
EXPECTED_HEAD='9d01a082921ad79c1c75d1b43d5ffb7de4de7d9a'
MANIFESTS={
'living-flora-evidence-checkpoint-manual-r2-1835-published-review':'957d4fa9877249cee2a97399b2659cb309698bf16770f1b0ba37fada7336c869',
'living-flora-evidence-checkpoint-r6-clipped-preview-before-native':'095c1d693120aa944796003783f101b46c5331dc5441302a94597552f4498f4f',
'living-flora-evidence-checkpoint-r7-direct-before-native':'9cdff7548cef77e31f56b9d63fd6f66fe7f480b19c66200da82a7bb6bab6732e',
'living-flora-evidence-manual-r2-1835-reviewed-v2':'957d4fa9877249cee2a97399b2659cb309698bf16770f1b0ba37fada7336c869',
'living-flora-evidence-native-r5':'e74863f6c63e7d6260a9255f7739c0cf372a28f7b66fe5026f4b6bd5d75cdf9f',
'living-flora-evidence-pr2500-queued-r1':'e185d282e2ebbc8589e9de6d57f750cc711e92683b9dfc12e1368e54c8e72501',
'living-flora-evidence-pr2500-r2-runner-queue':'3ce1933d3afe290f0fc944f398b2ef56e38bd9131eaf10092611e217351ebcc9',
'living-flora-evidence-progress-r3-recovery-v2-20261129T162139Z':'9689b9fd644de2df20a91363e6d4a6fc85baf965aa58a1c2f61dc03a32971916',
'living-flora-evidence-progress-r5-20261129T165000Z':'8df574847b8229f42d78f026ca58ef744ba5678877ed5efb9df0f92612153536',
'living-flora-evidence-progress-r5-canonical-and-layout-recovery':'3b45d6a2a16e60b5e7a56c2bf25e3632295180bdf1a5f8c22d83fb5e139f6ad8',
'living-flora-evidence-progress-r5-review-ready':'13b0996ed27c57bd8c7576c63e06a979615395ffb779ec634565378c6683ec0d'}
ROOTS=[Path('/dev/shm')/n for n in sorted(MANIFESTS)]
ENV={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_OPTIONAL_LOCKS':'0','GIT_TERMINAL_PROMPT':'0'}
def need(ok,why):
 if not ok:raise ValueError(why)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ref(p):return {'path':str(p),'sha256':sha(p)}
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(p,q):
 with p.open('x') as f:json.dump(q,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
 return ref(p)
def git(*a):return subprocess.check_output(['git','--no-optional-locks',*a],cwd=E,env=ENV).decode().strip()
def git_state():
 need(not git('status','--porcelain'),'E must remain clean')
 subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet','HEAD'],cwd=E,env=ENV,check=True)
 index=Path(git('rev-parse','--git-path','index'));index=index if index.is_absolute() else E/index
 return {'head':git('rev-parse','HEAD'),'tree':git('rev-parse','HEAD^{tree}'),'index_sha256':sha(index)}
def memory():
 c=Path('/sys/fs/cgroup');raw={n:(c/n).read_text().strip() for n in ['memory.current','memory.max','memory.events','memory.stat']}
 return {'current':int(raw['memory.current']),'max':int(raw['memory.max']),
  'events':{k:int(v) for k,v in (x.split() for x in raw['memory.events'].splitlines())},
  'stat':{k:int(v) for k,v in (x.split() for x in raw['memory.stat'].splitlines())},'raw':raw}
def fs():
 s=os.statvfs('/dev/shm');return {'block_size':s.f_frsize,'blocks':s.f_blocks,'free_blocks':s.f_bfree,
  'available_blocks':s.f_bavail,'available_bytes':s.f_bavail*s.f_frsize}
def info(p):
 s=p.lstat();row={'mode':stat.S_IMODE(s.st_mode),'uid':s.st_uid,'gid':s.st_gid}
 if stat.S_ISDIR(s.st_mode):row.update(kind='directory')
 elif stat.S_ISLNK(s.st_mode):row.update(kind='symlink',target=os.readlink(p))
 else:
  need(stat.S_ISREG(s.st_mode),'unexpected file type');row.update(kind='file',bytes=s.st_size,sha256=sha(p))
 return row
def snapshot(root):
 result={'.':info(root)}
 for directory,dirs,files in os.walk(root,followlinks=False):
  for n in dirs+files:
   p=Path(directory)/n;result[str(p.relative_to(root))]=info(p)
 return result
def raw_identity(p):
 s=p.lstat();return {'device':s.st_dev,'inode':s.st_ino,'nlink':s.st_nlink,'allocated':s.st_blocks*512}
def app():
 sys.path.insert(0,str(W));import living_flora_native_execution_layout_r8 as guard
 pin=W/'living-flora-candidate-r8-source.json'
 need(sha(pin)=='619d6fa59726f3c7b4d2e9d06da3aa99de808bbc0f1e0aebbe85980fd8cf1ce9','p8 changed')
 p=json.loads(pin.read_text());ready=guard.verify_ready(p,p['execution_layout'])
 need(all(sha(W/'living-flora'/n)==h for n,h in p['source_sha256'].items()),'p8 source binding changed')
 rows={}
 for root in [W/'living-flora',Path('/dev/shm/living-flora-native-source-r7')]:
  subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',p['candidate_tree']],cwd=root,env=ENV,check=True)
  rows[str(root)]={'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,env=ENV).decode().strip(),
                  'index_sha256':sha(root/'.git/index')}
 return {'pin':ref(pin),'ready':ready,'source_sha256':p['source_sha256'],'app_git':rows}

need(not OUT.exists() and not RECEIPT.exists(),'one-use dedup outputs already exist')
need({p.name for p in Path('/dev/shm').glob('living-flora-evidence-*')}==set(MANIFESTS),'audited evidence root set changed')
before_git=git_state();need(before_git['head']==EXPECTED_HEAD,'E HEAD changed before operation')
before_app=app();selected={};directories={};inodes=set();mounts=[]
for line in Path('/proc/self/mountinfo').read_text().splitlines():
 a=line.split(' - ',1)[0].split();mounts.append(Path(re.sub(r'\\([0-7]{3})',lambda m:chr(int(m[1],8)),a[4])))
for root in ROOTS:
 need(root.is_dir() and not root.is_symlink() and not any(m==root or root in m.parents for m in mounts),'scope has link/mount')
 need(sha(root/'manifest.json')==MANIFESTS[root.name],'completed manifest changed')
 manifest=json.loads((root/'manifest.json').read_text())
 need(manifest['scope']=='evidence/living-flora-2026-11-29' and manifest['ticket']=='T-3866' and
      manifest['capture_complete'] is True and manifest['production_promoted'] is False,'scope not completed task evidence')
 rows=snapshot(root);need(set(rows)-{'.'}==set(manifest['files'])|{'manifest.json'}|{n for n,r in rows.items() if r['kind']=='directory' and n!='.'},'manifest/path set differs')
 for name,row in rows.items():
  path=root/name
  if row['kind']=='directory':directories[str(path)]={**row,**raw_identity(path)};continue
  need(row['kind']=='file' and row['uid']==os.getuid() and row['gid']==os.getgid(),'scope has symlink/nonowned file')
  ident=raw_identity(path);need(ident['device']==26 and ident['nlink']==1 and (ident['device'],ident['inode']) not in inodes,'external/shared inode before dedup')
  inodes.add((ident['device'],ident['inode']))
  if name!='manifest.json':
   expected=manifest['files'][name];need(row['sha256']==expected['sha256'] and row['bytes']==expected['bytes'] and row['mode']==int(expected['mode'],8),'manifest bytes/mode differs')
  selected[str(path)]={**row,**ident}
need(len(selected)==14171,'audited file count changed')
evidence_before=snapshot(BASE)
groups={}
for path,row in selected.items():groups.setdefault(tuple(row[k] for k in ['device','sha256','bytes','mode','uid','gid']),[]).append(path)
operations=[]
for paths in groups.values():
 canonical=min(paths,key=lambda p:(0 if 'living-flora-evidence-checkpoint-' in p else 1,p))
 for path in paths:
  if path!=canonical:operations.append({'path':path,'canonical':canonical,'sha256':selected[path]['sha256'],
      'bytes':selected[path]['bytes'],'mode':selected[path]['mode'],'uid':selected[path]['uid'],'gid':selected[path]['gid'],
      'old_inode':[selected[path]['device'],selected[path]['inode']]})
expected=sum(selected[r['path']]['allocated'] for r in operations)
need(len(operations)==13074 and expected==1390239744,'audited dedup result changed; stop rather than improvise')
OUT.mkdir()
with (OUT/'before-and-aliases.json.gz').open('xb') as stream:
 with gzip.GzipFile(fileobj=stream,mode='wb',mtime=0) as gz:
  for category,rows in [('selected',selected),('directories',directories),('E_topic',evidence_before)]:
   for path,row in rows.items():gz.write((json.dumps({'category':category,'path':path,'row':row},sort_keys=True)+'\n').encode())
  for row in operations:gz.write((json.dumps({'category':'planned_alias','row':row},sort_keys=True)+'\n').encode())
need(shutil.disk_usage(W).free>750000,'insufficient receipt space; no aliases applied')
intent={'schema':'living-flora-immutable-shm-evidence-deduplication-intent/v1','complete':False,
 'proposal':False,'roots':[str(p) for p in ROOTS],'manifest_sha256':MANIFESTS,'planned_aliases':len(operations),
 'expected_allocated_bytes_freed':expected,'audit':ref(OUT/'before-and-aliases.json.gz'),'helper':ref(Path(__file__)),
 'evidence_before':before_git,'app_before':before_app,'freeze_all_selected_roots_permanently':True,'utc':utc()}
intent_row=save(OUT/'intent.json',intent)
memory_before=memory();statvfs_before=fs();allocated_before=sum(r['allocated'] for r in selected.values())
changed=0
for row in operations:
 source=Path(row['canonical']);target=Path(row['path']);temp=target.with_name(target.name+'.verified-frozen-share')
 need(not temp.exists() and not temp.is_symlink(),'temporary alias already exists')
 need(info(source)=={k:selected[str(source)][k] for k in ['kind','mode','uid','gid','bytes','sha256']} and
      info(target)=={k:selected[str(target)][k] for k in ['kind','mode','uid','gid','bytes','sha256']},'immutable source/target drifted')
 need(raw_identity(target)['nlink']==1,'target unexpectedly shared before replacement')
 os.link(source,temp);os.replace(temp,target)
 need(os.path.samefile(source,target) and info(target)=={k:selected[str(target)][k] for k in ['kind','mode','uid','gid','bytes','sha256']},'shared alias mismatch')
 changed+=1
physical={}
for path,want in selected.items():
 need(info(Path(path))=={k:want[k] for k in ['kind','mode','uid','gid','bytes','sha256']},'post file bytes/mode/owner changed')
 s=Path(path).stat();physical.setdefault((s.st_dev,s.st_ino),s.st_blocks*512)
for path,want in directories.items():
 actual={**info(Path(path)),**raw_identity(Path(path))};need(actual==want,'directory identity/mode/path changed')
for root in ROOTS:
 actual={str(root)}
 for directory,dirs,files in os.walk(root,followlinks=False):
  actual.update(str(Path(directory)/n) for n in dirs+files)
 need(actual=={p for p in set(selected)|set(directories) if p==str(root) or p.startswith(str(root)+'/')},'logical path set changed')
need(snapshot(BASE)==evidence_before,'E topic logical paths/bytes/modes/owners changed')
after_git=git_state();need(after_git['head']==before_git['head'] and after_git['tree']==before_git['tree'],'E HEAD/tree changed')
after_app=app();need(after_app==before_app,'current p8/input/index/source epoch changed')
allocated_after=sum(physical.values());statvfs_after=fs();memory_after=memory();freed=allocated_before-allocated_after
need(freed==expected and freed>=1073741824 and statvfs_after['available_bytes']-statvfs_before['available_bytes']>=1073741824,
     'actual allocation relief did not reach approved threshold')
need(memory_after['events']['oom_kill']==memory_before['events']['oom_kill'],'OOM counter changed during evidence operation')
q={'schema':'living-flora-immutable-shm-evidence-deduplication/v1','complete':True,'proposal':False,'dry_run':False,
 'inode_sharing_disclosed':True,'noNative_or_source_change':True,'intent':intent_row,'audit':intent['audit'],
 'helper':ref(Path(__file__)),'immutable_only_roots':[str(p) for p in ROOTS],'manifest_sha256':MANIFESTS,
 'files':len(selected),'aliases_applied':changed,'logical_bytes_preserved':sum(r['bytes'] for r in selected.values()),
 'allocated_bytes_before':allocated_before,'allocated_bytes_after':allocated_after,'allocated_bytes_freed':freed,
 'statvfs_before':statvfs_before,'statvfs_after':statvfs_after,'statvfs_available_bytes_increased':statvfs_after['available_bytes']-statvfs_before['available_bytes'],
 'memory_before':memory_before,'memory_after':memory_after,'all_selected_paths_bytes_modes_uid_gid_preserved':True,
 'all_directories_identity_mode_owner_preserved':True,'no_symlinks_or_nested_mounts':True,'initial_all_nlink1_no_external_holders':True,
 'no_links_to_mutable_inputs':True,'all_E_topic_paths_bytes_modes_owners_preserved':True,
 'evidence_before':before_git,'evidence_after':after_git,'evidence_status_clean_before_after':True,
 'app_before':before_app,'app_after':after_app,'all_cold_roots_permanently_immutable':True,'utc':utc()}
row=save(RECEIPT,q)
print(json.dumps({'complete':True,'receipt':row,'aliases':changed,'allocated_bytes_freed':freed,
 'statvfs_available_bytes_increased':q['statvfs_available_bytes_increased'],
 'shmem_before':memory_before['stat']['shmem'],'shmem_after':memory_after['stat']['shmem'],
 'oom_kill_before':memory_before['events']['oom_kill'],'oom_kill_after':memory_after['events']['oom_kill']}),flush=True)
