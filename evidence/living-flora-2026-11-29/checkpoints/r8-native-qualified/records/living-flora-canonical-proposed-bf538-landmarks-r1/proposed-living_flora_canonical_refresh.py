"""Verify retained, actual canonical PR-lap edges; never run or dispatch a lap.

Importing is inert. verify() reads bounded local evidence and existing Git objects
only (lazy object fetching is disabled). It does not fetch, checkout, regenerate,
stage, commit, change refs, or claim a Native/CI/preflight pass. The caller must
separately verify the complete pre-manual Native and every fresh final-head gate.
"""
import datetime
import difflib
import gzip
import hashlib
import io
import json
import os
import re
import shlex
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
    # Reviewed upstream e7e629: only two Tucker source-use resolves were added.
    'chicago/4d/tools/derived_manifest.json': '14c9c923989eca492a4c9fd4d77eb8a200c282b4e380113ef47426e1a0b9d7f1',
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
PIPELINE_FILES = (
    'chicago/4d/tools/check_harness.sh',
    'chicago/4d/tools/preflight.sh',
    '.github/workflows/chicago-4d-check.yml',
    '.github/workflows/chicago-4d-smoke.yml',
    '.github/workflows/chicago-4d-frame-time.yml',
    '.github/workflows/chicago-4d-moving-frames.yml',
)

# Proposed only: these exact bytes were reconstructed from the retained actual
# 79c...0e17 comparison and matched its Git blob OIDs. Original approvals above
# remain valid. A different future manifest/isolation file needs a new review.
REVIEWED_DEV_PROTOCOL = {
    'reviewed_commit': '0e17f3e92486da2655a6c6ffd26ecf9a2887a825',
    'manifest_path': 'chicago/4d/tools/derived_manifest.json',
    'manifest_sha256': 'e7b4e52400f7e97902a4ed0d52e6730dfe68b0051bf1f23ec9a790a221632daa',
    'isolation_path': 'chicago/4d/tools/step_isolation.json',
    'isolation_sha256': '1321756bdc01630adfba5f56a060682e3d6117e877530689cf5d7d13d91dadd0',
    'check_sha256_at_review': 'e690d48d44209ef558e2c2fab80997c43cb84f55bec71c448e5c503af42a83e9',
}

# Exact reviewed b149 fleet/source metadata only. All original approvals and
# the prior Kerfoot variant remain valid; other future bytes need fresh review.
REVIEWED_FLEET_PROTOCOL = {'reviewed_commit': 'b149e08dd8c1062a56f4fcf1e4f02940972fa1e9',
 'manifest_path': 'chicago/4d/tools/derived_manifest.json',
 'manifest_sha256': 'a6bde7b65511966cda303955c623e70580aaf1fea9cf175e49559d6b95b8dd07',
 'isolation_path': 'chicago/4d/tools/step_isolation.json',
 'isolation_sha256': 'b28724b1f3b2cf5d73bf6a8b84ab83836b46f03fac3de07894b9ad22d57aea39',
 'check_sha256_at_review': '0a770993584e3dee1a04ceadc1d92cfc87257fd512f010aaf175343216793d50',
 'source_pins': {'chicago/4d/tools/check.sh': '0a770993584e3dee1a04ceadc1d92cfc87257fd512f010aaf175343216793d50',
                 'chicago/4d/tools/smoke_budget.mjs': '9a4a6bb8b91f8762747988aa38c6b2e48067b0eb9a77cfe693a12d987dca58e1',
                 'chicago/4d/tools/compile_source_use.py': 'c95c6e7870bf35bc59b2b0d614fd56e1defaa7f46ab7a52e966a4102856b1edf'}}
# Exact upstream PR2533 data-only manifest extension. Inherit all reviewed b149
# gate/isolation/compiler/smoke pins, and require the actual four-line delta only.
REVIEWED_DOWNTOWN_PROTOCOL = {
    **REVIEWED_FLEET_PROTOCOL,
    'reviewed_commit': 'bf538fe4c2f1bf86c32f548f63866662bcb4d69d',
    'manifest_sha256': 'e95bed2f9bca35fb26a20347846dcc62db83748e4a4d3367f7056299a327eba9',
    'manifest_added_source_sidecars': ['chicago/4d/data/sidecars/1835/sources/andreas_1885_v2_davis_landmark_plates.json',
 'chicago/4d/data/sidecars/1835/sources/edwards_1871_merchants_insurance_advertisement.json',
 'chicago/4d/data/sidecars/1835/sources/harpers_weekly_1871_davis_birds_eye_view.json',
 'chicago/4d/data/sidecars/1835/sources/loc_whitefield_1863_michigan_terrace.json']
}
REVIEWED_DEV_PROTOCOLS = (REVIEWED_DEV_PROTOCOL, REVIEWED_FLEET_PROTOCOL, REVIEWED_DOWNTOWN_PROTOCOL)
# Exact full calls, including unchanged command bodies; only these two reviewed
# house-walk label expansions are normalised for the original-call survivor check.
_FLEET_CALL_LABEL_UPDATES = (('step "every worked 1904 house has a walk from the public walk to its door, through an opening, that the '
  'walker can follow (T-3206)" \\\n'
  '  python3 tools/check_house_walks.py --check',
  'step "every worked 1904 house has a walk from the public walk to its door, through an opening, that the '
  'walker can follow and that stands clear of the lawn (T-3206, T-3883)" \\\n'
  '  python3 tools/check_house_walks.py --check'),
 ('selftest "…and no walk, a fence with no gate on the walk, a walk short of the public walk, a footprint '
  'across it, a coping run across it and a stale PENDING entry are each refused" \\\n'
  '  python3 tools/check_house_walks.py --self-test',
  'selftest "…and no walk, a fence with no gate on the walk, a walk short of the public walk, a footprint '
  'across it, a coping run across it, ground through its flags and a stale PENDING entry are each refused" '
  '\\\n'
  '  python3 tools/check_house_walks.py --self-test'))

TREES_COMPOSITION = {
    'path': 'chicago/4d/renderers/web/js/trees.js',
    'manual_base': '79c238dca750617a1d262f6354346f6c4f2f165d',
    'manual_tree': '35c78d7230a5f4a8104a031c8c066ffefff879be',
    'reviewed_upstream_commit': '0e17f3e92486da2655a6c6ffd26ecf9a2887a825',
    'base_sha256': '63934989ebb2af96ed03ac2452a7acac3761f89818228325097c9629c581d4d4',
    'manual_sha256': '852f428369d7f1026bc5c88a06088fa59ca6ebeca8d64ef8418479b2c31c13b4',
    'upstream_sha256': 'bab5235df5f7c610136de4856a52722b3d74741bbbedf47d863c3cc95f3a20f7',
    # Static literal composition only; no H2, Hout or successful run is implied.
    'expected_output_sha256': '077749c4b3e5efb3fb61ad6f6442159f1ca99e9d3a71a4e655b42ca5a3600651',
}
_TREES_OWN_REPLACEMENTS = (
    (b"          berries: sp.july?.phenology === 'fruiting' ? sp.july?.inflorescence ?? null : null,\n",
     b"          // These are the record's hard green JULY grapes, not fruit asserted\n"
     b"          // for every seasonal view. Yard plants supply their own seasonal fruit.\n"
     b"          berries: sp.july?.phenology === 'fruiting' && sp.july?.inflorescence\n"
     b"            ? { ...sp.july.inflorescence, season: 'summer' } : null,\n"),
    (b"      : { ...rec, form: 'edge_shrub', bark: PW.bark[id] ?? rec.bark, bloom: rec.flower ?? null };\n",
     b"      : { ...rec, form: 'edge_shrub', bark: PW.bark[id] ?? rec.bark,\n"
     b"        bloom: rec.flower ? { ...rec.flower, season: 'summer' } : null };\n"),
)
_TREES_UPSTREAM_REPLACEMENTS = (
    (b"     * shared season uniforms' (season.js chiFoliage), installed on first use.\n"
     b"     */\n"
     b"    async setSeason(crown = {}, { foliage = null } = {}) {\n",
     b"     * shared season uniforms' (season.js chiFoliage), installed on first use.\n"
     b"     * T-3867: `checkpoint` is the yield this re-grow takes (main.js hands an\n"
     b"     * in-town Season the 40 ms one); without it, the one the layer was built with.\n"
     b"     */\n"
     b"    async setSeason(crown = {}, { foliage = null, checkpoint: grow = checkpoint } = {}) {\n"),
    (b"          const candidate = await grown.build({ ...grownMats, checkpoint, season: { ...crown } });\n",
     b"          const candidate = await grown.build({ ...grownMats, checkpoint: grow, season: { ...crown } });\n"),
)


def approved_source_matches(approved, name, sha256):
    return sha256 == approved[name] or (
        approved is APPROVED_DERIVATION_PROTOCOL
        and any(name == protocol['manifest_path'] and sha256 == protocol['manifest_sha256']
                for protocol in REVIEWED_DEV_PROTOCOLS))


def derivation_requirements(manifest_sha256):
    required = set(DERIVATION_REQUIRED)
    for protocol in REVIEWED_DEV_PROTOCOLS:
        if manifest_sha256 == protocol['manifest_sha256']:
            required.add(protocol['isolation_path'])
            required.update(protocol.get('source_pins', {}))
    return required


# Root-reviewed actual PR2490 listener disposal, after the sole R5 manual commit.
# This is one exact file/input combination, not a general functional merge rule.
FLORA_COMPOSITION = {
    'path': 'chicago/4d/renderers/web/js/flora.js',
    'manual_base': '8b2ca2a1bfc62a9831109308c7059a55b67b1a9a',
    'manual_head': '0a6f076ef01b487b9bae9fd4b894f75b4f8a4892',
    'reviewed_upstream_commit': 'dbdd564ced27578a76fb7807de2d8a19fcf521ca',
    'base_sha256': 'bf8bb7e348905b7e162f620b6083813b72081da8d74d7a3dc5fda7f5deeb5c96',
    'manual_sha256': '5611ff3b4562e9e50581a4f3492f576872e876106971c4d6b9f85b7d6ea5a69d',
    'upstream_sha256': 'd5f1f88f3ad97c770cf2b200f3f3e45b211ed10c21b2201b5d799f547f7255bb',
    'merged_sha256': 'a569eedba33c4b56ebce7a304a8661e7db93e4d2a454e565df6626052138d055',
    'reviewed_patch_sha256': 'b2acbb65e239594e23f3acaf060e4569913bb2f047e77df96e7ddf9e2835b94d',
}
_FLORA_UPSTREAM_BEFORE = b'  onDaylight(() => { sunFound = false; });\n'
_FLORA_UPSTREAM_AFTER = (
    b"  // Let go of on dispose (Bill's PC, 2026-11-29): the listener held this whole planting, its\n"
    b'  // meshes and their arrays, after a detail change replaced it, ~150 MB more per change in\n'
    b'  // 1835 and 1812 that no collection could free.\n'
    b'  disposables.push({ dispose: onDaylight(() => { sunFound = false; }) });\n')
_FLORA_OWN_REPLACEMENTS = (
    (b"import { GUST_GLSL, uGustClock } from './wind-gust.js';\n",
     b"import { GUST_GLSL, WIND_SCENE, uGustClock } from './wind-gust.js';\n"),
    (b'    uChiWind: { value: new THREE.Vector2(0.82, 0.57) },\n',
     b'    uChiWind: { value: new THREE.Vector2(WIND_SCENE[0], WIND_SCENE[2]) },\n'),
)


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


def _declaration_parts(body):
    """Read complete call source, including continuations and quoted newlines.

    This is a reader, never shell evaluation. Exact full call bytes are retained
    for preservation; matching a label alone cannot preserve its assertions.
    """
    lines = body.decode().splitlines(keepends=True)
    calls, controls, i = [], [], 0
    while i < len(lines):
        line = lines[i]
        if not re.match(r'^\s*(?:every_part\s+)?(?:step|selftest) ', line):
            if line.strip() and not line.lstrip().startswith('#'):
                controls.append(line)
            i += 1
            continue
        call = line
        while True:
            last = call.rstrip('\r\n')
            continued = (len(last) - len(last.rstrip('\\'))) % 2 == 1
            try:
                tokens = shlex.split(call, comments=False, posix=True)
                complete = not continued
            except ValueError as error:
                assert str(error) in ('No closing quotation', 'No escaped character'), str(error)
                complete = False
            if complete:
                assert tokens and tokens[0] in ('step', 'selftest', 'every_part')
                calls.append(call.strip())
                break
            i += 1
            assert i < len(lines), 'Unterminated original gate declaration'
            call += lines[i]
        i += 1
    return calls, ''.join(controls)


def declarations(body):
    return _declaration_parts(body)[0]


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
        assert isinstance(binding, dict) and set(binding) >= {'path', 'sha256'}, binding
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
                assert approved_source_matches(approved, name, binding['sha256']), ('Automation protocol changed: fresh review required', name)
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

    def status_prepend(upstream, output):
        name = 'chicago/4d/docs/STATUS.md'
        old, ours = blob(manual_base, name), blob(manual_head, name)
        assert old and ours.endswith(old) and len(ours) > len(old)
        prefix = ours[:-len(old)]
        before, after = blob(upstream, name), blob(output, name)
        assert after.count(prefix) == 1
        at = after.index(prefix)
        assert after[:at] + after[at+len(prefix):] == before, 'Exact own STATUS prefix or upstream STATUS bytes changed'
        return {'path': name, 'method': 'exact own STATUS prepend plus unchanged upstream bytes',
                'own_block_sha256': _sha(prefix)}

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
                assert len(step.get('command', [])) >= 2, name
                # Older valid entries omit verify. The canonical protocol checks
                # that their actual tool is present with --check in check.sh.
                verify_command = step.get('verify', step['command'][:2] + ['--check'])
                result[name] = {'command': step['command'], 'verify': verify_command}
        return result

    def reviewed_flora_composition(upstream, output):
        approved = FLORA_COMPOSITION
        name = approved['path']
        assert manual_base == approved['manual_base'] and manual_head == approved['manual_head']
        ancestor(approved['reviewed_upstream_commit'], upstream)
        refs = (manual_base, manual_head, upstream, output)
        bodies = [blob(ref, name) for ref in refs]
        assert [mode(ref, name) for ref in refs] == [b'100644'] * 4
        original, ours, theirs, final = bodies
        assert [_sha(data) for data in bodies] == [approved[key] for key in (
            'base_sha256', 'manual_sha256', 'upstream_sha256', 'merged_sha256')], 'Unreviewed flora composition inputs or result'
        patch = ''.join(difflib.unified_diff(original.decode().splitlines(True),
            theirs.decode().splitlines(True), fromfile='ef5f9cf:'+name,
            tofile='dbdd564:'+name)).encode()
        assert _sha(patch) == approved['reviewed_patch_sha256'], 'Actual upstream flora patch differs from the reviewed exact disposal fix'
        assert original.count(_FLORA_UPSTREAM_BEFORE) == ours.count(_FLORA_UPSTREAM_BEFORE) == 1
        assert theirs == original.replace(_FLORA_UPSTREAM_BEFORE, _FLORA_UPSTREAM_AFTER)
        own_from_base, own_from_upstream = original, theirs
        for before, after in _FLORA_OWN_REPLACEMENTS:
            assert own_from_base.count(before) == own_from_upstream.count(before) == 1
            own_from_base = own_from_base.replace(before, after)
            own_from_upstream = own_from_upstream.replace(before, after)
        assert own_from_base == ours
        assert ours.replace(_FLORA_UPSTREAM_BEFORE, _FLORA_UPSTREAM_AFTER) == own_from_upstream == final
        # --object-id reads the existing three blobs; --stdout prevents creation
        # of a result object/file. No app/index/ref/worktree or Git object write.
        blob_ids = [text('rev-parse', ref+':'+name) for ref in (manual_head, manual_base, upstream)]
        command = ['git', '--no-optional-locks', 'merge-file', '--object-id', '--stdout', *blob_ids]
        merged = subprocess.run(command, cwd=repo, env=env, capture_output=True)
        assert merged.returncode == 0, ('Reviewed standard three-way did not merge cleanly', merged.returncode, merged.stderr.decode(errors='replace'))
        assert merged.stdout == final == own_from_upstream, 'Actual Hout is not the exact clean standard three-way reproduction'
        return {'path': name, 'method': 'reviewed exact flora daylight-disposal clean standard three-way',
                'manual_base': manual_base, 'manual_head': manual_head, 'actual_upstream': upstream,
                'reviewed_upstream_commit': approved['reviewed_upstream_commit'],
                'base_sha256': approved['base_sha256'], 'manual_sha256': approved['manual_sha256'],
                'upstream_sha256': approved['upstream_sha256'], 'sha256': approved['merged_sha256'],
                'reviewed_upstream_patch_sha256': approved['reviewed_patch_sha256'],
                'git_command': command, 'git_exit_code': merged.returncode,
                'git_version': text('--version'), 'three_way_stdout_sha256': _sha(merged.stdout),
                'both_complete_inputs_preserved_by_commuting_exact_changes': True}

    def reviewed_trees_composition(upstream, output):
        approved = TREES_COMPOSITION
        name = approved['path']
        assert manual_base == approved['manual_base'] and manual_tree == approved['manual_tree']
        ancestor(approved['reviewed_upstream_commit'], upstream)
        refs = (manual_base, manual_head, upstream, output)
        bodies = [blob(ref, name) for ref in refs]
        assert [mode(ref, name) for ref in refs] == [b'100644'] * 4
        original, ours, theirs, final = bodies
        assert [_sha(data) for data in bodies] == [approved[key] for key in (
            'base_sha256', 'manual_sha256', 'upstream_sha256', 'expected_output_sha256')], 'Unreviewed trees composition inputs or actual output'

        def replace_once(body, changes):
            for before, after in changes:
                assert body.count(before) == 1
                body = body.replace(before, after)
            return body

        assert replace_once(original, _TREES_OWN_REPLACEMENTS) == ours
        assert replace_once(original, _TREES_UPSTREAM_REPLACEMENTS) == theirs
        assert replace_once(ours, _TREES_UPSTREAM_REPLACEMENTS) == replace_once(theirs, _TREES_OWN_REPLACEMENTS) == final
        blob_ids = [text('rev-parse', ref+':'+name) for ref in (manual_head, manual_base, upstream)]
        command = ['git', '--no-optional-locks', 'merge-file', '--object-id', '--stdout', *blob_ids]
        merged = subprocess.run(command, cwd=repo, env=env, capture_output=True)
        assert merged.returncode == 0, ('Reviewed trees standard three-way did not merge cleanly', merged.returncode, merged.stderr.decode(errors='replace'))
        assert merged.stdout == final, 'Actual Hout differs from clean standard trees three-way'
        return {'path': name, 'method': 'reviewed exact own summer metadata and Dev checkpoint callback composition',
                'manual_base': manual_base, 'manual_head': manual_head, 'manual_tree': manual_tree,
                'actual_upstream': upstream, 'reviewed_upstream_commit': approved['reviewed_upstream_commit'],
                'base_sha256': approved['base_sha256'], 'manual_sha256': approved['manual_sha256'],
                'upstream_sha256': approved['upstream_sha256'], 'sha256': _sha(final),
                'git_command': command, 'git_exit_code': merged.returncode, 'git_version': text('--version'),
                'three_way_stdout_sha256': _sha(merged.stdout),
                'both_complete_inputs_preserved_by_commuting_exact_changes': True}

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
            elif name == FLORA_COMPOSITION['path']:
                proofs.append(reviewed_flora_composition(upstream, output))
            elif name == TREES_COMPOSITION['path']:
                proofs.append(reviewed_trees_composition(upstream, output))
            elif name == 'chicago/4d/docs/STATUS.md' and original and ours.endswith(original):
                proofs.append(status_prepend(upstream, output))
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
        pipeline = []
        for name in PIPELINE_FILES:
            original = blob(manual_base, name)
            assert all(blob(ref, name) == original for ref in (manual_head, upstream, output)), ('Original pipeline caps, partition or invocation changed: fresh review required', name)
            pipeline.append({'path': name, 'unchanged_sha256': _sha(original)})
        return {'feature_changes_preserved': True, 'owned': proofs, 'liberties': liberty_proof,
                'derived_deltas': derived, 'equivalent_containers': logical,
                'unchanged_pipeline_files': pipeline,
                'original_stock_tools_and_limits_unchanged': True}

    def handoff(binding, current, head, run, job, job_log_binding):
        control = read_binding(binding)
        assert control['schema'] == 'living-flora-canonical-handoff/v1'
        assert control['repository'] == REPOSITORY and control['pr'] == q['pr'] and control['branch'] == q['branch']
        assert control['from_head'] == current and control['from_tree'] == text('rev-parse', current+'^{tree}')
        assert control['manual_head'] == manual_head and control['manual_tree'] == manual_tree
        assert control['workflow'] == Path(WORKFLOW).name
        assert control['dispatch_body'] == {'ref': 'dev', 'inputs': {'only': str(q['pr'])}}
        assert control['post_attempted'] is True and control['own_marker_released'] is True
        assert control['actual_run_reconciled'] is True
        assert control['run_scope_proven'] is True
        assert control.get('accepted') is True or control.get('accepted_observed_by_scoped_run') is True
        assert control['run_id'] == run['id'] and control['run_attempt'] == run['run_attempt']
        assert control['workflow_checkout'] == run['head_sha'] and run['id'] not in control['before_run_ids']
        # REST run instants are whole seconds; the local intent retains fractions.
        assert int(_when(control['post_attempt_utc']).timestamp()) <= int(_when(run['created_at']).timestamp())
        assert control['control_complete'] is True and control['outcome'] == 'head_changed_reclaimed'
        assert control['canonical_refresh_claimed'] is False
        assert control['observed_new_head'] == control['reclaimed_head'] == head
        assert control['draft_restored_after_push'] is True
        lap_ref = f"refs/heads/lap/pr-{q['pr']}"
        assert control['lap_ref'] == lap_ref
        old_marker = _oid(control['old_lap_oid'])
        new = control['new_owned_lap']
        assert new['ref'] == lap_ref and _oid(new['oid']) != old_marker and new['status'] == 'held'
        marker_message = text('show', '-s', '--format=%B', new['oid'])
        marker_lines = marker_message.strip().split('\n')
        assert marker_lines[0].startswith(f"lap PR #{q['pr']} — {control['owner']} ")
        display = ' | '.join(line for line in marker_lines if not line.startswith('nonce: '))
        assert display.split(' — ')[-1] == new['holder'], 'Actual own marker holder differs from retained status'
        records = control['records']
        assert records and len({r['path'] for r in records}) == len(records)
        for record in records:
            bound(record)
        guard = control['last_guard']
        old_pr = read_binding(guard['pr'])
        assert old_pr['number'] == q['pr'] and old_pr['head']['sha'] == current
        assert old_pr['state'] == 'open' and old_pr['draft'] is False and old_pr['merged'] is False
        assert old_pr['mergeable'] is False and old_pr['mergeable_state'] == 'dirty'
        assert old_pr['auto_merge'] is None and not any(r['name'] == 'hold' for r in old_pr['labels'])
        old_refs = dict(line.split()[::-1] for line in bound(guard['refs']).decode().splitlines())
        assert old_refs[lap_ref] == old_marker
        assert old_refs['refs/heads/'+q['branch']] == old_refs[f"refs/pull/{q['pr']}/head"] == current
        assert guard['lease']['ref'] == lap_ref and guard['lease']['oid'] == old_marker
        assert guard['lease']['status'] == 'held'
        old_message = text('show', '-s', '--format=%B', old_marker)
        old_display = ' | '.join(line for line in old_message.strip().split('\n') if not line.startswith('nonce: '))
        assert old_display.split(' — ')[-1] == guard['lease']['holder']
        releases = [r for r in records if r['label'] == 'own-lap-exact-cas-release']
        assert len(releases) == 1 and releases[0]['exit_code'] == 0
        assert releases[0]['command'] == ['git', 'push', '--porcelain',
            '--force-with-lease='+lap_ref+':'+old_marker, 'origin', ':'+lap_ref]
        takes = [r for r in records if r['label'] == 'new-own-lap-take']
        assert len(takes) == 1 and takes[0]['exit_code'] == 0
        assert takes[0]['command'] == ['node', 'tools/ticket.mjs', 'lap', str(q['pr']), '--by', control['owner']]
        after_release = [r for r in records if r['label'] == 'after-release-refs']
        assert len(after_release) == 1
        refs = dict(line.split()[::-1] for line in bound(after_release[0]).decode().splitlines())
        assert lap_ref not in refs and refs['refs/heads/'+q['branch']] == current
        protected = [r for r in records if r['label'] == 'after-acquire-pr']
        assert len(protected) == 1
        actual = read_binding(protected[0])
        assert actual['number'] == q['pr'] and actual['head']['sha'] == head
        assert actual['draft'] is True and actual['state'] == 'open' and actual['merged'] is False
        retained_job = control['job_logs'][str(job['id'])]
        assert read_binding(retained_job['job_record']) == job
        assert bound(retained_job['job_log']) == bound(job_log_binding)
        return {'path': binding['path'], 'sha256': binding['sha256'],
                'old_owned_lap_oid': old_marker, 'new_owned_lap_oid': new['oid'],
                'actual_old_head_was_dirty': True, 'actual_new_head_drafted_and_owned': True}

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
        assert int(_when(manual_receipt['committed_at']).timestamp()) <= int(_when(run['created_at']).timestamp())
        controlled_handoff = handoff(row['handoff_record'], current, head, run, job, row['job_log'])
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
        manifest_sha = _sha(blob(head, REVIEWED_DEV_PROTOCOL['manifest_path']))
        required_derivation = derivation_requirements(manifest_sha)
        derived_sources = sources(row['derivation_sources'], head, required_derivation, APPROVED_DERIVATION_PROTOCOL)
        reviewed_derivation = None
        reviewed_protocol = next((protocol for protocol in REVIEWED_DEV_PROTOCOLS
                                  if manifest_sha == protocol['manifest_sha256']), None)
        if reviewed_protocol is not None:
            ancestor(reviewed_protocol['reviewed_commit'], base)
            isolation = reviewed_protocol['isolation_path']
            assert derived_sources[isolation]['sha256'] == reviewed_protocol['isolation_sha256'], 'Changed step isolation needs fresh review'
            for name, expected_sha in reviewed_protocol.get('source_pins', {}).items():
                assert derived_sources[name]['sha256'] == expected_sha, ('Changed reviewed gate/budget/source input needs fresh review', name)
            reviewed_derivation = {**reviewed_protocol, 'actual_integration_base': base,
                                  'actual_manifest_sha256': manifest_sha,
                                  'actual_isolation_sha256': derived_sources[isolation]['sha256']}
            if reviewed_protocol is REVIEWED_DOWNTOWN_PROTOCOL:
                normalized_manifest = blob(head, reviewed_protocol['manifest_path'])
                for name in REVIEWED_DOWNTOWN_PROTOCOL['manifest_added_source_sidecars']:
                    line = ('        "' + name + '",\n').encode()
                    assert normalized_manifest.count(line) == 1
                    normalized_manifest = normalized_manifest.replace(line, b'', 1)
                normalized_sha = _sha(normalized_manifest)
                assert normalized_sha == REVIEWED_FLEET_PROTOCOL['manifest_sha256'], 'Upstream manifest changed beyond four reviewed source outputs'
                reviewed_derivation['manifest_exact_normalized_to_sha256'] = normalized_sha
        for name in required_derivation:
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
        final_decl, final_control = _declaration_parts(blob(head, CHECK))
        manual_decl, manual_control = _declaration_parts(manual_check)
        assert final_control == manual_control, 'Original gate harness/control source changed: fresh review required'
        preserved_decl = list(final_decl)
        reviewed_label_updates = []
        if reviewed_protocol is REVIEWED_FLEET_PROTOCOL or reviewed_protocol is REVIEWED_DOWNTOWN_PROTOCOL:
            assert _sha(blob(head, CHECK)) == REVIEWED_FLEET_PROTOCOL['check_sha256_at_review']
            for original_call, reviewed_call in _FLEET_CALL_LABEL_UPDATES:
                assert preserved_decl.count(reviewed_call) == 1 and original_call not in preserved_decl
                preserved_decl[preserved_decl.index(reviewed_call)] = original_call
                reviewed_label_updates.append({'original_full_call_sha256': _sha(original_call.encode()),
                                               'reviewed_full_call_sha256': _sha(reviewed_call.encode())})
        iterator = iter(preserved_decl)
        assert all(any(old == item for item in iterator) for old in manual_decl), 'An original full manual gate call was removed or changed'
        preservation = content(base, head, row)
        edge = {'from_head': current, 'head': head, 'tree': row['tree'], 'base': base,
                'workflow_checkout': checkout, 'run_id': run['id'], 'job_id': job['id'],
                'run_attempt': run['run_attempt'], 'topology': topology, 'commits': commits,
                'run_record': row['run_record'], 'job_record': row['job_record'], 'job_log': row['job_log'],
                'controlled_handoff': controlled_handoff,
                'protocol_sources': proto, 'driver_sources': drivers, 'derivation_sources': derived_sources,
                'reviewed_derivation_protocol_addition': reviewed_derivation,
                'reviewed_full_call_label_updates': reviewed_label_updates,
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
