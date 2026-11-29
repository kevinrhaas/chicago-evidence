#!/usr/bin/env python3
"""Inert standard-library verifier; never mounts, unmounts, runs a gate or edits source.

AFTER alone exercises UUID-owned scratch files through the mount. All phases
retain new layout evidence; no layout receipt is a Native/release qualification.
"""
import argparse, datetime, gzip, hashlib, json, os, re, stat, subprocess, uuid
from pathlib import Path

W=Path('/workspace/work'); R=W/'living-flora'; DATA=R/'chicago/4d/data'
BACK=Path('/dev/shm/living-flora-r6-private-data')
EXE=Path('/tmp/living-flora-bindfs-package/root/usr/bin/bindfs')
EXE_SHA='448177651f8fe35b1a42fd5e7f127103f14bfd40789f49ad837cc57527de5dbf'
D='79c238dca750617a1d262f6354346f6c4f2f165d'
OPTIONS='kernel_cache,attr_timeout=60,entry_timeout=60,negative_timeout=0'
BASE_ARGV=[str(EXE),'-f','--no-allow-other',str(BACK),str(DATA)]
CACHE_ARGV=[str(EXE),'-f','--no-allow-other','-o',OPTIONS,str(BACK),str(DATA)]
ENV={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_OPTIONAL_LOCKS':'0','GIT_TERMINAL_PROMPT':'0'}
def sha(b): return hashlib.sha256(b).hexdigest()
def body(q): return (json.dumps(q,sort_keys=True,separators=(',',':'))+'\n').encode()
def git(*a): return subprocess.check_output(['git','--no-optional-locks',*a],cwd=R,env=ENV)
def bound(p): return {'path':str(p),'sha256':sha(Path(p).read_bytes())}
def save(p,b):
    with p.open('xb') as f: f.write(b); f.flush(); os.fsync(f.fileno())
    return bound(p)
def tree_guard(t):
    assert git('rev-parse','HEAD').decode().strip()==D
    assert not git('diff','--name-only') and not git('ls-files','--others','--exclude-standard','-z')
    assert not git('ls-files','--unmerged','-z')
    subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',t],cwd=R,env=ENV,check=True)
    p=Path(git('rev-parse','--git-path','index').decode().strip()); p=p if p.is_absolute() else R/p
    return {'head':D,'tree':t,'index_sha256':sha(p.read_bytes())}
def inventory(root,private=False):
    assert root.is_dir() and not root.is_symlink() and root.resolve()==root
    entries={}; inodes={}
    for p in [root,*sorted(root.rglob('*'))]:
        s=p.lstat(); assert not stat.S_ISLNK(s.st_mode),p
        rel=p.relative_to(root).as_posix(); row={'mode':stat.S_IMODE(s.st_mode),'uid':s.st_uid,'gid':s.st_gid}
        if stat.S_ISDIR(s.st_mode): row['kind']='directory'
        else:
            assert stat.S_ISREG(s.st_mode),p
            b=p.read_bytes(); row.update(kind='file',bytes=len(b),sha256=sha(b),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
            inodes[rel]=[s.st_dev,s.st_ino,s.st_nlink]
            if private: assert s.st_nlink==1,p
        entries[rel]=row
    assert len({tuple(v[:2]) for v in inodes.values()})==len(inodes)
    return {'entries':entries,'merkle_sha256':sha(body(entries)),'file_inodes':inodes,
            'root_inode':[root.stat().st_dev,root.stat().st_ino]}
def tracked(t,inv):
    rows=git('ls-tree','-r','-z',t,'--','chicago/4d/data').split(b'\0'); count=0
    for raw in filter(None,rows):
        fields,name=raw.split(b'\t'); mode,kind,oid=fields.decode().split()
        assert kind=='blob' and mode in ('100644','100755')
        row=inv['entries'][Path(name.decode()).relative_to('chicago/4d/data').as_posix()]
        assert row['kind']=='file' and row['git_blob_sha1']==oid
        assert bool(row['mode']&0o111)==(mode=='100755'); count+=1
    assert count>0; return count
def mount(phase):
    rows=[]
    for line in Path('/proc/self/mountinfo').read_text().splitlines():
        left,right=line.split(' - ',1); a,b=left.split(),right.split()
        if a[4]==str(DATA): rows.append({'raw':line,'id':a[0],'device':a[2],'root':a[3],
                                        'filesystem':b[0],'source':b[1],'super_options':b[2]})
    assert len(rows)==1 and rows[0]['filesystem']=='fuse.bindfs' and rows[0]['root']=='/'
    assert rows[0]['source']==str(BACK) and os.path.ismount(DATA)
    assert set(rows[0]['super_options'].split(','))=={'rw','user_id='+str(os.getuid()),
                                                  'group_id='+str(os.getgid()),'default_permissions'}
    expected=BASE_ARGV if phase=='before' else CACHE_ARGV; daemons=[]
    for p in Path('/proc').glob('[0-9]*/cmdline'):
        try:
            argv=p.read_bytes().rstrip(b'\0').decode().split('\0')
            if argv[-2:]==[str(BACK),str(DATA)]:
                assert argv==expected and (p.parent/'exe').resolve()==EXE.resolve()
                assert sha((p.parent/'exe').read_bytes())==EXE_SHA
                daemons.append({'pid':int(p.parent.name),'argv':argv,'exe':bound(EXE)})
        except (FileNotFoundError,PermissionError,ProcessLookupError): continue
    assert len(daemons)==1 and daemons[0]['exe']['sha256']==EXE_SHA
    return {'mountinfo':rows[0],'daemon':daemons[0]}
def scratch():
    name='.living-flora-cache-probe-'+uuid.uuid4().hex; a=DATA/name; b=DATA/(name+'-new'); c=DATA/(name+'-renamed')
    assert all(not p.exists() and not p.is_symlink() for p in (a,b,c)); records=[]; owned=set()
    def compare(p,want,operation):
        physical=BACK/p.name; assert p.read_bytes()==physical.read_bytes()==want
        assert stat.S_IMODE(p.stat().st_mode)==stat.S_IMODE(physical.stat().st_mode)
        assert physical.stat().st_nlink==1
        records.append({'operation':operation,'sha256':sha(want),'bytes':len(want),
                        'mode':stat.S_IMODE(physical.stat().st_mode)})
    try:
        with a.open('xb') as f: owned.add(a); f.write(b'first-cache-block')
        compare(a,b'first-cache-block','create/warm-read'); a.read_bytes(); a.stat()
        with a.open('r+b') as f: f.write(b'other-cache-block')
        compare(a,b'other-cache-block','same-size-overwrite')
        with a.open('ab') as f: f.write(b'-append')
        compare(a,b'other-cache-block-append','append')
        with a.open('r+b') as f: f.truncate(5)
        compare(a,b'other','truncate')
        with b.open('xb') as f: owned.add(b); f.write(b'atomic-new')
        os.replace(b,a); owned.discard(b); compare(a,b'atomic-new','atomic-replace')
        a.chmod(0o640); compare(a,b'atomic-new','chmod'); assert stat.S_IMODE(a.stat().st_mode)==0o640
        a.rename(c); owned.discard(a); owned.add(c)
        assert not a.exists() and not (BACK/a.name).exists(); compare(c,b'atomic-new','rename')
        c.unlink(); owned.discard(c); assert not c.exists() and not (BACK/c.name).exists()
        with a.open('xb') as f: owned.add(a); f.write(b'recreated')
        compare(a,b'recreated','unlink/recreate'); a.unlink(); owned.discard(a)
        assert not a.exists() and not (BACK/a.name).exists()
    finally:
        for p in owned: p.unlink(missing_ok=True)  # Only successfully created exact scratch names.
    return records
def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('phase',choices=['before','after','post-native'])
    parser.add_argument('--tree',required=True); parser.add_argument('--out-dir',required=True); parser.add_argument('--baseline')
    args=parser.parse_args(); assert re.fullmatch('[0-9a-f]{40}',args.tree)
    out=Path(args.out_dir).resolve(); assert out.parent==W and re.fullmatch('living-flora-data-cache-[A-Za-z0-9_-]+',out.name)
    assert not out.exists(); out.mkdir(); guard=tree_guard(args.tree); provenance=mount(args.phase)
    logical=inventory(DATA); physical=inventory(BACK,True); assert logical['entries']==physical['entries']
    count=tracked(args.tree,physical); baseline=None
    if args.phase!='before':
        assert args.baseline; p=Path(args.baseline).resolve(); assert p.is_relative_to(W) and not p.is_relative_to(R)
        baseline=json.loads(p.read_bytes()); assert baseline['complete'] is True and baseline['head']==D and baseline['tree']==args.tree
        assert baseline['phase']==('before' if args.phase=='after' else 'after')
        link=baseline['inventory']; archive=Path(link['path']).resolve(); assert archive==p.parent/'inventories.json.gz'
        b=archive.read_bytes(); assert sha(b)==link['sha256']; old=json.loads(gzip.decompress(b))
        assert physical['entries']==old['physical']['entries']
        if args.phase=='after': assert physical['file_inodes']==old['physical']['file_inodes']
    else: assert args.baseline is None
    probes=scratch() if args.phase=='after' else []
    if probes:
        again=inventory(DATA); backing=inventory(BACK,True)
        assert again['entries']==logical['entries']==backing['entries']
        assert backing['file_inodes']==physical['file_inodes']; logical,physical=again,backing
    native=None
    if args.phase=='post-native':
        active=json.loads((W/'living-flora-request.json').read_bytes())
        p=(W/active['native_qualification']).resolve(); q=json.loads(p.read_bytes())
        pin=(W/active['candidate_source']).resolve(); candidate=json.loads(pin.read_bytes())
        assert all(v.is_relative_to(W) and not v.is_relative_to(R) for v in (p,pin))
        assert q['complete'] is True and q['complete_before_manual_commit'] is True and q['source']==candidate
        assert candidate['data_cache_layout']==bound(Path(args.baseline).resolve()) and provenance==baseline['mount']
        assert candidate['candidate_tree']==args.tree and candidate['base']==candidate['head_before_commit']==D
        assert q['unique_runtime_steps']==candidate['runtime_steps']==1475 and candidate['every_part_steps']==3
        assert q['jobs']==4 and q['outer_cap_seconds_per_original_part']==590 and q['coverage32']==[1]*32
        assert q['all32_residues_exactly_once'] is True and candidate['manual_commit_created'] is False
        assert q['original_check_sha256']==sha(git('show',args.tree+':chicago/4d/tools/check.sh'))
        for name,value in candidate['source_sha256'].items(): assert sha((R/name).read_bytes())==value
        for row in q['parts']: assert row['source_tree']==args.tree and sha(Path(row['log']).read_bytes())==row['log_sha256']
        native={'qualification':bound(p),'candidate':bound(pin),'kind':'Observed bound complete Native receipt; layout is not its qualifier'}
        if ('execution_layout' in candidate or candidate.get('native_execution_root',str(R))!=str(R)
                or q.get('execution_root',str(R))!=str(R)):
            post_reader=Path(candidate['execution_post_verifier']['path']).resolve()
            if post_reader==W/'living_flora_native_execution_post_r8.py':
                from living_flora_native_execution_post_r8 import verify
            else:
                assert post_reader==W/'living_flora_native_execution_post.py'
                from living_flora_native_execution_post import verify
            assert candidate['primary_layout_scope']=='manual-checkout-only'
            post=(W/active['native_execution_post']).resolve()
            assert post.is_relative_to(W) and not post.is_relative_to(R) and not post.is_relative_to(W/'chicago-evidence')
            execution_post=bound(post); execution=verify(candidate,p,execution_post)
            assert execution['complete'] is True and execution['manual_root']==str(R)
            assert execution['execution_root']==candidate['native_execution_root']=='/dev/shm/living-flora-native-source-r7'
            assert execution['publication_root']==execution['execution_root']+'/site/4d'
            assert execution['no_local_primary_native_claim'] is True
            native.update(execution_post=execution_post,execution_root=execution['execution_root'],
                          publication_root=execution['publication_root'],manual_root=str(R),Native_uses_this_manual_cache=False)
    assert tree_guard(args.tree)==guard and mount(args.phase)==provenance
    archive=save(out/'inventories.json.gz',gzip.compress(body({'logical':logical,'physical':physical}),mtime=0))
    receipt={'schema':'living-flora-data-cache-layout/v1','complete':True,'phase':args.phase,'head':D,'tree':args.tree,
        'source_guard':guard,'mount':provenance,'inventory':archive,'data_merkle_sha256':physical['merkle_sha256'],
        'tracked_data_blobs_checked':count,'all_physical_files_nlink1':True,'scratch_operations':probes,'native_binding':native,
        'baseline':bound(Path(args.baseline).resolve()) if baseline else None,
        'physical_inode_changes_since_baseline':[n for n,v in physical['file_inodes'].items()
            if baseline and old['physical']['file_inodes'].get(n)!=v],
        'source_data_bytes_modes_Git_tree_verified':True,'Native_or_release_qualification_claimed':False,
        'primary_layout_scope':'manual-checkout-only',
        'helper':bound(Path(__file__).resolve()),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    print(json.dumps(save(out/'receipt.json',body(receipt)),sort_keys=True))
if __name__=='__main__': main()
