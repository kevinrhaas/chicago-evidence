"""Prepare, guard, or execute one separately bounded real reported-shrub case.

Import is inert. No publisher, source/index/ref mutation, or browser without
--execute. Candidate staged trees are explicitly distinct from committed HEAD.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import signal
import struct
import subprocess
import time
from pathlib import Path

W = Path('/workspace/work')
R = W/'living-flora'
A = R/'chicago/4d'
H = W/'living-flora-reported-shrubs.mjs'
INTERFACE = W/'living-flora-reported-shrub-interface.json'
ENV = dict(os.environ)
for _key in ('GH_TOKEN', 'GITHUB_TOKEN', 'CHICAGO_TICKETS_DIR'):
    ENV.pop(_key, None)
ENV.update(GIT_NO_LAZY_FETCH='1', GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0')


def digest(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def ref(p):
    p = Path(p).resolve()
    return {'path': str(p), 'sha256': digest(p)}


def read_ref(row):
    p = Path(row['path']).resolve()
    assert digest(p) == row['sha256'], f'Input changed: {p}'
    return json.loads(p.read_text())


def git(*args):
    return subprocess.check_output(['git', '--no-optional-locks', *args], cwd=R, env=ENV)


def tree_blobs(tree, paths):
    assert all(not Path(p).is_absolute() and '..' not in Path(p).parts and '\n' not in p for p in paths)
    data = subprocess.check_output(['git', '--no-optional-locks', 'cat-file', '--batch'], cwd=R, env=ENV,
                                   input=''.join(f'{tree}:{p}\n' for p in paths).encode())
    result, at = {}, 0
    for p in paths:
        end = data.index(b'\n', at)
        header = data[at:end].split(); assert len(header) == 3 and header[1] == b'blob', p
        size = int(header[2]); at = end+1
        result[p] = data[at:at+size]; assert data[at+size:at+size+1] == b'\n'
        at += size+1
    assert at == len(data)
    return result


def inventory(root):
    # Reuse the independently reviewed byte/mode/path Merkle implementation.
    # Import is deferred; it does not invoke its publisher/snapshot main().
    from snapshot_living_flora_published import inventory as snapshot_inventory
    rows, _ = snapshot_inventory(root)
    return rows


def shared_sheet_refs(pub, site):
    data = pub.read_bytes()
    assert data[:4] == b'glTF' and struct.unpack_from('<I', data, 4)[0] == 2
    length, kind = struct.unpack_from('<II', data, 12)
    assert kind == 0x4e4f534a
    doc = json.loads(data[20:20+length])
    rows = []
    for buffer in doc.get('buffers', []):
        uri = buffer.get('uri')
        if uri is None:
            continue
        relative = Path(uri)
        assert not relative.is_absolute() and '..' not in relative.parts and relative.parts[0] == 'sheets'
        sheet = (pub.parent/relative).resolve()
        assert sheet.is_relative_to(site/'data/gltf/sheets') and sheet.stat().st_size == buffer['byteLength']
        rows.append(ref(sheet))
    return rows


def check_source(b):
    assert git('rev-parse', 'HEAD').decode().strip() == b['head']
    assert git('rev-parse', 'HEAD^{tree}').decode().strip() == b['committed_head_tree']
    subprocess.run(['git', '--no-optional-locks', 'diff', '--quiet'], cwd=R, env=ENV, check=True)
    subprocess.run(['git', '--no-optional-locks', 'diff', '--cached', '--quiet', b['source_tree']],
                   cwd=R, env=ENV, check=True)
    assert not git('ls-files', '--others', '--exclude-standard', 'chicago/4d').strip()
    if b['mode'] == 'FINAL':
        from living_flora_source import load, SOURCE
        source = load()
        assert source['head'] == b['head'] and source['tree'] == b['source_tree']
        assert ref(SOURCE) == b['source_proof']
    else:
        assert b['mode'] == 'CANDIDATE_DIAGNOSTIC'
        assert b['source_tree'] != b['committed_head_tree']
        publisher = read_ref(b['publisher_receipt'])
        assert publisher['complete'] is True and publisher['exit_code'] == 0
        assert publisher['publisher_quiescent'] is True
        assert publisher['head'] == b['head'] and publisher['tree'] == b['source_tree']
        assert digest(publisher['log_path']) == publisher['log_sha256']
    for row in b['input_refs']:
        assert ref(row['path']) == row
    site = Path(b['site']).resolve()
    assert str(site) == b['site'] and site.stat().st_dev == b['site_device']
    assert site.stat().st_ino == b['site_inode']
    assert (site/'data/prebuilt/index.json').is_file()
    blobs = tree_blobs(b['source_tree'], [row['source'] for row in b['bindings']])
    for row in b['bindings']:
        source = R/row['source']
        assert digest(source) == row['source_sha256']
        blob = blobs[row['source']]
        assert hashlib.sha256(blob).hexdigest() == row['source_sha256']
        if row.get('published'):
            pub = site/row['published']
            assert digest(pub) == row['published_sha256']
            if row['comparison'] == 'bytes':
                assert pub.read_bytes() == blob
            else:
                assert json.loads(pub.read_text()) == json.loads(blob)
    manifest = json.loads((A/'assets/manifest.web.json').read_text())['masters']
    for row in b['asset_bindings']:
        assert ref(row['master']['path']) == row['master']
        assert manifest[row['name']] == row['master']['sha256']
        assert ref(row['derivative']['path']) == row['derivative']
        assert Path(row['published']['path']) == site/'data/gltf'/row['name']
        assert ref(row['published']['path']) == row['published']
        if row['comparison'] == 'bytes':
            assert row['derivative']['sha256'] == row['published']['sha256']
        else:
            assert row['comparison'] == 'original shared-sheet checker equivalence'
        assert shared_sheet_refs(Path(row['published']['path']), site) == row['external_sheets']
    actual_entries = inventory(site)
    assert actual_entries == json.loads(Path(b['publication_inventory']['path']).read_text())
    assert ref(b['publication_inventory']['path']) == b['publication_inventory']
    actual_build = json.loads((site/'build.json').read_text())
    assert actual_build == b['actual_build']
    version = actual_build.get('version') or actual_build.get('sha')
    assert isinstance(version, str) and len(version) >= 7 and b['head'].startswith(version)
    if b['mode'] == 'FINAL':
        snap = read_ref(b['snapshot_receipt'])
        assert snap['complete'] is True and snap['head'] == b['head']
        assert snap['source_tree'] == b['source_tree'] and Path(snap['path']).resolve() == site
        assert snap['copy_is_independent_of_future_publishes'] is True
        assert snap['no_mutable_source_or_app_inodes_shared'] is True
        assert snap['source_proof_sha256'] == b['source_proof']['sha256']
        assert actual_entries == snap['entries']
        assert actual_entries['.']['sha256'] == snap['publication_merkle_sha256']
        for rel, sha in snap['published_sha256'].items():
            assert digest(site/rel) == sha == actual_entries[rel]['sha256']
    # The original publisher externalizes shared texture buffers. Its unchanged
    # read-only gate reconstructs every JSON/bufferView/meshopt/image comparison;
    # accepting arbitrary GLB differences or requiring raw byte identity is wrong.
    checker = A/'tools/share_glb_sheets.mjs'
    command = ['/workspace/work/node22/bin/node', str(checker), str(site), '--check']
    checked = subprocess.run(command, cwd=A, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert checked.returncode == 0, checked.stderr.decode(errors='replace')
    assert checked.stdout.startswith(b'shared sheets (data/gltf): ')
    stock_sheet_check = {'command': command, 'helper': ref(checker), 'exit_code': checked.returncode,
                         'stdout': checked.stdout.decode(), 'stderr': checked.stderr.decode(),
                         'stdout_sha256': hashlib.sha256(checked.stdout).hexdigest(),
                         'stderr_sha256': hashlib.sha256(checked.stderr).hexdigest(),
                         'original_read_only_check': True}
    for row in b['asset_bindings']:
        assert ref(row['derivative']['path']) == row['derivative'] and ref(row['published']['path']) == row['published']
        assert shared_sheet_refs(Path(row['published']['path']), site) == row['external_sheets']
    return {'head': b['head'], 'source_tree': b['source_tree'], 'mode': b['mode'],
            'camera_source_inputs_and_assets_verified': True,
            'published_geometry_original_sheet_check_passed': True, 'stock_sheet_check': stock_sheet_check,
            'source_and_publication_unchanged': True, 'checked_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check-binding')
    p.add_argument('--mode', choices=['CANDIDATE_DIAGNOSTIC', 'FINAL'])
    p.add_argument('--head'); p.add_argument('--tree'); p.add_argument('--site')
    p.add_argument('--out-root'); p.add_argument('--camera-plan')
    p.add_argument('--publisher-receipt'); p.add_argument('--snapshot-receipt')
    p.add_argument('--part', choices=['candidate-six', 'cunningham-full', 'cunningham-balanced',
                                    'cunningham-light', 'shape-controls'])
    p.add_argument('--execute', action='store_true')
    a = p.parse_args()
    if a.check_binding:
        assert not a.execute
        b = json.loads(Path(a.check_binding).read_text())
        print(json.dumps(check_source(b)))
        return
    assert a.mode and a.head and a.tree and a.site and a.out_root and a.camera_plan and a.part
    assert all(re.fullmatch('[0-9a-f]{40}', x) for x in (a.head, a.tree))
    assert (a.mode == 'CANDIDATE_DIAGNOSTIC') == (a.part == 'candidate-six')
    root = Path(a.out_root).resolve()
    expected = 'candidate' if a.mode == 'CANDIDATE_DIAGNOSTIC' else 'final'
    assert root.parent == Path('/tmp') and re.fullmatch(f'living-flora-reported-shrub-{expected}-[A-Za-z0-9_-]+', root.name)
    out = root/a.part
    command = ['/workspace/work/node22/bin/node', str(H), '--binding', str(out/'binding.json'), '--out', str(out)]
    if not a.execute:
        print(json.dumps({'browser_launched': False, 'mode': a.mode, 'head': a.head,
                          'source_tree': a.tree, 'part': a.part, 'command': command,
                          'original_child_cap_seconds': 590, 'requires_quiescent_publication': True}, indent=2))
        return
    assert not out.exists(), 'Use a fresh output root/part; prior outcomes are immutable'
    site = Path(a.site).resolve()
    assert (site/'data/prebuilt/index.json').is_file(), 'Do not review an interrupted publication'
    assert git('cat-file', '-t', a.tree).decode().strip() == 'tree'
    committed = git('rev-parse', 'HEAD^{tree}').decode().strip()
    proof = None
    if a.mode == 'FINAL':
        from living_flora_source import load, SOURCE
        source = load(); assert source['head'] == a.head and source['tree'] == a.tree
        proof = ref(SOURCE)
        assert a.snapshot_receipt and not a.publisher_receipt
    else:
        assert a.publisher_receipt and not a.snapshot_receipt
    plan_ref = ref(a.camera_plan); plan = read_ref(plan_ref)
    assert plan['schema'] == 'living-flora-reported-shrub-camera-plan/v1'
    interface_ref = ref(INTERFACE); protocol = read_ref(interface_ref)
    assert protocol['capture_helper'] == ref(H) and protocol['driver'] == ref(__file__)
    assert protocol['qualifier'] == ref(W/'qualify_living_flora_reported_shrubs.py')
    for target in protocol['reported_targets']:
        assert target['camera']['range_m'] == 2.5 and target['camera']['fov_deg'] == 74
    out.mkdir(parents=True)
    inv_path = out/'publication-inventory.json'
    inv_path.write_text(json.dumps(inventory(site), separators=(',', ':'))+'\n')
    bindings = []
    for pub in sorted((site/'walk/js').rglob('*.js')):
        rel = pub.relative_to(site/'walk/js').as_posix()
        if rel == 'changelog.js':
            continue
        src = A/'renderers/web/js'/rel
        bindings.append({'source': src.relative_to(R).as_posix(), 'published': pub.relative_to(site).as_posix(),
                         'source_sha256': digest(src), 'published_sha256': digest(pub), 'comparison': 'bytes'})
    json_rels = ['scenes/1904.json', 'front_yards/1904.json', 'street_trees/1904.json', 'street_grid/1904.json',
                 'sidecars/1904/marsh_house_1824_prairie.json', 'sidecars/1904/pullman_house_1729_prairie.json']
    for rel in json_rels:
        src, pub = A/'data'/rel, site/'data'/rel
        bindings.append({'source': src.relative_to(R).as_posix(), 'published': pub.relative_to(site).as_posix(),
                         'source_sha256': digest(src), 'published_sha256': digest(pub), 'comparison': 'parsed JSON'})
    for row in plan['source_inputs']:
        src = R/row['path']; assert digest(src) == row['sha256']
        if not any(r['source'] == row['path'] for r in bindings):
            bindings.append({'source': row['path'], 'source_sha256': row['sha256'], 'comparison': 'source-only'})
    smoke = A/'tools/smoke_renderer.mjs'
    bindings.append({'source': smoke.relative_to(R).as_posix(), 'source_sha256': digest(smoke), 'comparison': 'source-only'})
    sheet_checker = A/'tools/share_glb_sheets.mjs'
    bindings.append({'source': sheet_checker.relative_to(R).as_posix(), 'source_sha256': digest(sheet_checker), 'comparison': 'source-only'})
    camera_dependencies = [plan['static_geometry_proof'], plan['static_geometry_helper']]
    assets = []
    for row in plan['actual_asset_inputs']:
        master = Path(row['path']).resolve()
        assert master.parent == A/'assets/gltf' and digest(master) == row['sha256']
        master_ref = ref(master); camera_dependencies.append(master_ref)
        derivative, pub = ref(A/'assets/web'/master.name), ref(site/'data/gltf'/master.name)
        assets.append({'name': master.name, 'master': master_ref, 'derivative': derivative, 'published': pub,
                       'comparison': 'bytes' if derivative['sha256']==pub['sha256'] else 'original shared-sheet checker equivalence',
                       'external_sheets': shared_sheet_refs(Path(pub['path']), site)})
    for row in camera_dependencies: assert ref(row['path']) == row
    b = {'schema': 'living-flora-reported-shrub-source-binding/v1', 'mode': a.mode,
         'head': a.head, 'committed_head_tree': committed, 'source_tree': a.tree,
         'head_is_dirty_candidate': a.mode == 'CANDIDATE_DIAGNOSTIC', 'source_proof': proof,
         'diagnostic_only': a.mode != 'FINAL', 'native_pass_claimed_by_capture': False,
         'part': a.part, 'site': str(site), 'site_device': site.stat().st_dev, 'site_inode': site.stat().st_ino,
         'actual_build': json.loads((site/'build.json').read_text()), 'bindings': bindings,
         'asset_bindings': assets, 'camera_dependencies': camera_dependencies,
         'publication_inventory': ref(inv_path), 'camera_plan': plan_ref, 'interface': interface_ref,
         'input_refs': [plan_ref, interface_ref, ref(H), ref(__file__),
                        ref(W/'snapshot_living_flora_published.py'), ref(W/'living_flora_source.py'),
                        ref(W/'vegetation_exact_note_folds.py'), ref(sheet_checker), protocol['qualifier'], *camera_dependencies],
         'publisher_receipt': ref(a.publisher_receipt) if a.publisher_receipt else None,
         'snapshot_receipt': ref(a.snapshot_receipt) if a.snapshot_receipt else None}
    check_source(b)
    before = out/'source-guard-before.json'; before.write_text(json.dumps(check_source(b), indent=2)+'\n')
    binding_path = out/'binding.json'; binding_path.write_text(json.dumps(b, indent=2)+'\n')
    q = {'schema': 'living-flora-reported-shrub-invocation/v1', 'complete': False,
         'mode': a.mode, 'head': a.head, 'source_tree': a.tree, 'part': a.part,
         'binding': ref(binding_path), 'helper': ref(H), 'driver': ref(__file__),
         'command': command, 'cap_seconds': 590, 'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    receipt, log = out/'invocation.json', out/'run.log'
    receipt.write_text(json.dumps(q, indent=2)+'\n')
    child_env = dict(ENV)
    child_env.update(PATH='/workspace/work/node22/bin:'+ENV['PATH'], NODE_PATH='/workspace/work/node22/lib/node_modules',
                     PW_EXECUTABLE='/workspace/work/pw-browsers/chromium-1194/chrome-linux/chrome', PYTHONDONTWRITEBYTECODE='1')
    started, timed = time.monotonic(), False
    with log.open('xb') as f:
        child = subprocess.Popen(command, cwd=A, env=child_env, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        q['owned_child_pid'] = child.pid
        receipt.write_text(json.dumps(q, indent=2)+'\n')
        try:
            code = child.wait(timeout=590)
        except subprocess.TimeoutExpired:
            timed = True; os.killpg(child.pid, signal.SIGTERM)
            try:
                code = child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL); code = child.wait()
    guard_error = None
    try:
        after = out/'source-guard-after.json'; after.write_text(json.dumps(check_source(b), indent=2)+'\n')
    except Exception as e:
        guard_error = str(e)
    report_path = out/'report.json'
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    q.update(complete=True, exit_code=code, timed_out=timed, seconds=round(time.monotonic()-started, 3),
             passed=code == 0 and not timed and report.get('complete') is True and guard_error is None,
             log=ref(log), report=ref(report_path) if report_path.exists() else None,
             guard_before=ref(before), guard_after=ref(after) if guard_error is None else None,
             guard_error=guard_error, helper_unchanged=ref(H) == q['helper'], driver_unchanged=ref(__file__) == q['driver'],
             completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    q['passed'] = q['passed'] and q['helper_unchanged'] and q['driver_unchanged']
    receipt.write_text(json.dumps(q, indent=2)+'\n')
    print(json.dumps({'invocation': ref(receipt), 'passed': q['passed'], 'exit_code': code, 'timed_out': timed}), flush=True)
    raise SystemExit(0 if q['passed'] else 1)


if __name__ == '__main__':
    main()
