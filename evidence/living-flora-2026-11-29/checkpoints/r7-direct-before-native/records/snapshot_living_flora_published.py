"""Freeze a completed final publisher output, reusing only immutable H7 bytes.

Prepare/review this helper while Native runs, but execute only after the actual
manual Native/commit chain, any verified canonical refresh and the complete
original current-head preflight have finished. The actual final proof is required.
It never publishes, runs a browser, edits application/E files or changes Git refs.
Each invocation needs a brand-new explicit target and a fresh receipt path.

Example after the parent supplies readiness:
  python3 snapshot_living_flora_published.py \
    --target /tmp/living-flora-final-published \
    --receipt /workspace/work/living-flora-current-published-source.json \
    --preflight /workspace/work/ACTUAL_CURRENT_HEAD_PREFLIGHT_RECEIPT.json
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import uuid
from pathlib import Path

from living_flora_source import A, R, SOURCE, W, declaration, git, load

CURRENT = Path('/tmp/living-flora-published')
# Explicit infrastructure relocation, not a general permission to follow any
# replacement publication: bind this one logical alias to this physical root.
EXPECTED_CURRENT_PHYSICAL = Path('/dev/shm/living-flora-published')
MOUNTED_CURRENT = R/'site/4d'
MOUNT_REPAIR = W/'living-flora-native-layout-repair.json'
SAVED_SITE_ALIAS = W/'living-flora-site-alias-before-bindfs'
PRIOR = Path('/tmp/tree-refinement-h7-current-published')
PRIOR_RECEIPT = W/'tree-refinement-h7-current-published-source.json'
DEFAULT_PREFLIGHT = W/'living-flora-final-preflight-part2of32.json'
NODE = Path('/workspace/work/node22/bin/node')
SHA = re.compile(r'[0-9a-f]{64}')
ANSI = re.compile(r'\x1b\[[0-9;]*m')


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(',', ':')).encode()


def mount_unescape(value):
    """Decode only the kernel mountinfo path escapes, without invoking a shell."""
    return re.sub(r'\\(040|011|012|134)', lambda m: chr(int(m[1], 8)), value)


def current_mount_binding(physical):
    """Bind the exact owned real bindfs view to its declared physical backing.

    The repair receipt is provenance, not a pin to the repair-time publication:
    future completed publishes may legitimately change every payload row.
    Current mounted/backing inventories are compared independently in main().
    """
    repair_sha = digest(MOUNT_REPAIR)
    repair = json.loads(MOUNT_REPAIR.read_text())
    for flag in ('complete', 'published_payload_bytes_unchanged', 'real_directory_mount',
                 'git_check_ignore_passed', 'app_source_and_index_unchanged'):
        assert repair[flag] is True, ('Mount repair provenance', flag)
    assert repair['source_changed'] is False
    assert repair['live_published_logical'] == str(MOUNTED_CURRENT)
    assert repair['backing'] == str(physical) == str(EXPECTED_CURRENT_PHYSICAL)
    assert repair['saved_original_symlink'] == str(SAVED_SITE_ALIAS)
    assert repair['old_link_text'] == str(CURRENT)
    assert re.fullmatch(r'[a-f0-9]{40}', repair['source_tree'])
    assert re.fullmatch(r'[a-f0-9]{40}', repair['head_before_manual_commit'])
    assert SHA.fullmatch(repair['publication_merkle_before'])
    assert repair['publication_merkle_before'] == repair['publication_merkle_after']
    assert repair['entries_before'] > 0 and repair['bytes_before'] > 0
    saved = SAVED_SITE_ALIAS.lstat()
    assert stat.S_ISLNK(saved.st_mode) and os.readlink(SAVED_SITE_ALIAS) == str(CURRENT)
    root = MOUNTED_CURRENT.lstat()
    assert stat.S_ISDIR(root.st_mode) and not stat.S_ISLNK(root.st_mode)
    assert MOUNTED_CURRENT.resolve(strict=True) == MOUNTED_CURRENT and os.path.ismount(MOUNTED_CURRENT)
    matches = []
    for line in Path('/proc/self/mountinfo').read_text().splitlines():
        left, right = line.split(' - ', 1)
        fields, after = left.split(), right.split()
        if mount_unescape(fields[4]) != str(MOUNTED_CURRENT):
            continue
        assert len(fields) >= 6 and len(after) == 3
        matches.append({'mount_id': int(fields[0]), 'parent_mount_id': int(fields[1]),
                        'device': fields[2], 'root': mount_unescape(fields[3]),
                        'target': mount_unescape(fields[4]), 'options': sorted(fields[5].split(',')),
                        'optional_fields': fields[6:], 'filesystem': after[0],
                        'source': mount_unescape(after[1]), 'super_options': sorted(after[2].split(','))})
    assert len(matches) == 1, 'Exactly one declared real publication mount is required'
    mount = matches[0]
    assert mount['filesystem'] == 'fuse.bindfs' and mount['source'] == str(physical) and mount['root'] == '/'
    assert {'rw', 'nosuid', 'nodev'} <= set(mount['options'])
    assert os.geteuid() != 0, 'The declared bindfs view is owned by the unprivileged task user'
    assert {f'user_id={os.geteuid()}', f'group_id={os.getegid()}', 'default_permissions'} <= set(mount['super_options'])
    assert root.st_uid == os.geteuid() and root.st_gid == os.getegid()
    assert digest(MOUNT_REPAIR) == repair_sha, 'Mount repair receipt changed while reading'
    return {'path': str(MOUNTED_CURRENT), 'type': 'real fuse.bindfs directory mount',
            'physical_backing': str(physical), 'mountinfo': mount,
            'root_device': root.st_dev, 'root_inode': root.st_ino,
            'root_mode': format(stat.S_IMODE(root.st_mode), '04o'),
            'root_uid': root.st_uid, 'root_gid': root.st_gid,
            'root_mtime_ns': root.st_mtime_ns, 'root_ctime_ns': root.st_ctime_ns,
            'repair_provenance': {'path': str(MOUNT_REPAIR), 'sha256': repair_sha,
                                  'source_tree_at_repair': repair['source_tree'],
                                  'head_before_manual_commit': repair['head_before_manual_commit'],
                                  'repair_time_merkle_is_not_a_current_publication_pin': True},
            'saved_original_alias': {'path': str(SAVED_SITE_ALIAS), 'target': str(CURRENT),
                                     'device': saved.st_dev, 'inode': saved.st_ino,
                                     'mode': format(stat.S_IMODE(saved.st_mode), '04o'),
                                     'mtime_ns': saved.st_mtime_ns, 'ctime_ns': saved.st_ctime_ns}}


def current_alias_binding():
    logical = CURRENT.lstat()
    assert stat.S_ISLNK(logical.st_mode), 'Expected the explicitly declared /tmp publication alias'
    text = os.readlink(CURRENT)
    assert text == str(EXPECTED_CURRENT_PHYSICAL), 'Publication alias points at an undeclared replacement'
    physical = CURRENT.resolve(strict=True)
    assert physical == EXPECTED_CURRENT_PHYSICAL
    assert EXPECTED_CURRENT_PHYSICAL.resolve(strict=True) == EXPECTED_CURRENT_PHYSICAL
    info = physical.lstat()
    assert stat.S_ISDIR(info.st_mode) and not stat.S_ISLNK(info.st_mode)
    return {'logical_path': str(CURRENT), 'logical_type': 'symlink', 'link_target': text,
            'logical_device': logical.st_dev, 'logical_inode': logical.st_ino,
            'logical_mode': format(stat.S_IMODE(logical.st_mode), '04o'),
            'logical_mtime_ns': logical.st_mtime_ns, 'logical_ctime_ns': logical.st_ctime_ns,
            'physical_path': str(physical), 'physical_device': info.st_dev,
            'physical_inode': info.st_ino, 'physical_mode': format(stat.S_IMODE(info.st_mode), '04o'),
            'physical_mtime_ns': info.st_mtime_ns, 'physical_ctime_ns': info.st_ctime_ns,
            'mounted_view': current_mount_binding(physical)}


def entry_path(root, name):
    rel = Path(name)
    assert name == '.' or (not rel.is_absolute() and '..' not in rel.parts and name), name
    return root if name == '.' else root/rel


def evidence_path(value):
    path = Path(value)
    path = (path if path.is_absolute() else W/path).resolve(strict=True)
    assert path.is_file() and (path.is_relative_to(W) or path.is_relative_to('/tmp')), str(path)
    return path


def safe_symlink(root, relative, text):
    assert text and not Path(text).is_absolute() and '\0' not in text, (relative, text)
    link = entry_path(root, relative)
    lexical = Path(os.path.normpath(str(link.parent/text)))
    assert lexical.is_relative_to(root), (relative, text, 'lexical escape')
    # Also reject an indirect escape through another symlink, or a symlink loop.
    resolved = link.resolve(strict=False)
    assert resolved.is_relative_to(root), (relative, text, 'indirect escape')
    return resolved.relative_to(root).as_posix()


def inventory(root):
    """All entries without following directory symlinks; hash regular payloads.

    Directory bytes are logical0; directory hashes are Merkle hashes of immediate
    child name/type/mode/bytes/hash rows. Symlink bytes/hash describe link text.
    Ownership, mtime, inode and allocated directory bytes are not payload identity.
    Physical file identities are returned separately to refuse mutable hardlinks.
    """
    root = Path(root)
    assert root.is_dir() and not root.is_symlink(), str(root)
    rows, inodes = {}, {}

    def visit(relative):
        path = entry_path(root, relative)
        before = path.lstat()
        mode = format(stat.S_IMODE(before.st_mode), '04o')
        if stat.S_ISREG(before.st_mode):
            sha = digest(path)
            after = path.lstat()
            assert (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_mode) == (
                after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_mode), str(path)
            rows[relative] = {'type': 'file', 'mode': mode, 'bytes': before.st_size, 'sha256': sha}
            inodes[relative] = (before.st_dev, before.st_ino)
        elif stat.S_ISLNK(before.st_mode):
            text = os.readlink(path)
            rows[relative] = {'type': 'symlink', 'mode': mode, 'bytes': len(os.fsencode(text)),
                              'sha256': hashlib.sha256(os.fsencode(text)).hexdigest(), 'target': text,
                              'resolved_relative_target': safe_symlink(root, relative, text)}
        elif stat.S_ISDIR(before.st_mode):
            children = sorted(os.scandir(path), key=lambda e: os.fsencode(e.name))
            child_rows = []
            for child in children:
                name = child.name if relative == '.' else relative+'/'+child.name
                visit(name)
                child_rows.append({'name': child.name, **rows[name]})
            assert [e.name for e in sorted(os.scandir(path), key=lambda e: os.fsencode(e.name))] == [e.name for e in children], str(path)
            rows[relative] = {'type': 'directory', 'mode': mode, 'bytes': 0,
                              'sha256': hashlib.sha256(canonical(child_rows)).hexdigest()}
        else:
            raise AssertionError(f'No special files may enter a published snapshot: {path}')

    visit('.')
    return dict(sorted(rows.items())), inodes


def app_file_inodes():
    """Stat only: no file from the source app may be borrowed as a hardlink."""
    found = set()
    for parent, dirs, names in os.walk(A, followlinks=False):
        dirs[:] = [n for n in dirs if n != '.git']
        for name in names:
            path = Path(parent)/name
            try:
                info = path.stat()  # A file symlink's physical input is excluded too.
            except FileNotFoundError:
                continue
            if stat.S_ISREG(info.st_mode):
                found.add((info.st_dev, info.st_ino))
    return found


def verify_preflight(path, auth):
    proof = json.loads(path.read_text())
    assert proof['complete'] is True and proof['kind'] == 'preflight' and proof['part'] == '2/32'
    assert proof['passed'] is True and proof['exit_code'] == 0 and proof['timed_out'] is False
    assert proof['head'] == auth['head']
    assert proof['tree'] == proof['source_tree'] == auth['tree']
    log = evidence_path(proof['log'])
    assert SHA.fullmatch(proof['log_sha256']) and digest(log) == proof['log_sha256']
    outer = ANSI.sub('', log.read_text(errors='replace'))
    assert re.findall(r'^PREFLIGHT PASS — CI has nothing left to ask\. Open the PR\.$', outer, re.M) == [
        'PREFLIGHT PASS — CI has nothing left to ask. Open the PR.']
    assert 'PREFLIGHT FAIL' not in outer and not re.search(r'^\s*FAIL\s', outer, re.M)
    for marker in ('1/3  the gate a run already runs',
                   '2/3  does this change carry a changelog entry?',
                   '3/3  did a sibling slice take a ticket id this branch minted?'):
        assert marker in outer, marker
    assert re.search(r'^\s*ok\s+check\.sh\s*$', outer, re.M)
    check_steps = declaration((A/'tools/check.sh').read_bytes())
    expected = sum(every or i % 32 == 1 for i, every in enumerate(check_steps))
    rows = proof['internal_logs']
    assert len(rows) == 3, 'Preflight must preserve original check, changelog and collision logs'
    bindings, texts = [], []
    for row in rows:
        internal = evidence_path(row['path'])
        assert SHA.fullmatch(row['sha256']) and digest(internal) == row['sha256'], str(internal)
        texts.append(ANSI.sub('', internal.read_text(errors='replace')))
        bindings.append({'path': str(internal), 'sha256': row['sha256']})
    check_logs = [t for t in texts if re.search(r'^CHECK PASS — part ', t, re.M)]
    assert len(check_logs) == 1
    assert re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$', check_logs[0], re.M) == [('2/32', str(expected))]
    assert 'CHECK FAIL —' not in check_logs[0]
    assert sum(bool(re.match(r'^changelog entry: present —', t)) for t in texts) == 1
    assert sum(bool(re.match(r'^ticket ids: (?:not applicable —|no collision —)', t)) for t in texts) == 1
    return {'path': str(path), 'sha256': digest(path), 'head': proof['head'], 'source_tree': proof['tree'],
            'part': '2/32', 'steps': expected, 'log': str(log), 'log_sha256': proof['log_sha256'],
            'internal_logs': bindings, 'original_preflight_pass_and_all_internal_logs_verified': True}


def publication_bindings(root, auth):
    """Prove the candidate metadata, all current modules and plant/state data."""
    build_path = root/'build.json'
    assert build_path.is_file() and (root/'data/prebuilt/index.json').is_file()
    build = json.loads(build_path.read_text())
    version = git('rev-parse', '--short', 'HEAD').decode().strip()
    assert build['version'] == version and auth['head'].startswith(version)
    assert git('rev-parse', version+'^{commit}').decode().strip() == auth['head']
    prebuilt = json.loads((root/'data/prebuilt/index.json').read_text())
    assert prebuilt['build'] == version and prebuilt['format'] == 1
    assert {'frontage', 'ground', 'base', 'streets', 'yards'}.issubset(prebuilt['layers']['1835'])
    hashes, comparisons = {}, {}
    js_root = A/'renderers/web/js'
    source_js = sorted(js_root.rglob('*.js'))
    assert source_js
    wanted_js = set()
    for source in source_js:
        rel = 'walk/js/'+source.relative_to(js_root).as_posix()
        wanted_js.add(rel)
        if rel == 'walk/js/changelog.js':
            # Pure shim module: importing this constant cannot stamp source/mirror.
            canonical_shim = subprocess.check_output([
                str(NODE), '--input-type=module', '-e',
                "import {WALK_SHIM} from './tools/changelog_shim.mjs';process.stdout.write(WALK_SHIM);"], cwd=A)
            assert (root/rel).read_bytes() == canonical_shim
            hashes[rel] = digest(root/rel)
            hashes['js/changelog.js'] = digest(source)
            assert digest(root/'js/changelog.js') == hashes['js/changelog.js']
            comparisons[rel] = 'exact canonical WALK_SHIM'
            comparisons['js/changelog.js'] = 'source bytes'
        else:
            assert digest(root/rel) == digest(source), rel
            hashes[rel] = digest(root/rel)
            comparisons[rel] = 'source bytes'
    actual_js = {f.relative_to(root).as_posix() for f in (root/'walk/js').rglob('*.js')}
    assert actual_js == wanted_js, {'missing': sorted(wanted_js-actual_js), 'extra': sorted(actual_js-wanted_js)}
    records = ['data/liberties.json', 'data/gardens/1812.json', 'data/gardens/1835.json',
               'data/front_yards/1904.json', 'data/back_yards/1904.json', 'data/street_trees/1871.json',
               'data/street_trees/1904.json', 'data/context/1871.json', 'data/fire/1871.json']
    records += [f'data/scenes/{year}.json' for year in ('1812', '1835', '1871', '1904')]
    for rel in records:
        assert json.loads((root/rel).read_text()) == json.loads((A/rel).read_text()), rel
        hashes[rel] = digest(root/rel)
        comparisons[rel] = 'complete parsed JSON equals source; publisher whitespace compaction allowed'
    for rel in ['build.json', 'data/prebuilt/index.json']:
        hashes[rel] = digest(root/rel)
        comparisons[rel] = 'final Git head metadata and complete publisher prebuild listing'
    for entry in ['walk/index.html']+[f'{year}/index.html' for year in ('1812', '1835', '1871', '1904')]:
        body = (root/entry).read_text()
        assert re.search(r'id=[\"\']gate-build[\"\'][^>]*>build '+re.escape(version)+r'\s*·', body), entry
        hashes[entry] = digest(root/entry)
        comparisons[entry] = 'visible publisher stamp identifies the final head'
    assert not (root/'docs/RESEARCH/charles-coat-parent-inputs').exists(), 'Source-only research inputs must stay outside publication'
    return {'build': build, 'prebuilt': prebuilt, 'published_sha256': dict(sorted(hashes.items())),
            'comparison': dict(sorted(comparisons.items())), 'javascript_files': len(source_js),
            'build_resolves_to_actual_final_head': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', required=True, help='Brand-new explicit directory, on H7 snapshot filesystem')
    parser.add_argument('--receipt', default=str(W/'living-flora-current-published-source.json'))
    parser.add_argument('--preflight', default=str(DEFAULT_PREFLIGHT))
    args = parser.parse_args()
    target = Path(os.path.abspath(args.target))
    receipt = Path(os.path.abspath(args.receipt))
    publication_alias = current_alias_binding()
    current = Path(publication_alias['physical_path'])
    assert target.is_absolute() and target.parent.is_dir() and target.parent.resolve() == target.parent
    assert not target.exists() and not target.is_symlink(), 'Target must not already exist'
    assert receipt.parent.is_dir() and not receipt.exists() and not receipt.is_symlink(), 'Receipt must be fresh'
    assert receipt.is_relative_to(W) and not receipt.is_relative_to(W/'chicago-evidence')
    for forbidden in (CURRENT, current, PRIOR, R):
        assert not target.is_relative_to(forbidden) and not forbidden.is_relative_to(target), str(target)
        assert not receipt.is_relative_to(forbidden), str(receipt)
    assert not receipt.is_relative_to(target)
    assert current.is_dir() and not current.is_symlink()
    assert PRIOR.is_dir() and not PRIOR.is_symlink()
    assert target.parent.stat().st_dev == PRIOR.stat().st_dev, 'Target must share H7 filesystem to avoid copying the entire payload'
    policy_sha = digest(Path(__file__))
    source_policy_sha = digest(W/'living_flora_source.py')
    auth = load()  # Strict actual full-Native/manual-commit proof; never a guessed pass.
    publisher_continuity = None
    if publication_alias['mounted_view']['repair_provenance']['source_tree_at_repair'] != auth['manual_tree']:
        # A new manual source needs its own actual pre-Native epoch and fresh
        # Native/manual/preflight chain; the historical R5 repair stays R5.
        from living_flora_publisher_continuity import verify as verify_publisher_continuity
        publisher_continuity = verify_publisher_continuity(auth, auth['publisher_layout_witness'])
        assert publisher_continuity['manual_tree'] == auth['manual_tree']
    else:
        assert publication_alias['mounted_view']['repair_provenance']['source_tree_at_repair'] == auth['manual_tree'], 'Infrastructure repair must belong to the actual Native-qualified manual source'
    source_proof_sha = digest(SOURCE)
    preflight_path = evidence_path(args.preflight)
    preflight = verify_preflight(preflight_path, auth)
    binding = publication_bindings(current, auth)
    original_prior_receipt_sha = digest(PRIOR_RECEIPT)
    old = json.loads(PRIOR_RECEIPT.read_text())
    assert old['complete'] is True and Path(old['path']) == PRIOR
    assert old['head'] == '0074377edc586090fde0d51eec53b72303fe85d2'
    assert old['source_tree'] == '52a8bb41458eacaa445c3f8c78a5d18f2ec3eab7'
    assert current_alias_binding() == publication_alias, 'Publication alias/root identity moved before enumeration'
    source_before, mutable_inodes = inventory(current)
    mounted_before, mounted_inodes = inventory(MOUNTED_CURRENT)
    assert mounted_before == source_before, 'Current real mounted view differs from its physical backing'
    assert current_alias_binding() == publication_alias, 'Publication alias/mount identity moved during initial inventories'
    prior_before, prior_inodes = inventory(PRIOR)
    prior_inode_set = set(prior_inodes.values())
    for rel, sha in old['published_sha256'].items():
        assert prior_before[rel]['type'] == 'file' and prior_before[rel]['sha256'] == sha, rel
    forbidden_inodes = set(mutable_inodes.values()) | set(mounted_inodes.values()) | app_file_inodes()
    # Eligible hardlinks come only from the explicitly immutable prior snapshot,
    # and never from an inode currently shared with publication or app source.
    eligible = {}
    for rel, row in prior_before.items():
        if row['type'] == 'file' and prior_inodes[rel] not in forbidden_inodes:
            eligible.setdefault((row['bytes'], row['mode'], row['sha256']), rel)
    origins = {}
    copied_bytes = linked_bytes = copied_files = linked_files = 0
    for rel, row in source_before.items():
        if row['type'] != 'file':
            continue
        match = eligible.get((row['bytes'], row['mode'], row['sha256']))
        if match is None:
            origins[rel] = {'method': 'private copy2 from current publication'}
            copied_bytes += row['bytes']; copied_files += 1
        else:
            origins[rel] = {'method': 'hardlink from immutable prior only', 'prior_relative_path': match}
            linked_bytes += row['bytes']; linked_files += 1
    reserve = 16 * 1024 * 1024  # Directory/receipt overhead, not a payload budget.
    free = shutil.disk_usage(target.parent).free
    assert free >= copied_bytes+reserve, {'private_copy_bytes': copied_bytes, 'free': free}
    token = uuid.uuid4().hex
    result = {'complete': False, 'phase': 'validated-before-materialization', 'token': token,
              'path': str(target), 'head': auth['head'], 'source_tree': auth['tree'], 'pr': auth['pr'],
              'mutable_publication': str(CURRENT), 'mutable_publication_logical': str(CURRENT),
              'mutable_publication_physical': str(current), 'publication_alias_binding': publication_alias,
              'mutable_publication_mounted': str(MOUNTED_CURRENT),
              'publication_mount_binding': publication_alias['mounted_view'],
              'publisher_layout_continuity': publisher_continuity,
              'mounted_and_backing_merkle_before': source_before['.']['sha256'],
              'immutable_prior': str(PRIOR),
              'prior_receipt_sha256': original_prior_receipt_sha, 'source_proof_sha256': source_proof_sha,
              'snapshot_helper_sha256': policy_sha, 'source_policy_sha256': source_policy_sha,
              'preflight': preflight, **binding, 'entries': source_before, 'file_origins': origins,
              'entry_identity': 'Every path/type/mode/logical bytes/SHA256; directories use child-row Merkle hash and logical0bytes; symlink hash is exact link text. No inode/mtime/owner equivalence is claimed.',
              'private_copy_files': copied_files, 'private_copy_bytes': copied_bytes,
              'immutable_hardlink_files': linked_files, 'immutable_hardlink_bytes': linked_bytes,
              'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    with receipt.open('x') as stream:
        json.dump(result, stream, indent=2); stream.write('\n')

    def save():
        assert json.loads(receipt.read_text())['token'] == token, 'Receipt replaced by another writer'
        temp = receipt.with_name(receipt.name+'.tmp-'+token)
        with temp.open('x') as stream:
            json.dump(result, stream, indent=2); stream.write('\n')
        os.replace(temp, receipt)

    try:
        assert current_alias_binding() == publication_alias, 'Publication alias/root identity moved before copying'
        target.mkdir(mode=0o700)  # Exclusive; never remove or reuse an older target.
        directories = [rel for rel, row in source_before.items() if row['type'] == 'directory' and rel != '.']
        for rel in sorted(directories, key=lambda x: (len(Path(x).parts), x)):
            entry_path(target, rel).mkdir(mode=0o700)
        for rel, row in source_before.items():
            dest = entry_path(target, rel)
            if row['type'] == 'directory':
                continue
            if row['type'] == 'symlink':
                dest.symlink_to(row['target'])
                continue
            origin = origins[rel]
            if origin['method'] == 'hardlink from immutable prior only':
                old_path = entry_path(PRIOR, origin['prior_relative_path'])
                info = old_path.lstat()
                assert stat.S_ISREG(info.st_mode) and (info.st_dev, info.st_ino) not in forbidden_inodes
                assert format(stat.S_IMODE(info.st_mode), '04o') == row['mode'] and digest(old_path) == row['sha256']
                os.link(old_path, dest, follow_symlinks=False)
                # Never chmod/copystat/utime a shared link: prior bytes/modes stay intact.
            else:
                shutil.copy2(entry_path(current, rel), dest, follow_symlinks=False)
        for rel, row in sorted(source_before.items(), key=lambda x: (-len(Path(x[0]).parts), x[0])):
            if row['type'] == 'directory':
                os.chmod(entry_path(target, rel), int(row['mode'], 8))
        target_rows, target_inodes = inventory(target)
        assert target_rows == source_before, 'Target path/type/mode/bytes/hash set differs'
        assert not (set(target_inodes.values()) & forbidden_inodes), 'Snapshot shares a mutable source inode'
        for rel, origin in origins.items():
            if origin['method'] == 'hardlink from immutable prior only':
                assert target_inodes[rel] == prior_inodes[origin['prior_relative_path']]
            else:
                assert target_inodes[rel] not in prior_inode_set, rel
        source_after, mutable_after_inodes = inventory(current)
        mounted_after, mounted_after_inodes = inventory(MOUNTED_CURRENT)
        prior_after, _ = inventory(PRIOR)
        assert source_after == source_before, 'Current publisher output moved during snapshot'
        assert mounted_after == mounted_before == source_after, 'Mounted/backing publication inventories moved or diverged'
        assert not (set(target_inodes.values()) & (set(mutable_after_inodes.values()) | set(mounted_after_inodes.values()) | app_file_inodes())), 'Final snapshot shares a current mounted/backing/app inode'
        assert current_alias_binding() == publication_alias, 'Publication alias/root identity moved during snapshot'
        assert prior_after == prior_before, 'Immutable prior bytes/modes/path set changed'
        assert publication_bindings(target, auth) == binding
        assert load() == auth, 'Final source proof moved during snapshot'
        assert digest(SOURCE) == source_proof_sha and digest(W/'living_flora_source.py') == source_policy_sha
        assert digest(Path(__file__)) == policy_sha and digest(PRIOR_RECEIPT) == original_prior_receipt_sha
        assert verify_preflight(preflight_path, auth) == preflight
        if publisher_continuity is not None:
            assert verify_publisher_continuity(auth, auth['publisher_layout_witness']) == publisher_continuity
        result.update(complete=True, phase='frozen-independent-published-snapshot',
                      all_paths_modes_bytes_hashes_match=True, source_enumeration_unchanged_before_after=True,
                      publication_alias_and_physical_root_unchanged_before_after=True,
                      mount_provenance_and_binding_unchanged_before_after=True,
                      mounted_and_backing_inventories_match_before_after=True,
                      mounted_and_backing_merkle_after=source_after['.']['sha256'],
                      prior_enumeration_unchanged_before_after=True, no_source_substitution=True,
                      hardlinks_only_from_immutable_prior=True, no_mutable_source_or_app_inodes_shared=True,
                      copy_is_independent_of_future_publishes=True,
                      regular_files=sum(row['type']=='file' for row in target_rows.values()),
                      directories=sum(row['type']=='directory' for row in target_rows.values()),
                      symlinks=sum(row['type']=='symlink' for row in target_rows.values()),
                      logical_file_bytes=sum(row['bytes'] for row in target_rows.values() if row['type']=='file'),
                      publication_merkle_sha256=target_rows['.']['sha256'],
                      completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
        save()
        print(json.dumps({k: result[k] for k in ['complete', 'path', 'head', 'source_tree', 'regular_files',
                          'directories', 'symlinks', 'logical_file_bytes', 'private_copy_bytes',
                          'immutable_hardlink_bytes', 'copy_is_independent_of_future_publishes', 'completed_utc']}), flush=True)
    except BaseException as error:
        result.update(complete=False, phase='snapshot-failed-retained-for-inspection', failure=repr(error),
                      failed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
        save()
        raise


if __name__ == '__main__':
    main()
