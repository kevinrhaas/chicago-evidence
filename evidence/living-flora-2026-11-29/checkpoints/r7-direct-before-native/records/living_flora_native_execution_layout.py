"""R7 retained layout proofs and cheap live readiness; never imports Source.load.

Only verify_ready reads the live execution root. verify uses retained before/after
inventories and original Native records, so later release checks need no live R7.
"""
from __future__ import annotations
import gzip, hashlib, json, os, re, stat, subprocess
from pathlib import Path

W = Path('/workspace/work')
MANUAL = W / 'living-flora'
EXECUTION = Path('/dev/shm/living-flora-native-source-r7')
SUPPORT = Path('/dev/shm/living-flora-native-r7-support')
HEAD = '79c238dca750617a1d262f6354346f6c4f2f165d'
TREE = '35c78d7230a5f4a8104a031c8c066ffefff879be'
BRANCH = 'steward/t3866-living-flora'
LAYOUT = W / 'living-flora-native-source-r7-layout.json'
POST = W / 'living-flora-native-source-r7-post.json'
ASSETS = 'chicago/4d/assets'
ENVIRONMENT = {'NODE_PATH': str(SUPPORT / 'node_modules'),
               'TMPDIR': '/tmp/living-flora-native-tmp-r7'}

def require(ok, message):
    if not ok: raise ValueError(message)

def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def ref(path):
    return {'path': str(Path(path).absolute()), 'sha256': digest(path)}

def bound(row):
    require(isinstance(row, dict) and isinstance(row.get('path'), str) and
            re.fullmatch('[0-9a-f]{64}', row.get('sha256', '')), 'invalid retained binding')
    p = Path(row['path'])
    require(p.is_absolute() and p.is_file() and not p.is_symlink(), 'missing/nonregular proof: ' + str(p))
    require(digest(p) == row['sha256'], 'retained proof changed: ' + str(p))
    return p

def document(row):
    p = bound(row)
    data = gzip.decompress(p.read_bytes()) if p.suffix == '.gz' else p.read_bytes()
    return json.loads(data)

def git_env():
    env = dict(os.environ)
    for key in list(env):
        if key.startswith('GIT_') or key in ('GH_TOKEN', 'GITHUB_TOKEN', 'CHICAGO_TICKETS_DIR'):
            env.pop(key, None)
    env.update(GIT_NO_LAZY_FETCH='1', GIT_OPTIONAL_LOCKS='0',
               GIT_TERMINAL_PROMPT='0', GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL='/dev/null')
    return env

def git(root, *args):
    return subprocess.check_output(['git', *args], cwd=root, env=git_env()).decode().strip()

def tree_oid(entries):
    """Reconstruct the actual Git tree object identity from all retained leaf rows."""
    root = {}
    for name, row in entries.items():
        bits = name.split('/')
        require(not name.startswith('/') and all(x not in ('', '.', '..') for x in bits), 'invalid Git path')
        node = root
        for part in bits[:-1]: node = node.setdefault(part, {})
        require(bits[-1] not in node, 'duplicate Git path')
        node[bits[-1]] = (row['mode'], row['oid'])
    def encode(node):
        rows = []
        for name, child in node.items():
            mode, oid = ('40000', encode(child)) if isinstance(child, dict) else child
            rows.append((name.encode() + (b'/' if mode == '40000' else b''),
                         mode.encode() + b' ' + name.encode() + b'\0' + bytes.fromhex(oid)))
        raw = b''.join(row for _, row in sorted(rows))
        return hashlib.sha1(b'tree ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    return encode(root)

def check_inventory(row, expected_tree=TREE):
    q = document(row)
    require(q.get('schema') == 'living-flora-source-inventory/v1', 'wrong inventory schema')
    entries, files = q['git_entries'], q['files']
    require(tree_oid(entries) == expected_tree and set(entries) == set(files), 'incomplete/wrong Git tree inventory')
    for name, expected in entries.items():
        actual = files[name]
        require(all(actual[k] == expected[k] for k in ('mode', 'oid', 'bytes')), 'source Git mismatch: ' + name)
        require(re.fullmatch('[0-9a-f]{64}', actual['sha256']) is not None, 'bad source SHA256')
    require(q['head'] == HEAD and q['index_tree'] == expected_tree and q['branch'] == BRANCH,
            'inventory checkout identity mismatch')
    return q

def identity(path):
    p = Path(path); s = p.lstat()
    require(p.is_dir() and not p.is_symlink(), 'expected real directory: ' + str(p))
    return {'device': s.st_dev, 'inode': s.st_ino}

def mount_row(path):
    target = str(Path(path))
    for line in Path('/proc/self/mountinfo').read_text().splitlines():
        left, right = line.split(' - ', 1); a, b = left.split(), right.split()
        mountpoint = re.sub(r'\\([0-7]{3})', lambda m: chr(int(m[1], 8)), a[4])
        if mountpoint == target:
            return {'raw': line, 'id': a[0], 'device': a[2], 'target': mountpoint,
                    'options': a[5], 'filesystem': b[0], 'source': b[1], 'super_options': b[2]}
    raise ValueError('required read-only asset mount absent')

def live_mount(expected):
    actual = mount_row(EXECUTION / ASSETS)
    require(actual == expected and actual['filesystem'] == 'fuse.bindfs' and
            'ro' in actual['options'].split(',') and actual['source'] == str(MANUAL / ASSETS),
            'asset read-only mount epoch changed')
    return actual

def check_ticket(root):
    matches = list((Path(root) / 'chicago/4d/tickets').glob('T-3750-3999/T-3866-*.md'))
    require(len(matches) == 1 and not matches[0].is_symlink(), 'actual T3866 ticket absent/ambiguous')
    text = matches[0].read_text()
    require(re.search(r'^id: T-3866$', text, re.M) and re.search(r'^state: review$', text, re.M)
            and re.search(r'^pr: 2500$', text, re.M), 'T3866 private ticket no longer review/PR2500')
    return ref(matches[0])

def verify_ready(candidate, binding=None):
    """Cheap live guard. Full source bytes were scanned once in preparation."""
    binding = binding or candidate.get('execution_layout')
    q = document(binding)
    require(q.get('schema') == 'living-flora-native-execution-layout/v1' and q.get('complete') is True,
            'execution layout not ready')
    require(candidate['head_before_commit'] == q['head_before_commit'] == HEAD and
            candidate['candidate_tree'] == q['candidate_tree'] == TREE and
            candidate['base'] == q['base'] == HEAD and candidate['branch'] == q['branch'] == BRANCH,
            'candidate execution identity mismatch')
    require(q['manual_root'] == str(MANUAL) and q['execution_root'] == str(EXECUTION) and
            q['publication_root'] == str(EXECUTION / 'site/4d') and
            q['execution_environment'] == ENVIRONMENT, 'unexpected execution roots/environment')
    bound(q['helper']); bound(q['verifier'])
    require(q['verifier'] == ref(__file__), 'execution verifier changed')
    # Hash the compact retained inventory bytes, without rescanning either 6.8 GB source.
    bound(q['before']); bound(q['runtime_inventory']); bound(q['tickets_before'])
    require(identity(EXECUTION) == q['execution_identity'] and
            identity(EXECUTION / '.git') == q['git_identity'] and
            identity(EXECUTION / 'site/4d') == q['publication_identity'] and
            identity(SUPPORT / 'node_modules') == q['node_modules_identity'], 'private directory identity changed')
    live_mount(q['assets_mount'])
    require(git(EXECUTION, 'rev-parse', 'HEAD') == HEAD and
            git(EXECUTION, 'symbolic-ref', '--short', 'HEAD') == BRANCH and
            git(EXECUTION, 'rev-parse', 'origin/dev') == HEAD, 'live private Git identity changed')
    require((EXECUTION / '.git/objects/info/alternates').read_text() == q['git_alternates_text'],
            'private object borrowing changed')
    for path, expected in q['protocol_sha256'].items():
        require(digest(EXECUTION / path) == expected, 'original gate protocol changed: ' + path)
    for key, value in q['local_config'].items():
        require(git(EXECUTION, 'config', '--local', '--get', key) == value, 'private Git config changed: ' + key)
    for row in q['runtime_packages']: bound(row)
    check_ticket(EXECUTION)
    return {'complete': True, 'manual_root': str(MANUAL), 'execution_root': str(EXECUTION),
            'publication_root': str(EXECUTION / 'site/4d'), 'head_before_commit': HEAD,
            'candidate_tree': TREE, 'base': HEAD, 'branch': BRANCH,
            'layout': binding, 'before': q['before'], 'execution_environment': ENVIRONMENT,
            'live_epoch_guard': True, 'full_source_scan_repeated': False,
            'no_native_pass_claimed': True}

def verify(candidate, native, post_binding):
    """Verify retained complete pre/post source proof, with no live R7 dependency."""
    layout_binding = candidate['execution_layout']; layout = document(layout_binding)
    post = document(post_binding)
    require(layout.get('complete') is True and layout.get('schema') == 'living-flora-native-execution-layout/v1', 'bad ready receipt')
    require(post.get('complete') is True and post.get('schema') == 'living-flora-native-execution-post/v1', 'bad post receipt')
    require(post['layout'] == layout_binding and post['native_qualification'] == ref(native), 'post/native binding mismatch')
    require(candidate['candidate_tree'] == post['candidate_tree'] == layout['candidate_tree'] == TREE and
            candidate['head_before_commit'] == post['head_before_commit'] == layout['head_before_commit'] == HEAD and
            candidate['base'] == layout['base'] == HEAD and candidate['branch'] == layout['branch'] == BRANCH, 'post source identity mismatch')
    require(layout['manual_root'] == post['manual_root'] == str(MANUAL) and
            layout['execution_root'] == post['execution_root'] == str(EXECUTION) and
            layout['publication_root'] == post['publication_root'] == str(EXECUTION/'site/4d'), 'post roots mismatch')
    bound(layout['helper']); bound(layout['verifier']); bound(post['helper'])
    before = document(layout['before']); after = document(post['after'])
    for label in ('manual', 'execution'):
        old = check_inventory(before[label]); new = check_inventory(after[label])
        require(old['git_entries'] == new['git_entries'], 'post Git entries changed')
        require(all(all(old['files'][n][k] == new['files'][n][k] for k in ('mode','oid','sha256','bytes'))
                    for n in old['files']), 'tracked source bytes/mode changed during Native')
    m, e = check_inventory(after['manual']), check_inventory(after['execution'])
    require(all(all(m['files'][n][k] == e['files'][n][k] for k in ('mode','oid','sha256','bytes'))
                for n in m['files']), 'post primary/execution source mismatch')
    q = json.loads(Path(native).read_text())
    require(q.get('complete') is True and q.get('complete_before_manual_commit') is True and
            q.get('unique_runtime_steps') == 1475 and q.get('jobs') == 4 and
            q.get('outer_cap_seconds_per_original_part') == 590 and q.get('source') == candidate and
            q.get('execution_root') == str(EXECUTION) and q.get('manual_root') == str(MANUAL) and
            q.get('execution_layout') == layout_binding and q.get('working_directory') == str(EXECUTION/'chicago/4d'), 'wrong/incomplete R7 Native')
    require(post['native_completed_utc'] == q['utc'] and layout['created_utc'] < q['utc'] < post['created_utc'], 'execution chronology mismatch')
    require(q['controller_sha256'] == digest(q['controller_file']), 'Native controller changed')
    for part in q['parts']:
        require(digest(part['log']) == part['log_sha256'], 'Native raw log changed')
        require(part.get('execution_root') == str(EXECUTION) and part.get('working_directory') == str(EXECUTION/'chicago/4d') and
                part.get('execution_layout') == layout_binding and part['source_tree'] == TREE and
                part['jobs'] == 4 and part['strict_real_readers'] is True and part['strict_base'] is True,
                'Native part execution provenance mismatch')
    require(post['assets_mount'] == layout['assets_mount'], 'asset mount changed during Native')
    require(post['runtime_inventory'] == layout['runtime_inventory'], 'private runtime changed')
    return {'complete': True, 'manual_root': str(MANUAL), 'execution_root': str(EXECUTION),
            'publication_root': str(EXECUTION/'site/4d'), 'head': HEAD, 'tree': TREE, 'base': HEAD,
            'branch': BRANCH, 'layout': layout_binding, 'post': post_binding,
            'native_qualification': ref(native), 'before': layout['before'], 'after': post['after'],
            'no_local_primary_native_claim': True, 'primary_layout_scope': 'manual-checkout-only'}
