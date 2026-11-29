"""Verify retained, actual canonical PR-lap edges; never run or dispatch a lap.

Importing is inert. verify() reads bounded local evidence and existing Git objects
only (lazy object fetching is disabled). It does not fetch, checkout, regenerate,
stage, commit, change refs, or claim a Native/CI/preflight pass. The caller must
separately verify the complete pre-manual Native and every fresh final-head gate.
"""
import datetime
import gzip
import hashlib
import io
import json
import os
import re
import subprocess
from pathlib import Path

SCHEMA = 'living-flora-canonical-refresh/v1'
REPOSITORY = 'kevinrhaas/chicago'
WORKFLOW = '.github/workflows/chicago-4d-pr-lap.yml'
SCRIPT = '.github/steward/pr-lap.sh'
LAP_SUBJECT = 'Lap onto dev: generated files regenerated, not merged'
LIB = 'chicago/4d/data/liberties.json'
LIBDOC = 'chicago/4d/docs/LIBERTIES.md'
COVERAGE = 'chicago/4d/docs/measurements/source_use_coverage.md'
CHECK = 'chicago/4d/tools/check.sh'

# Bytes inspected for this controlled handoff. A changed automation protocol is
# a new review, not an implicit widening based on a commit author or subject.
APPROVED_PROTOCOL = {
    WORKFLOW: 'a1afe2e882e3246c50e6674dc513b30f16ac4ab13b1665d6c2bd5d3be95802cc',
    SCRIPT: '82945dc7d6f3dc9205d10b59c16c8000017b11fff3fef596246cc328fd46f49d',
}
APPROVED_DRIVERS = {
    '.gitattributes': '67ec3b06e8039b16e5da1779b85b96d7f2484bc4ff0f9276abe759da4f02c7b0',
    'chicago/4d/tools/merge-queue.mjs': '15a6b4e0e35b086b7f5332a405fa078ee629749c204093876696a6837b1fb847',
    'chicago/4d/tools/merge-changelog.mjs': 'd7a7623b1508e0092c38e5a3e51efce8a5dd953fc8a61783310b10904c2204ca',
    'chicago/4d/tools/merge-generated.mjs': '6cd503d456066b6a3f6ca0db031c288ab8b62bbc66d22b9f7003ad23cd4c5d89',
    'chicago/4d/tools/merge-smoke-state.mjs': 'b3f64ee73538e081481afa970872376fd2c8ee22f30b59c05bdfdde743b1cb3b',
}
APPROVED_DERIVATION_PROTOCOL = {
    'chicago/4d/tools/rederive.mjs': 'dfae0ca2dd6c4c07e009355230f1f60bb148a40b7edaac44fe808a91685a40fa',
    'chicago/4d/tools/derived_manifest.json': '34dbbf5a0f59302283166b257496cc90af6c058a39ca5585613b5809bc51c29d',
    'chicago/4d/tools/merge_additions.py': 'ab440d0259ff5cca29ccfed7d69e40b053bb278d37971c9374440e43fd2d943d',
}
DERIVATION_REQUIRED = set(APPROVED_DERIVATION_PROTOCOL) | {
    'chicago/4d/tools/' + name for name in (
        'stamp-changelog.mjs', 'tickets.sh', 'ticket.mjs', 'compile_scene.py',
        'publish.sh', 'resolve_id_collisions.mjs', 'compile_liberties.py',
        'compile_source_use.py')
}
STOCK_FILES = tuple('chicago/4d/tools/' + name for name in (
    'still_frame_ceilings.json', 'memory_ceilings.json', 'measure_still_frame.mjs',
    'measure_memory.mjs', 'measure_walk_frames.mjs', 'check_upload_release.mjs'))


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _oid(value):
    assert isinstance(value, str) and re.fullmatch(r'[0-9a-f]{40}', value), value
    return value


def _path(value):
    p = Path(value)
    assert value and not p.is_absolute() and '..' not in p.parts and '.git' not in p.parts, value
    assert p.as_posix() == value and '\n' not in value and '\t' not in value, value
    return value


def _when(value):
    t = datetime.datetime.fromisoformat(value.replace('Z', '+00:00'))
    assert t.tzinfo is not None, value
    return t


def _plain(value):
    value = re.sub(r'\x1b\[[0-9;]*m', '', value)
    return re.sub(r'^\d{4}-\d\d-\d\dT[\d:.]+Z\s?', '', value, flags=re.M)


def declarations(body):
    return [m.group(0).strip() for line in body.decode().splitlines()
            if (m := re.match(r'^\s*(?:every_part\s+)?(?:step|selftest) .+$', line))]


def counts(body):
    rows = declarations(body)
    shared = sum(row.startswith('every_part ') for row in rows)
    assert rows and 0 < shared < len(rows)
    return {'runtime_steps': len(rows), 'every_part_steps': shared,
            'declared_steps': len(rows) - shared}


def verify(repo, work, certificate_path, manual_receipt, final_head=None):
    """Return checked actual edges, with independent manual/final gate counts.

    manual_receipt is the already-loaded actual commit-receipt dict. Its retained
    file is hash-bound by the certificate and must equal this argument. The full
    before-manual Native/raw-log verification remains the source loader's job.
    """
    repo, work = Path(repo).resolve(), Path(work).resolve()
    env = dict(os.environ)
    for name in ('GH_TOKEN', 'GITHUB_TOKEN', 'CHICAGO_TICKETS_DIR'):
        env.pop(name, None)
    env.update(GIT_NO_LAZY_FETCH='1', GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0')

    def git(*args):
        return subprocess.check_output(['git', '--no-optional-locks', *args], cwd=repo, env=env)

    def text(*args):
        return git(*args).decode().strip()

    def ancestor(a, b):
        assert subprocess.run(['git', '--no-optional-locks', 'merge-base', '--is-ancestor',
                               _oid(a), _oid(b)], cwd=repo, env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0, (a, b)

    def bound(binding):
        assert set(binding) == {'path', 'sha256'}, binding
        p = Path(binding['path'])
        p = (p if p.is_absolute() else work/p).resolve()
        assert p.is_relative_to(work) and p.is_file(), str(p)
        data = p.read_bytes()
        assert re.fullmatch(r'[0-9a-f]{64}', binding['sha256']) and _sha(data) == binding['sha256'], str(p)
        return data

    def read_binding(binding):
        return json.loads(bound(binding))

    def blob(ref, name, *, absent=False):
        _path(name)
        names = git('ls-tree', '-z', _oid(ref), '--', name).split(b'\0')
        names = [row for row in names if row]
        if not names:
            assert absent, (ref, name, 'missing blob')
            return None
        assert len(names) == 1
        info, path = names[0].split(b'\t', 1)
        mode, kind, oid = info.decode().split()
        assert path.decode() == name and kind == 'blob' and mode in ('100644', '100755'), (ref, name, info)
        return git('cat-file', 'blob', oid)

    def mode(ref, name):
        out = git('ls-tree', '-z', ref, '--', name)
        return out.split(b' ', 1)[0] if out else None

    def changed(a, b):
        return [p.decode() for p in git('diff', '--no-ext-diff', '--no-renames', '--name-only', '-z', a, b).split(b'\0') if p]

    def sources(mapping, ref, required, approved=None, retained=False):
        assert isinstance(mapping, dict) and set(mapping) >= set(required)
        result = {}
        for name, binding in mapping.items():
            _path(name)
            assert set(binding) in ({'ref', 'sha256'}, {'ref', 'sha256', 'retained'}), name
            assert binding['ref'] == ref
            data = blob(ref, name)
            assert re.fullmatch(r'[0-9a-f]{64}', binding['sha256']) and _sha(data) == binding['sha256'], name
            if approved and name in approved:
                assert binding['sha256'] == approved[name], ('Automation protocol changed: fresh review required', name)
            if retained:
                assert 'retained' in binding, name
            if 'retained' in binding:
                assert bound(binding['retained']) == data, name
            result[name] = {'ref': ref, 'sha256': binding['sha256']}
        return result

    cert_path = Path(certificate_path)
    cert_path = (cert_path if cert_path.is_absolute() else work/cert_path).resolve()
    assert cert_path.is_relative_to(work) and cert_path.is_file()
    certificate_bytes = cert_path.read_bytes()
    q = json.loads(certificate_bytes)
    assert q['schema'] == SCHEMA and q['repository'] == REPOSITORY
    assert isinstance(q['pr'], int) and not isinstance(q['pr'], bool) and q['pr'] > 0
    assert re.fullmatch(r'steward/[A-Za-z0-9_./-]+', q['branch']) and '..' not in q['branch'].split('/')
    assert read_binding(q['manual_commit_receipt']) == manual_receipt
    assert manual_receipt['complete'] is True
    manual_head = _oid(manual_receipt['head'])
    manual_tree = _oid(manual_receipt['tree'])
    manual_base = _oid(q['manual_base'])
    assert q['from_manual_head'] == manual_head
    assert manual_base == manual_receipt['parent']
    assert text('show', '-s', '--format=%P', manual_head).split() == [manual_base]
    assert text('rev-parse', manual_head+'^{tree}') == manual_tree
    native_binding = {'path': manual_receipt['native_qualification'],
                      'sha256': manual_receipt['native_qualification_sha256']}
    native = read_binding(native_binding)
    origin = native['source']
    assert native['complete'] is True and native['complete_before_manual_commit'] is True
    assert origin['candidate_tree'] == manual_tree and origin['head_before_commit'] == manual_base
    assert origin['base'] == manual_base and origin['branch'] == q['branch']
    assert origin['manual_commit_created'] is False
    manual_check = blob(manual_head, CHECK)
    manual_counts = counts(manual_check)
    assert native['original_check_sha256'] == _sha(manual_check)
    assert native['unique_runtime_steps'] == manual_counts['runtime_steps']
    assert origin['runtime_steps'] == manual_counts['runtime_steps']
    assert origin['every_part_steps'] == manual_counts['every_part_steps']
    assert _when(native['utc']) <= _when(manual_receipt['committed_at'])
    owned = q['owned_files']
    assert owned and len(owned) == len(set(owned)) and all(_path(p) for p in owned)
    assert set(owned) == set(origin['owned_files']) == set(changed(manual_base, manual_head)), 'Manual owned delta must be complete'

    def append_only(name, upstream, output):
        old, ours = blob(manual_base, name), blob(manual_head, name)
        assert ours.startswith(old) and len(ours) > len(old), ('Feature is not an append-only addition', name)
        addition = ours[len(old):].strip(b'\n')
        assert addition
        before, after = blob(upstream, name), blob(output, name)
        candidates = [b'\n' * n + addition for n in range(4)
                      if len(after) - len(before) == n + len(addition)]
        assert len(candidates) == 1
        add = candidates[0]
        assert after.count(add) == 1
        at = after.index(add)
        assert after[:at] + after[at+len(add):] == before, ('Append-only feature or upstream text changed', name)
        return {'path': name, 'method': 'exact own append-only block plus unchanged upstream bytes',
                'own_block_sha256': _sha(addition)}

    def liberties(upstream, output):
        def items(ref):
            doc = json.loads(blob(ref, LIB))
            rows = {row['id']: row for row in doc['liberties']}
            assert len(rows) == len(doc['liberties']) == doc['count']
            return doc, rows
        a, ai = items(manual_base); m, mi = items(manual_head)
        d, di = items(upstream); f, fi = items(output)
        assert all(mi.get(k) == value for k, value in ai.items()), 'Manual liberty delta rewrites old entries'
        own = {key: value for key, value in mi.items() if key not in ai}
        assert own and not (set(own) & set(di)), 'Own liberty IDs collided with current Dev'
        assert fi == {**di, **own} and f['count'] == d['count'] + len(own)
        for key in set(a) | set(m):
            if key not in ('count', 'liberties'):
                assert a.get(key) == m.get(key), key
        for key in set(d) | set(f):
            if key not in ('count', 'liberties'):
                assert d.get(key) == f.get(key), key
        doc_proof = append_only(LIBDOC, upstream, output)
        pattern = rb'^\| liberties \(structured citations\) \| (\d+) \| 0 \| 0 \|$'
        for before, after, old_count, new_count in (
                (manual_base, manual_head, a['count'], m['count']),
                (upstream, output, d['count'], f['count'])):
            source = blob(before, COVERAGE); target = blob(after, COVERAGE)
            rows = list(re.finditer(pattern, source, re.M))
            assert len(rows) == 1 and int(rows[0][1]) == old_count
            at = rows[0].span(1)
            assert target == source[:at[0]] + str(new_count).encode() + source[at[1]:], 'Unexpected source-use report delta'
        return {'own_liberty_ids': sorted(own), 'all_upstream_entries_preserved': True,
                'all_own_entries_preserved': True, 'count': f['count'], 'prose': doc_proof}

    def manifest_owners(ref):
        manifest = json.loads(blob(ref, 'chicago/4d/tools/derived_manifest.json'))
        result = {}
        for step in manifest['steps']:
            for name in step.get('resolves', []):
                _path(name)
                assert name not in result, ('Ambiguous derived owner', name)
                assert step.get('command') and step.get('verify'), name
                result[name] = {'command': step['command'], 'verify': step['verify']}
        return result

    def content(upstream, output, row):
        proofs = []
        special = {LIB, LIBDOC, COVERAGE}
        assert special <= set(owned), 'This focused liberty merge proof requires all three bound owner paths'
        liberty_proof = liberties(upstream, output)
        for name in owned:
            if name in special:
                continue
            original = blob(manual_base, name, absent=True)
            ours = blob(manual_head, name)
            theirs = blob(upstream, name, absent=True)
            final = blob(output, name, absent=True)
            assert mode(manual_head, name) == mode(output, name), ('Owned mode changed', name)
            if final == ours and (theirs == original or theirs == ours):
                proofs.append({'path': name, 'method': 'exact Native-qualified feature bytes', 'sha256': _sha(ours)})
            elif name.endswith('.md'):
                proofs.append(append_only(name, upstream, output))
            else:
                raise AssertionError(('Owned functional bytes or current Dev overlap need fresh review', name))
        owners = manifest_owners(output)
        extras = set(changed(upstream, output)) - set(owned)
        allowed = row.get('derived_deltas', [])
        equivalents = row.get('equivalent_containers', {})
        assert len(allowed) == len(set(allowed)) and not (set(allowed) & set(equivalents))
        assert extras == set(allowed) | set(equivalents), ('Unclassified non-feature canonical delta', sorted(extras))
        derived = []
        for name in allowed:
            _path(name)
            assert name in owners and mode(upstream, name) == mode(output, name), name
            data = blob(output, name)
            assert not re.search(rb'"hand_authored"\s*:\s*true', data), name
            owner = owners[name]
            assert ' '.join(owner['verify']) in blob(output, CHECK).decode(), ('Derived verifier missing from original gate', name)
            derived.append({'path': name, **owner, 'base_sha256': _sha(blob(upstream, name)), 'head_sha256': _sha(data)})
        logical = []
        for name, method in equivalents.items():
            _path(name)
            a, b = blob(upstream, name), blob(output, name)
            assert mode(upstream, name) == mode(output, name), name
            if method == 'gzip-bytes':
                assert name.endswith('.gz') and gzip.decompress(a) == gzip.decompress(b), name
            elif method == 'xlsx-cells':
                assert name.endswith('.xlsx'), name
                import openpyxl
                left = openpyxl.load_workbook(io.BytesIO(a), read_only=True, data_only=False)
                right = openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=False)
                try:
                    assert left.sheetnames == right.sheetnames, name
                    for sheet in left.sheetnames:
                        x, y = left[sheet], right[sheet]
                        assert (x.max_row, x.max_column, list(x.values)) == (y.max_row, y.max_column, list(y.values)), (name, sheet)
                finally:
                    left.close(); right.close()
            else:
                raise AssertionError(('Unknown container equivalence', name, method))
            logical.append({'path': name, 'method': method, 'base_sha256': _sha(a), 'head_sha256': _sha(b)})
        for name in STOCK_FILES:
            policy = blob(manual_base, name)
            assert all(blob(ref, name) == policy for ref in (manual_head, upstream, output)), ('Original stock tool or policy changed', name)
        return {'feature_changes_preserved': True, 'owned': proofs, 'liberties': liberty_proof,
                'derived_deltas': derived, 'equivalent_containers': logical,
                'original_stock_tools_and_limits_unchanged': True}

    assert q['links'] and isinstance(q['links'], list)
    current, previous_base, chain = manual_head, manual_base, []
    seen_runs = set()
    for row in q['links']:
        head, base, checkout = _oid(row['head']), _oid(row['base']), _oid(row['workflow_checkout'])
        assert row['from_head'] == current and head != current
        ancestor(previous_base, base); ancestor(checkout, base)
        run, job = read_binding(row['run_record']), read_binding(row['job_record'])
        assert run['repository']['full_name'] == REPOSITORY
        assert run['path'] == WORKFLOW and run['event'] == 'workflow_dispatch'
        assert run['head_branch'] == job['head_branch'] == 'dev'
        assert run['head_sha'] == job['head_sha'] == checkout
        assert run['id'] == job['run_id'] and job['name'] == 'lap'
        assert run['run_attempt'] == job['run_attempt'] and (run['id'], run['run_attempt']) not in seen_runs
        seen_runs.add((run['id'], run['run_attempt']))
        assert run['status'] == job['status'] == 'completed'
        assert run['conclusion'] == job['conclusion'] == 'success'
        assert job['html_url'].startswith('https://github.com/'+REPOSITORY+'/actions/runs/'+str(run['id'])+'/job/')
        steps = [s for s in job['steps'] if s['name'] == 'Lap every open PR']
        assert len(steps) == 1 and steps[0]['status'] == 'completed' and steps[0]['conclusion'] == 'success'
        step = steps[0]
        start, end = _when(step['started_at']), _when(step['completed_at'])
        assert _when(run['created_at']) <= _when(job['started_at']) <= start <= end <= _when(job['completed_at'])
        assert _when(manual_receipt['committed_at']) <= _when(run['created_at'])
        raw = bound(row['job_log']).decode(errors='strict')
        log = _plain(raw)
        assert re.findall(r'^\s*LAP_ONLY: (\d+)\s*$', log, re.M) == [str(q['pr'])]
        assert re.search(r'^.*Run bash \.github/steward/pr-lap\.sh\s*$', log, re.M)
        checkouts = re.findall(r'\[command\][^\n]*git log -1 --format=%H\n([0-9a-f]{40})\s*\n', log)
        assert checkouts == [checkout], ('Actual workflow checkout witness missing', checkouts)
        headers = re.findall(r'^=== PR #(\d+)  \(([^\n]+)\)\s*$', log, re.M)
        assert headers == [(str(q['pr']), q['branch'])], 'Scoped run touched another PR or missed ours'
        section = log.split(f"=== PR #{q['pr']}  ({q['branch']})", 1)[1].split('\nclaim markers:', 1)[0]
        pushed = re.findall(r'^\s*pushed ([0-9a-f]{7,40}) → ([0-9a-f]{7,40})\s*$', section, re.M)
        assert len(pushed) == 1 and current.startswith(pushed[0][0]) and head.startswith(pushed[0][1]), pushed
        for prefix, expected in zip(pushed[0], (current, head)):
            assert text('rev-parse', '--verify', prefix+'^{commit}') == expected, 'Ambiguous push prefix'
        assert not re.search(r'REAL CONFLICT|regeneration failed|rebuild itself failed|MERGE FAILED|NOT pushed|push rejected|produced no new commit', section)
        proto = sources(row['protocol_sources'], checkout, set(APPROVED_PROTOCOL), APPROVED_PROTOCOL, retained=True)
        drivers = sources(row['driver_sources'], base, set(APPROVED_DRIVERS), APPROVED_DRIVERS)
        derived_sources = sources(row['derivation_sources'], head, DERIVATION_REQUIRED, APPROVED_DERIVATION_PROTOCOL)
        for name in DERIVATION_REQUIRED:
            assert blob(head, name) == blob(base, name), ('Canonical recipe changed outside current Dev', name)
        parents = text('show', '-s', '--format=%P', head).split()
        merge = row.get('merge_head')
        if merge is None:
            assert parents == [current, base], parents
            assert text('show', '-s', '--format=%s', head) == LAP_SUBJECT
            commits = [head]
            topology = 'direct-regenerated-merge'
        else:
            merge = _oid(merge)
            assert text('show', '-s', '--format=%P', merge).split() == [current, base]
            if head == merge:
                assert parents == [current, base]
                commits = [merge]
                topology = 'clean-merge-no-further-derived-delta'
            else:
                assert parents == [merge], parents
                assert text('show', '-s', '--format=%s', head) == LAP_SUBJECT
                commits = [merge, head]
                topology = 'clean-merge-then-one-derived-commit'
        for commit in commits:
            second = int(text('show', '-s', '--format=%ct', commit))
            assert int(start.timestamp()) <= second <= int(end.timestamp()), ('Commit not created in actual canonical lap step', commit)
        assert text('rev-parse', head+'^{tree}') == _oid(row['tree'])
        assert blob(head, CHECK) == blob(base, CHECK), 'Final gate differs from actual current Dev gate'
        final_decl = declarations(blob(head, CHECK))
        iterator = iter(final_decl)
        assert all(any(old == item for item in iterator) for old in declarations(manual_check)), 'An original manual gate declaration was removed or changed'
        preservation = content(base, head, row)
        edge = {'from_head': current, 'head': head, 'tree': row['tree'], 'base': base,
                'workflow_checkout': checkout, 'run_id': run['id'], 'job_id': job['id'],
                'run_attempt': run['run_attempt'], 'topology': topology, 'commits': commits,
                'run_record': row['run_record'], 'job_record': row['job_record'], 'job_log': row['job_log'],
                'protocol_sources': proto, 'driver_sources': drivers, 'derivation_sources': derived_sources,
                'preservation': preservation, 'no_local_before_automation_commit_pass_claimed': True}
        chain.append(edge)
        current, previous_base = head, base
    assert final_head is None or current == _oid(final_head), 'Unexplained commit after the witnessed canonical push'
    assert q['head'] == current and q['tree'] == chain[-1]['tree'] and q['base'] == previous_base
    assert cert_path.read_bytes() == certificate_bytes, 'Certificate changed while being verified'
    return {'complete': True, 'schema': SCHEMA, 'head': current, 'tree': chain[-1]['tree'],
            'base': previous_base, 'manual_base': manual_base, 'pr': q['pr'], 'branch': q['branch'],
            'manual_head': manual_head, 'manual_tree': manual_tree, 'manual_counts': manual_counts,
            'final_counts': counts(blob(current, CHECK)), 'chain': chain,
            'certificate': {'path': str(cert_path), 'sha256': _sha(certificate_bytes)},
            'no_local_before_automation_commit_pass_claimed': True,
            'no_local_native_pass_for_automation_head': True,
            'release_qualification_claimed': False,
            'scope': 'Actual controlled canonical integration provenance and content preservation only; fresh complete final-head release gates are separate.'}
