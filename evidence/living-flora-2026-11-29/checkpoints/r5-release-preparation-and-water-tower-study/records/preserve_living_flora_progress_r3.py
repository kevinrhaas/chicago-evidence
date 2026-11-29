"""Append one verified immutable evidence checkpoint; never link mutable inputs."""
import datetime, hashlib, json, os, shutil, stat
from pathlib import Path

W = Path('/workspace/work')
stage = Path('/dev/shm/living-flora-evidence-progress-r3-recovery-v2-20261129T162139Z')
root = W / 'chicago-evidence/evidence/living-flora-2026-11-29/checkpoints'
target = root / 'generated-report-and-native-recovery-r3'
assert stage.is_dir() and not target.exists()

def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def inventory(p):
    answer = {}
    for q in sorted(p.rglob('*')):
        assert not q.is_symlink(), q
        if q.is_file():
            s = q.stat()
            answer[str(q.relative_to(p))] = (digest(q), s.st_size, stat.S_IMODE(s.st_mode))
    return answer

manifest = json.loads((stage / 'manifest.json').read_text())
assert digest(stage / 'manifest.json') == '9689b9fd644de2df20a91363e6d4a6fc85baf965aa58a1c2f61dc03a32971916'
assert manifest['source_tree'] == '8631fe73ffb19fe7728b39a942de7068ed278932'
assert manifest['phase'] == 'progress' and manifest['capture_complete']
assert not any(manifest[x] for x in ('release_qualification_claimed', 'merged_claimed', 'served_claimed', 'production_promoted'))
incoming = inventory(stage)
for name, row in manifest['files'].items():
    assert incoming[name] == (row['sha256'], row['bytes'], int(row['mode'], 8)), name
old = {}
by_identity = {}
for checkpoint in sorted(root.iterdir()):
    assert checkpoint.is_dir() and not checkpoint.is_symlink()
    old[checkpoint] = inventory(checkpoint)
    for name, identity in old[checkpoint].items():
        by_identity.setdefault(identity, checkpoint / name)
target.mkdir()
linked = copied = 0
for name, identity in incoming.items():
    destination = target / name
    destination.parent.mkdir(parents=True, exist_ok=True)
    if identity in by_identity:
        os.link(by_identity[identity], destination)
        linked += identity[1]
    else:
        shutil.copy2(stage / name, destination)
        assert destination.stat().st_ino != (stage / name).stat().st_ino
        copied += identity[1]
assert inventory(target) == incoming
for checkpoint, before in old.items():
    assert inventory(checkpoint) == before, checkpoint
receipt = {
    'complete': True, 'checkpoint': str(target), 'stage': str(stage),
    'source_tree': manifest['source_tree'], 'phase': manifest['phase'],
    'manifest_sha256': digest(target / 'manifest.json'),
    'file_count': len(incoming), 'linked_from_immutable_checkpoint_bytes': linked,
    'private_copied_bytes': copied, 'prior_checkpoints_unchanged': True,
    'linked_from_mutable_inputs': False,
    'release_qualification_claimed': False,
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
}
(W / 'living-flora-progress-r3-evidence-copy.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))
