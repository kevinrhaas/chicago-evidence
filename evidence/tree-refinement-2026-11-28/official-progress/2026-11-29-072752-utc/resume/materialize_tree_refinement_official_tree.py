"""Recover only our private checkout, reading exact committed Git blobs.

Fixed unchanged binary inputs may share inodes with immutable H6. Editable
source, compressed inputs, and all publisher destinations are always private.
No commit, remote push, or release qualification is produced here.
"""
import datetime
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from tree_refinement_h6_source import load, W, R as baseline

root = W / 'tree-refinement-official-current'
target = sys.argv[1]
assert len(target) == 40 and all(c in '0123456789abcdef' for c in target)
assert root.is_dir() and not root.is_symlink() and (root / '.git').is_dir()
env = dict(os.environ)
for name in ('GH_TOKEN', 'GITHUB_TOKEN', 'CHICAGO_TICKETS_DIR'):
    env.pop(name, None)

def git(*args, cwd=root):
    return subprocess.check_output(['git', *args], cwd=cwd, env=env)

def entries(ref, cwd=root):
    result = {}
    for row in git('ls-tree', '-r', '-z', ref, cwd=cwd).split(b'\0'):
        if row:
            meta, name = row.split(b'\t', 1)
            mode, kind, oid = meta.decode().split()
            assert kind == 'blob', (name, kind)
            result[name.decode()] = (mode, oid)
    return result

proof = load()
original = entries(proof['head'], cwd=baseline)
wanted = entries(target)
before = git('rev-parse', 'HEAD').decode().strip()
existing = entries(before)
populated = any(path.name != '.git' for path in root.iterdir())
if populated:
    old_receipt = json.loads((W/'tree-refinement-official-checkout-recovered.json').read_text())
    assert old_receipt['complete'] and old_receipt['head'] == before
    assert not git('--no-optional-locks', 'status', '--porcelain').strip(), 'Inspect unexpected working changes before replacing any path'
binary = {'.glb', '.png', '.jpg', '.jpeg', '.webp', '.avif', '.gif',
          '.tif', '.tiff', '.pdf', '.zip', '.mp4', '.webm', '.woff',
          '.woff2', '.ttf', '.otf', '.ico', '.bin', '.wav', '.mp3', '.ogg'}
counts = {'shared_input_bytes': 0, 'private_bytes': 0,
          'git_blob_bytes': 0, 'retained_exact_paths': 0}

# This checkout is owned by this task. Delete only previously tracked paths
# absent from the chosen official tree, never a neighbouring worktree.
for name in set(existing) - set(wanted):
    file = root / name
    if file.is_file() or file.is_symlink():
        file.unlink()

reader = subprocess.Popen(['git', 'cat-file', '--batch'], cwd=root,
                          env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
try:
    for index, (name, (mode, oid)) in enumerate(wanted.items()):
        rel = Path(name)
        assert not rel.is_absolute() and '..' not in rel.parts
        dest = root / rel
        if dest.is_file() or dest.is_symlink():
            # Reuse only bytes and executable/symlink modes proven exact.
            if populated and existing.get(name) == (mode, oid):
                counts['retained_exact_paths'] += 1
                continue
            actual = git('hash-object', '--no-filters', '--', name).decode().strip() if not dest.is_symlink() else None
            valid_mode = (mode == '100755') == bool(dest.stat().st_mode & stat.S_IXUSR) if not dest.is_symlink() else False
            if actual == oid and valid_mode:
                counts['retained_exact_paths'] += 1
                continue
            dest.unlink()
        dest.parent.mkdir(parents=True, exist_ok=True)
        source = baseline / rel
        same = original.get(name) == (mode, oid)
        if same and mode == '120000':
            dest.symlink_to(os.readlink(source))
        elif same and mode in ('100644', '100755'):
            if name.startswith('chicago/4d/') and rel.suffix.lower() in binary:
                os.link(source, dest)
                counts['shared_input_bytes'] += source.stat().st_size
            else:
                shutil.copy2(source, dest)
                counts['private_bytes'] += source.stat().st_size
        else:
            reader.stdin.write((oid + '\n').encode()); reader.stdin.flush()
            header = reader.stdout.readline().decode().split()
            assert header[:2] == [oid, 'blob'], header
            size = int(header[2])
            data = reader.stdout.read(size)
            assert len(data) == size and reader.stdout.read(1) == b'\n'
            if mode == '120000':
                dest.symlink_to(os.fsdecode(data))
            else:
                assert mode in ('100644', '100755'), (name, mode)
                dest.write_bytes(data)
                dest.chmod(0o755 if mode == '100755' else 0o644)
            counts['git_blob_bytes'] += size
        if index and index % 5000 == 0:
            print('Materialized', index, 'of', len(wanted), flush=True)
finally:
    reader.stdin.close()
    reader.wait()

# Updating index/ref without -u avoids rewriting or chmodding shared inputs.
read_tree = ['git', 'read-tree', '-i', '-m', before, target] if populated else ['git', 'read-tree', target]
subprocess.run(read_tree, cwd=root, env=env, check=True)
subprocess.run(['git', 'update-ref', 'HEAD', target], cwd=root, env=env, check=True)
subprocess.run(['git', 'update-index', '--refresh'], cwd=root, env=env, check=True)
subprocess.run(['bash', 'chicago/4d/tools/setup-merge-drivers.sh'], cwd=root,
               env=env, check=True, stdout=subprocess.DEVNULL)
assert not git('--no-optional-locks', 'status', '--porcelain').strip()
assert git('rev-parse', 'HEAD').decode().strip() == target
assert git('write-tree').decode().strip() == git('rev-parse', target + '^{tree}').decode().strip()
# Hardlink creation changes ctime; refresh only immutable sources' Git stat
# caches so their actual clean-byte checks remain inexpensive and unchanged.
for name in ('better-trees-refinement', 'tree-refinement-composition-native-a',
             'tree-refinement-composition-native-b'):
    subprocess.run(['git', 'update-index', '--refresh'], cwd=W/name,
                   env=env, check=True, stdout=subprocess.DEVNULL)
load()
receipt = {'complete': True, 'checkout': str(root), 'head': target,
           'tree': git('rev-parse', target + '^{tree}').decode().strip(),
           'tracked_files': len(wanted), 'counts': counts,
           'clean_index_and_worktree': True, 'immutable_sources_preserved': True,
           'no_commit_or_qualification_created': True,
           'workspace_free_bytes': shutil.disk_usage(W).free,
           'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-official-checkout-recovered.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps(receipt), flush=True)
