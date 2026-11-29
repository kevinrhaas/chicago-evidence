"""Append a verified task checkpoint using only immutable prior-file hardlinks."""
import argparse, datetime, hashlib, json, os, re, shutil, stat
from pathlib import Path

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--stage',required=True)
parser.add_argument('--checkpoint',required=True)
parser.add_argument('--manifest-sha256',required=True)
parser.add_argument('--expected-tree',required=True)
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
assert stage.is_dir() and not target.exists() and not receipt_path.exists()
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
for name,row in manifest['files'].items():
    assert incoming[name]==(row['sha256'],row['bytes'],int(row['mode'],8)),name
assert set(incoming)-set(manifest['files'])=={'manifest.json'}
old={};by_identity={}
for checkpoint in sorted(root.iterdir()):
    assert checkpoint.is_dir() and not checkpoint.is_symlink()
    old[checkpoint]=inventory(checkpoint)
    for name,identity in old[checkpoint].items():
        by_identity.setdefault(identity,checkpoint/name)
target.mkdir()
linked=copied=0
for name,identity in incoming.items():
    destination=target/name
    destination.parent.mkdir(parents=True,exist_ok=True)
    if identity in by_identity:
        os.link(by_identity[identity],destination)
        linked+=identity[1]
    else:
        shutil.copy2(stage/name,destination)
        assert destination.stat().st_ino!=(stage/name).stat().st_ino
        copied+=identity[1]
assert inventory(target)==incoming
for checkpoint,before in old.items():
    assert inventory(checkpoint)==before,checkpoint
receipt={'complete':True,'checkpoint':str(target),'stage':str(stage),
         'source_tree':manifest['source_tree'],'phase':manifest['phase'],
         'manifest_sha256':args.manifest_sha256,'file_count':len(incoming),
         'linked_from_immutable_checkpoint_bytes':linked,'private_copied_bytes':copied,
         'prior_checkpoints_unchanged':True,'linked_from_mutable_inputs':False,
         'release_qualification_claimed':manifest['release_qualification_claimed'],
         'merged_claimed':manifest['merged_claimed'],'served_claimed':manifest['served_claimed'],
         'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
