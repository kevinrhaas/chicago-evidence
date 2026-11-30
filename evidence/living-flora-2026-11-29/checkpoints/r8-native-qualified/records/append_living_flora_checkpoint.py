"""Append a verified task checkpoint, optionally into a new empty real mount."""
import argparse, datetime, errno, hashlib, json, os, re, shutil, stat, subprocess
from pathlib import Path

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--stage',required=True)
parser.add_argument('--checkpoint',required=True)
parser.add_argument('--manifest-sha256',required=True)
parser.add_argument('--expected-tree',required=True)
parser.add_argument('--precreated-empty-mount',action='store_true',
                    help='Allow only a new, empty real bindfs checkpoint mount; never an existing checkpoint')
args=parser.parse_args()
assert re.fullmatch(r'[a-z0-9][a-z0-9-]+',args.checkpoint)
assert re.fullmatch(r'[0-9a-f]{64}',args.manifest_sha256)
assert re.fullmatch(r'[0-9a-f]{40}',args.expected_tree)
W=Path('/workspace/work')
stage=Path(args.stage).resolve()
assert stage.parent in (Path('/dev/shm'),Path('/tmp')) and stage.name.startswith('living-flora-evidence-')
root=W/'chicago-evidence/evidence/living-flora-2026-11-29/checkpoints'
target=root/args.checkpoint
receipt_path=W/('living-flora-evidence-append-'+args.checkpoint+'.json')
assert stage.is_dir() and not receipt_path.exists() and not receipt_path.is_symlink()
def mounted_target():
    assert target.is_dir() and not target.is_symlink() and target.resolve()==target
    assert os.path.ismount(target),'A real checkpoint mount is required'
    decode=lambda s:re.sub(r'\\([0-7]{3})',lambda m:chr(int(m[1],8)),s)
    records=[]
    for line in Path('/proc/self/mountinfo').read_text().splitlines():
        left,right=line.split(' - ',1);a,b=left.split(),right.split()
        if decode(a[4])==str(target):
            records.append({'mount_id':int(a[0]),'device':a[2],'root':decode(a[3]),
                            'target':decode(a[4]),'options':a[5],'filesystem':b[0],
                            'source':decode(b[1]),'super_options':b[2]})
    assert len(records)==1 and records[0]['filesystem']=='fuse.bindfs' and records[0]['root']=='/'
    backing=Path(records[0]['source'])
    assert backing.is_dir() and backing.resolve()==backing and backing.is_relative_to(Path('/dev/shm'))
    return {**records[0],'target_inode':[target.stat().st_dev,target.stat().st_ino],
            'backing_inode':[backing.stat().st_dev,backing.stat().st_ino]}
mount=None
if args.precreated_empty_mount:
    mount=mounted_target()
    assert not any(target.iterdir()) and not any(Path(mount['source']).iterdir()),'New mount must be empty'
    tracked=subprocess.check_output(['git','--no-optional-locks','ls-files','-z','--',
                                    str(target.relative_to(W/'chicago-evidence'))],
                                   cwd=W/'chicago-evidence',env={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_OPTIONAL_LOCKS':'0','GIT_TERMINAL_PROMPT':'0'})
    assert not tracked,'A tracked checkpoint can never be reused or hidden by a mount'
else:
    assert not target.exists() and not target.is_symlink()
def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
def inventory(directory):
    result={}
    for path in sorted(directory.rglob('*')):
        assert not path.is_symlink(),path
        if path.is_file():
            info=path.stat()
            result[str(path.relative_to(directory))]=(digest(path),info.st_size,stat.S_IMODE(info.st_mode))
    return result
assert digest(stage/'manifest.json')==args.manifest_sha256
manifest=json.loads((stage/'manifest.json').read_text())
assert manifest['scope']=='evidence/living-flora-2026-11-29' and manifest['ticket']=='T-3866'
assert manifest['capture_complete'] and manifest['source_tree']==args.expected_tree
assert manifest['production_promoted'] is False
incoming=inventory(stage)
stage_inodes={(p.stat().st_dev,p.stat().st_ino) for p in stage.rglob('*') if p.is_file()}
for name,row in manifest['files'].items():
    assert incoming[name]==(row['sha256'],row['bytes'],int(row['mode'],8)),name
assert set(incoming)-set(manifest['files'])=={'manifest.json'}
old={};by_identity={}
for checkpoint in sorted(root.iterdir()):
    if args.precreated_empty_mount and checkpoint==target:
        continue # Only this verified new empty target is excluded from prior history.
    assert checkpoint.is_dir() and not checkpoint.is_symlink()
    old[checkpoint]=inventory(checkpoint)
    for name,identity in old[checkpoint].items():
        by_identity.setdefault(identity,checkpoint/name)
if args.precreated_empty_mount:
    assert mounted_target()==mount and not any(target.iterdir())
else:
    target.mkdir()
linked=copied=cross_device_copied=0
cross_device_files=[]
for name,identity in incoming.items():
    destination=target/name
    destination.parent.mkdir(parents=True,exist_ok=True)
    assert not destination.exists() and not destination.is_symlink()
    if identity in by_identity:
        source=by_identity[identity]
        assert (source.stat().st_dev,source.stat().st_ino) not in stage_inodes,'Immutable source shares mutable-stage inode'
        try:
            os.link(source,destination)
        except OSError as error:
            if error.errno!=errno.EXDEV:raise
            shutil.copy2(source,destination)
            assert (destination.stat().st_dev,destination.stat().st_ino)!=(source.stat().st_dev,source.stat().st_ino)
            cross_device_copied+=identity[1]
            cross_device_files.append({'source':str(source),'path':name,'sha256':identity[0],'bytes':identity[1],'mode':oct(identity[2])})
        else:
            linked+=identity[1]
    else:
        shutil.copy2(stage/name,destination)
        copied+=identity[1]
    assert (destination.stat().st_dev,destination.stat().st_ino) not in stage_inodes
assert inventory(target)==incoming
if mount is not None:assert mounted_target()==mount,'Checkpoint mount changed during append'
for checkpoint,before in old.items():
    assert inventory(checkpoint)==before,checkpoint
receipt={'complete':True,'checkpoint':str(target),'stage':str(stage),
         'source_tree':manifest['source_tree'],'phase':manifest['phase'],
         'manifest_sha256':args.manifest_sha256,'file_count':len(incoming),
         'linked_from_immutable_checkpoint_bytes':linked,'private_copied_bytes':copied,
         'cross_device_copied_from_immutable_checkpoint_bytes':cross_device_copied,
         'cross_device_copied_from_immutable_files':cross_device_files,
         'precreated_empty_mount':args.precreated_empty_mount,'mount_provenance':mount,
         'prior_checkpoints_unchanged':True,'linked_from_mutable_inputs':False,
         'release_qualification_claimed':manifest['release_qualification_claimed'],
         'merged_claimed':manifest['merged_claimed'],'served_claimed':manifest['served_claimed'],
         'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
