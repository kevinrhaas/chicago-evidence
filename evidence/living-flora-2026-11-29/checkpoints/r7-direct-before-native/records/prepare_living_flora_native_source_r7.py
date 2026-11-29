"""Explicitly prepare NEW R7 validation inputs, or retain their full post-Native scan.

No fetch, source regenerator, test, ticket command, primary index/ref/config write,
or cleanup is performed. Failed partial new roots and mount logs are preserved.
"""
from __future__ import annotations
import argparse, datetime, gzip, hashlib, json, os, shutil, stat, subprocess, time
from pathlib import Path
from living_flora_native_execution_layout import (W, MANUAL, EXECUTION, SUPPORT, HEAD,
    TREE, BRANCH, LAYOUT, POST, ASSETS, ENVIRONMENT, require, digest, ref, bound,
    document, git_env, git, identity, mount_row, check_ticket, tree_oid)

OUT = W/'living-flora-native-source-r7-preparation'
BINDFS = Path('/tmp/living-flora-bindfs-package/root/usr/bin/bindfs')
NODE = W/'node22/lib/node_modules'
TICKETS_HEAD = '507569d6543d4b387d9c81140c9689cd6d6d6bd9'
PROTOCOL = ['.gitattributes', '.github/workflows/chicago-4d-check.yml',
    'chicago/4d/tools/check.sh', 'chicago/4d/tools/check_harness.sh',
    'chicago/4d/tools/preflight.sh', 'chicago/4d/tools/publish.sh',
    'chicago/4d/tools/check-merge-drivers.sh']
DRIVERS = {'merge.'+k+'.driver': 'node chicago/4d/tools/'+v+' %O %A %B %P'
    for k,v in [('queue','merge-queue.mjs'),('changelog','merge-changelog.mjs'),
                ('generated','merge-generated.mjs'),('smokestate','merge-smoke-state.mjs')]}
CONFIG = {'remote.origin.url':'https://github.com/kevinrhaas/chicago.git',
    'remote.origin.fetch':'+refs/heads/*:refs/remotes/origin/*',
    'core.filemode':'true', 'core.autocrlf':'false', 'core.hooksPath':'/dev/null',
    'gc.auto':'0', 'maintenance.auto':'false', **DRIVERS}

def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(path, value):
    data = (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
    if str(path).endswith('.gz'): data = gzip.compress(data,mtime=0)
    with Path(path).open('xb') as stream: stream.write(data)
    return ref(path)

def entries(root, tree):
    rows = {}
    for raw in subprocess.check_output(['git','ls-tree','-rzl',tree],cwd=root,env=git_env()).split(b'\0'):
        if not raw: continue
        meta,name = raw.split(b'\t',1); mode,kind,oid,size = meta.decode().split()
        require(kind == 'blob' and mode in ('100644','100755','120000'), 'unexpected tracked object')
        rows[os.fsdecode(name)] = {'mode':mode,'oid':oid,'bytes':int(size)}
    require(tree_oid(rows) == git(root,'rev-parse',tree+'^{tree}'), 'incomplete Git listing')
    return rows

def guard(root, wanted):
    require(git(root,'rev-parse','HEAD') == HEAD and git(root,'symbolic-ref','--short','HEAD') == BRANCH,
            'checkout HEAD/branch changed')
    actual = {}
    for raw in subprocess.check_output(['git','ls-files','--stage','-z'],cwd=root,env=git_env()).split(b'\0'):
        if raw:
            meta,name=raw.split(b'\t',1); mode,oid,stage=meta.decode().split()
            require(stage=='0','unmerged index');actual[os.fsdecode(name)]=(mode,oid)
    require(actual == {n:(v['mode'],v['oid']) for n,v in wanted.items()}, 'index no longer candidateT')

def file_row(path, expected=None):
    p=Path(path);s=p.lstat();h=hashlib.sha256()
    if stat.S_ISLNK(s.st_mode):
        require(p.name=='node_modules' and str(p.parent) in (str(MANUAL),str(EXECUTION)) and
                os.readlink(p)=='/opt/node22/lib/node_modules','unapproved source symlink')
        data=os.fsencode(os.readlink(p));mode='120000';size=len(data)
        h.update(data);blob=hashlib.sha1(b'blob '+str(size).encode()+b'\0'+data)
    else:
        require(stat.S_ISREG(s.st_mode),'nonregular source input: '+str(p))
        mode='100755' if s.st_mode&0o111 else '100644';size=s.st_size
        blob=hashlib.sha1(b'blob '+str(size).encode()+b'\0')
        with p.open('rb') as stream:
            for block in iter(lambda:stream.read(1024*1024),b''):h.update(block);blob.update(block)
    row={'mode':mode,'oid':blob.hexdigest(),'sha256':h.hexdigest(),'bytes':size,
         'device':s.st_dev,'inode':s.st_ino,'nlink':s.st_nlink}
    if expected:require(all(row[k]==expected[k] for k in ('mode','oid','bytes')),'source differs from GitT: '+str(p))
    return row

def scan(root, wanted, path):
    guard(root,wanted)
    files={n:file_row(root/n,v) for n,v in wanted.items()}
    guard(root,wanted)
    return write(path,{'schema':'living-flora-source-inventory/v1','root':str(root),'head':HEAD,
        'index_tree':TREE,'branch':BRANCH,'git_entries':wanted,'files':files,'utc':utc()})

def object_dirs(root):
    seen=set();rows=[]
    def visit(p):
        p=p.resolve();require(p.is_dir(),'missing borrowed object store')
        if p in seen:return
        seen.add(p);rows.append(p)
        alt=p/'info/alternates'
        if alt.exists():
            for line in alt.read_text().splitlines():
                v=Path(line);visit(v if v.is_absolute() else p/v)
    visit(root/'.git/objects');return rows

def init_repo(root, source, head, branch, candidate, origin):
    subprocess.run(['git','init','--quiet',str(root)],env=git_env(),check=True)
    stores=object_dirs(source); text=''.join(str(p)+'\n' for p in stores)
    (root/'.git/objects/info/alternates').write_text(text)
    for key,value in {'core.filemode':'true','core.autocrlf':'false','core.hooksPath':'/dev/null',
                      'gc.auto':'0','maintenance.auto':'false','remote.origin.url':origin,
                      'remote.origin.fetch':'+refs/heads/*:refs/remotes/origin/*'}.items():
        subprocess.run(['git','config','--local',key,value],cwd=root,env=git_env(),check=True)
    for args in [('symbolic-ref','HEAD','refs/heads/'+branch),('update-ref','HEAD',head),
                 ('update-ref','refs/remotes/origin/'+('dev' if root==EXECUTION else 'main'),head),
                 ('read-tree',candidate)]:
        subprocess.run(['git',*args],cwd=root,env=git_env(),check=True)
    return text

def copy_tracked(source, target, wanted, skip_assets=False):
    for name,row in wanted.items():
        if skip_assets and name.startswith(ASSETS+'/'):continue
        src,dst=source/name,target/name;dst.parent.mkdir(parents=True,exist_ok=True)
        require(not dst.exists() and not dst.is_symlink(),'new target unexpectedly exists')
        if row['mode']=='120000':
            require(name=='node_modules' and os.readlink(src)=='/opt/node22/lib/node_modules','unexpected tracked link')
            dst.symlink_to(os.readlink(src))
        else:
            require(src.is_file() and not src.is_symlink(),'nonregular source')
            shutil.copy2(src,dst)
            require(dst.stat().st_nlink==1 and (dst.stat().st_dev,dst.stat().st_ino)!=(src.stat().st_dev,src.stat().st_ino),
                    'source input was not private-copied')

def runtime_scan(path):
    rows={}
    for p in sorted(path.rglob('*')):
        require(not p.is_symlink(),'private runtime must contain regular copies')
        if p.is_file():rows[str(p.relative_to(path))]=file_row(p)
    return rows

def ticket_snapshot(root, path):
    wanted=entries(root,'HEAD');head=git(root,'rev-parse','HEAD')
    require(not git(root,'status','--porcelain'),'canonical tickets dirty')
    files={n:file_row(root/n,v) for n,v in wanted.items()}
    require(git(root,'rev-parse','HEAD')==head,'ticket snapshot changed')
    return write(path,{'root':str(root),'head':head,'tree':git(root,'rev-parse','HEAD^{tree}'),
        'canonical_ticket_count':sum(Path(n).name.startswith('T-') and n.endswith('.md') for n in wanted),
        'git_entries':wanted,'files':files,'utc':utc()})

def recovery_ready():
    a=MANUAL/'chicago/4d';m=json.loads((a/'docs/RESEARCH/glessner-v4-recovery/manifest.json').read_text())
    versioned=(a/'data/structures/versions/glessner_house/v4.json').exists()
    names=[f'assets/{kind}/'+('versions/glessner_house/v4/' if versioned else '')+
        'glessner_house__as_built_1887'+suffix+'.glb' for kind,suffix in [('gltf',''),('web',''),('web','.light')]]
    for name in names:
        require(name in m['files'],'recovery manifest target absent')
        row=m['files'][name];p=a/name
        require(p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and digest(p)==row['sha256'],
                'RO assets need exact existing recovery output: '+name)
    return {n:ref(a/n) for n in names}

def prepare(source_pin):
    require(not any(p.exists() or p.is_symlink() for p in (EXECUTION,SUPPORT,OUT,LAYOUT,POST)), 'R7 output already exists; preserve it')
    require(BINDFS.is_file() and NODE.is_dir(),'required existing runtime missing')
    p=json.loads(bound(source_pin).read_text())
    require(p['head_before_commit']==p['base']==HEAD and p['candidate_tree']==TREE and p['branch']==BRANCH,'wrong candidate source')
    wanted=entries(MANUAL,TREE);guard(MANUAL,wanted);recovery=recovery_ready()
    tickets=MANUAL/'chicago/4d/tickets'
    require(git(tickets,'rev-parse','HEAD')==TICKETS_HEAD and not git(tickets,'status','--porcelain'),'ticket baseline changed')
    direct=sum(v['bytes'] for n,v in wanted.items() if not n.startswith(ASSETS+'/'))
    # Budget one full private publication, dependency/tickets, and a 1 GB SHM margin.
    required=direct+690_000_000+50_000_000+25_000_000+1_000_000_000
    require(shutil.disk_usage('/dev/shm').free>required,'insufficient SHM for source/publication/runtime/margin')
    OUT.mkdir(); SUPPORT.mkdir(); EXECUTION.mkdir()
    before_manual=scan(MANUAL,wanted,OUT/'before-manual.json.gz')
    ticket_before=ticket_snapshot(tickets,OUT/'tickets-before.json.gz')
    require(document(ticket_before)['canonical_ticket_count']==3735,'actual ticket count changed')
    alts=init_repo(EXECUTION,MANUAL,HEAD,BRANCH,TREE,'https://github.com/kevinrhaas/chicago.git')
    copy_tracked(MANUAL,EXECUTION,wanted,skip_assets=True)
    target_tickets=EXECUTION/'chicago/4d/tickets'
    target_tickets.mkdir()
    tw=entries(tickets,'HEAD')
    init_repo(target_tickets,tickets,TICKETS_HEAD,'main',TICKETS_HEAD,'https://github.com/kevinrhaas/chicago-tickets.git')
    copy_tracked(tickets,target_tickets,tw)
    require(not git(target_tickets,'status','--porcelain'),'private ticket copy not clean')
    check_ticket(EXECUTION)
    # Dereference only dependency-internal symlinks into new private regular bytes.
    for s in NODE.rglob('*'):
        if s.is_symlink(): require(s.resolve().is_relative_to(NODE.resolve()),'runtime link escapes dependency root')
    shutil.copytree(NODE,SUPPORT/'node_modules',symlinks=False)
    runtime=write(OUT/'runtime-inventory.json.gz',runtime_scan(SUPPORT/'node_modules'))
    asset_target=EXECUTION/ASSETS;asset_target.mkdir()
    publication=EXECUTION/'site/4d';publication.mkdir()
    for key,value in DRIVERS.items():subprocess.run(['git','config','--local',key,value],cwd=EXECUTION,env=git_env(),check=True)
    log=OUT/'readonly-assets-mount.log'
    argv=[str(BINDFS),'-f','--no-allow-other','-r','-o','attr_timeout=600,entry_timeout=600',str(MANUAL/ASSETS),str(asset_target)]
    with log.open('xb') as stream:
        child=subprocess.Popen(argv,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True,env=git_env())
    for _ in range(100):
        try:mount=mount_row(asset_target);break
        except ValueError:
            require(child.poll() is None,'read-only asset mount failed; retain log')
            time.sleep(.1)
    else:raise ValueError('read-only asset mount did not appear; preserve partial clone')
    require(mount['filesystem']=='fuse.bindfs' and 'ro' in mount['options'].split(','),'asset mount is not OS read-only')
    before_execution=scan(EXECUTION,wanted,OUT/'before-execution.json.gz')
    before=write(OUT/'before.json',{'manual':before_manual,'execution':before_execution})
    # Verify primary remained fixed throughout copying; full post-Native scan is separate.
    guard(MANUAL,wanted)
    require(git(tickets,'rev-parse','HEAD')==TICKETS_HEAD and not git(tickets,'status','--porcelain'),'primary tickets changed during copy')
    q={'schema':'living-flora-native-execution-layout/v1','complete':True,'manual_root':str(MANUAL),
       'execution_root':str(EXECUTION),'publication_root':str(publication),'head_before_commit':HEAD,
       'candidate_tree':TREE,'base':HEAD,'branch':BRANCH,'created_utc':utc(),
       'prepared_from_source_pin':source_pin,'helper':ref(__file__),
       'verifier':ref(W/'living_flora_native_execution_layout.py'),'before':before,
       'tickets_before':ticket_before,'runtime_inventory':runtime,'recovery_outputs':recovery,
       'canonical_ticket_head':TICKETS_HEAD,'canonical_ticket_count':3735,
       'execution_environment':ENVIRONMENT,'execution_identity':identity(EXECUTION),
       'git_identity':identity(EXECUTION/'.git'),'publication_identity':identity(publication),
       'node_modules_identity':identity(SUPPORT/'node_modules'),
       'runtime_packages':[ref(v) for v in sorted((SUPPORT/'node_modules').glob('*/package.json'))],
       'assets_mount':mount,'mount_daemon':{'pid':child.pid,'argv':argv,'binary':ref(BINDFS),'log':str(log)},
       'git_alternates_text':alts,'git_objects_read_only_by_git_contract':True,
       'git_objects_OS_read_only_enforced':False,'local_config':CONFIG,
       'protocol_sha256':{n:digest(EXECUTION/n) for n in PROTOCOL},
       'tracked_files':len(wanted),'tracked_bytes':sum(v['bytes'] for v in wanted.values()),
       'private_tracked_bytes':direct,'shared_readonly_prefixes':[ASSETS],
       'preserved_tracked_dangling_symlink':{'path':'node_modules','target':'/opt/node22/lib/node_modules'},
       'publication_built_here_yet':False,'Native_or_release_qualification_claimed':False,
       'archival_source_promised':False,'primary_roots_refs_index_config_untouched':True}
    write(LAYOUT,q)
    print(json.dumps({'complete':True,'layout':ref(LAYOUT),'execution_root':str(EXECUTION),
        'mount_pid':child.pid,'private_tracked_bytes':direct,'shm_free':shutil.disk_usage('/dev/shm').free}),flush=True)

def post(native_path):
    require(not POST.exists() and not POST.is_symlink(),'post receipt exists; never overwrite')
    q=json.loads(Path(native_path).read_text());p=q['source'];layout=document(p['execution_layout'])
    require(q.get('complete') is True and q.get('execution_root')==str(EXECUTION),'need actual completed R7 Native')
    wanted=entries(MANUAL,TREE);guard(MANUAL,wanted);guard(EXECUTION,wanted)
    require(mount_row(EXECUTION/ASSETS)==layout['assets_mount'],'asset mount epoch changed')
    m=scan(MANUAL,wanted,OUT/'after-manual.json.gz');e=scan(EXECUTION,wanted,OUT/'after-execution.json.gz')
    after=write(OUT/'after.json',{'manual':m,'execution':e})
    runtime=runtime_scan(SUPPORT/'node_modules')
    old=document(layout['runtime_inventory'])
    require(runtime==old,'private runtime changed during Native')
    t=ticket_snapshot(EXECUTION/'chicago/4d/tickets',OUT/'tickets-after.json.gz');check_ticket(EXECUTION)
    result={'schema':'living-flora-native-execution-post/v1','complete':True,
        'manual_root':str(MANUAL),'execution_root':str(EXECUTION),'publication_root':str(EXECUTION/'site/4d'),
        'head_before_commit':HEAD,'candidate_tree':TREE,'layout':p['execution_layout'],
        'native_qualification':ref(native_path),'native_completed_utc':q['utc'],'created_utc':utc(),
        'before':layout['before'],'after':after,'assets_mount':mount_row(EXECUTION/ASSETS),
        'runtime_inventory':layout['runtime_inventory'],'tickets_after':t,'helper':ref(__file__),
        'primary_layout_scope':'manual-checkout-only','no_local_primary_native_claim':True}
    # Validation uses only retained proof; no imported source guard or gate.
    write(POST,result)
    from living_flora_native_execution_layout import verify
    print(json.dumps(verify(p,native_path,ref(POST))),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=('prepare','post'))
    parser.add_argument('--source-pin');parser.add_argument('--native-qualification')
    args=parser.parse_args()
    if args.phase=='prepare':
        require(args.source_pin and not args.native_qualification,'prepare requires explicit source pin only')
        prepare(ref(args.source_pin))
    else:
        require(args.native_qualification and not args.source_pin,'post requires actual Native only')
        post(args.native_qualification)
