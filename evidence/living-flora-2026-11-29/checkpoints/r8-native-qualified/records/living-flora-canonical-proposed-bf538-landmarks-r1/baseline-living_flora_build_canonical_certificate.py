"""Build a canonical certificate from actual retained control and Git witnesses.

Importing is inert. A later explicit build()/CLI call reads existing Git objects
with lazy fetching disabled and writes only a fresh external artifact directory.
It never fetches, dispatches, checks out, stages, commits, regenerates, or changes
application/evidence-repository files or refs. Unknown deltas produce a pending
plan; only the separate pure verifier can authorize a successful certificate.
"""
import argparse
import datetime
import gzip
import hashlib
import io
import json
import os
import re
import subprocess
from pathlib import Path

CONFIG_SCHEMA = 'living-flora-canonical-certificate-build/v1'
PLAN_SCHEMA = 'living-flora-canonical-certificate-build-plan/v1'


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def build(config_path, *, work='/workspace/work', repo='/workspace/work/living-flora'):
    """Return a new qualified certificate binding, or a concrete pending plan."""
    from living_flora_canonical_refresh import (
        APPROVED_PROTOCOL, APPROVED_DRIVERS, APPROVED_DERIVATION_PROTOCOL,
        DERIVATION_REQUIRED, SCHEMA, REPOSITORY, WORKFLOW, SCRIPT, LAP_SUBJECT,
        LIB, LIBDOC, COVERAGE, CHECK, FLORA_COMPOSITION, TREES_COMPOSITION,
        REVIEWED_DEV_PROTOCOL, approved_source_matches, derivation_requirements, counts, verify)

    work, repo = Path(work).resolve(), Path(repo).resolve()
    env = dict(os.environ)
    for name in ('GH_TOKEN', 'GITHUB_TOKEN', 'CHICAGO_TICKETS_DIR'):
        env.pop(name, None)
    env.update(GIT_NO_LAZY_FETCH='1', GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0')

    def local(name):
        path = Path(name)
        path = (path if path.is_absolute() else work/path).resolve()
        assert path.is_relative_to(work) and path.is_file(), str(path)
        return path

    def bound(binding):
        assert isinstance(binding, dict) and set(binding) >= {'path', 'sha256'}
        path = local(binding['path'])
        data = path.read_bytes()
        assert re.fullmatch(r'[0-9a-f]{64}', binding['sha256']) and _sha(data) == binding['sha256'], str(path)
        return data

    def binding(path):
        path = local(path)
        return {'path': str(path), 'sha256': _sha(path.read_bytes())}

    def git(*args):
        return subprocess.check_output(['git', '--no-optional-locks', *args], cwd=repo, env=env)

    def text(*args):
        return git(*args).decode().strip()

    def oid(value):
        assert isinstance(value, str) and re.fullmatch(r'[0-9a-f]{40}', value), value
        return value

    def relative(name):
        p = Path(name)
        assert name and not p.is_absolute() and '..' not in p.parts and '.git' not in p.parts
        assert p.as_posix() == name and '\n' not in name and '\t' not in name
        return name

    def entry(ref, name):
        relative(name)
        result = [row for row in git('ls-tree', '-z', oid(ref), '--', name).split(b'\0') if row]
        if not result:
            return None
        assert len(result) == 1
        info, actual = result[0].split(b'\t', 1)
        mode, kind, object_id = info.decode().split()
        assert actual.decode() == name and kind == 'blob' and mode in ('100644', '100755'), (ref, name)
        data = git('cat-file', 'blob', object_id)
        return {'mode': mode, 'oid': object_id, 'sha256': _sha(data), 'bytes': len(data), 'data': data}

    def blob(ref, name):
        result = entry(ref, name)
        assert result is not None, ('Required existing Git blob missing', ref, name)
        return result['data']

    def changed(a, b):
        return [name.decode() for name in git('diff', '--no-ext-diff', '--no-renames',
            '--name-only', '-z', a, b).split(b'\0') if name]

    config_file = local(config_path)
    config_bytes = config_file.read_bytes()
    config = json.loads(config_bytes)
    assert config['schema'] == CONFIG_SCHEMA
    for name in ('source_pin', 'manual_commit_receipt', 'control_snapshot'):
        bound(config[name])
    if config.get('prior_certificate'):
        bound(config['prior_certificate'])
    folder = Path(config['artifact_dir'])
    folder = (folder if folder.is_absolute() else work/folder).resolve()
    assert folder.parent == work and re.fullmatch(r'living-flora-canonical-certificate-[A-Za-z0-9._-]+', folder.name)
    assert not folder.exists() and not folder.is_symlink(), 'A new artifact directory is required; retain every previous attempt'
    folder.mkdir(exist_ok=False)

    def write(name, data):
        relative(name)
        path = folder/name
        assert path.resolve().is_relative_to(folder)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(data)
        return {'path': str(path), 'sha256': _sha(data)}

    def write_json(name, value):
        return write(name, (json.dumps(value, indent=2)+'\n').encode())

    plan = {
        'schema': PLAN_SCHEMA, 'complete': False, 'pending_review': True,
        'config': write('inputs/build-config.json', config_bytes),
        'inputs': {key: write('inputs/'+key+'.json', bound(config[key]))
                   for key in ('source_pin', 'manual_commit_receipt', 'control_snapshot')},
        'artifact_dir': str(folder), 'issues': [], 'owned_paths': [], 'extra_paths': [],
        'builder_helper': binding(__file__),
        'release_qualification_claimed': False, 'full_local_native_on_automation_head_claimed': False,
        'scope': 'Actual canonical source certificate construction only; final-head release gates remain separate.'}
    if config.get('prior_certificate'):
        plan['inputs']['prior_certificate'] = write('inputs/prior_certificate.json', bound(config['prior_certificate']))

    def issue(code, **facts):
        plan['issues'].append({'code': code, **facts})

    diff_number = 0

    def focused_diff(a, b, name, label):
        nonlocal diff_number
        diff_number += 1
        return write(f'review/{label}-{diff_number:03d}.patch',
            git('diff', '--no-ext-diff', '--binary', '--no-renames', '--unified=3', a, b, '--', name))

    try:
        pin = json.loads(bound(config['source_pin']))
        manual = json.loads(bound(config['manual_commit_receipt']))
        control = json.loads(bound(config['control_snapshot']))
        assert control['schema'] == 'living-flora-canonical-handoff/v1'
        assert control['repository'] == REPOSITORY
        assert control['control_complete'] is True and control['outcome'] == 'head_changed_reclaimed'
        assert control['run_scope_proven'] is True and control['actual_run_reconciled'] is True
        assert control['draft_restored_after_push'] is True
        assert pin['pr'] == control['pr'] and pin['branch'] == control['branch']
        assert isinstance(pin['pr'], int) and pin['pr'] > 0
        assert re.fullmatch(r'steward/[A-Za-z0-9_./-]+', pin['branch'])
        from_head, head = oid(control['from_head']), oid(control['reclaimed_head'])
        assert control['observed_new_head'] == head and head != from_head
        assert pin['head'] == from_head and pin['tree'] == control['from_tree']
        assert text('rev-parse', from_head+'^{tree}') == pin['tree']
        pin_counts = counts(blob(from_head, CHECK))
        assert {name: pin[name] for name in pin_counts} == pin_counts, 'Pre-refresh pin counts disagree with actual original source'
        assert local(pin['manual_commit_receipt']) == local(config['manual_commit_receipt']['path'])
        if 'manual_commit_receipt_sha256' in pin:
            assert pin['manual_commit_receipt_sha256'] == config['manual_commit_receipt']['sha256']
        assert manual['complete'] is True
        manual_head, manual_tree, manual_base = (oid(manual[name]) for name in ('head', 'tree', 'parent'))
        assert pin['base'] == manual_base
        assert control['manual_head'] == manual_head and control['manual_tree'] == manual_tree
        assert text('show', '-s', '--format=%P', manual_head).split() == [manual_base]
        assert text('rev-parse', manual_head+'^{tree}') == manual_tree
        for name, sha in pin['source_sha256'].items():
            assert _sha(blob(from_head, name)) == sha, ('Pre-refresh source pin byte mismatch', name)
        for name in pin.get('source_absent', []):
            assert entry(from_head, name) is None, ('Pinned absent source exists', name)
        native_binding = {'path': manual['native_qualification'], 'sha256': manual['native_qualification_sha256']}
        native = json.loads(bound(native_binding))
        assert local(pin['native_qualification']) == local(native_binding['path'])
        if 'native_qualification_sha256' in pin:
            assert pin['native_qualification_sha256'] == native_binding['sha256']
        assert native['complete'] is True and native['complete_before_manual_commit'] is True
        assert native['source']['candidate_tree'] == manual_tree
        assert native['source']['base'] == native['source']['head_before_commit'] == manual_base
        for name, sha in native['source']['source_sha256'].items():
            assert _sha(blob(manual_head, name)) == sha, ('Native/manual Git byte mismatch', name)
        owned = native['source']['owned_files']
        assert owned and len(owned) == len(set(owned))
        assert set(owned) == set(changed(manual_base, manual_head))

        links = []
        if config.get('prior_certificate'):
            prior_binding = config['prior_certificate']
            prior_path = local(prior_binding['path'])
            prior = json.loads(bound(prior_binding))
            prior_proof = verify(repo, work, prior_path, manual, final_head=from_head)
            assert prior_proof['pr'] == pin['pr'] and prior_proof['branch'] == pin['branch']
            assert prior_proof['manual_head'] == manual_head and prior_proof['manual_tree'] == manual_tree
            assert pin['canonical_refresh_certificate_sha256'] == prior_binding['sha256']
            assert local(pin['canonical_refresh_certificate']) == prior_path
            assert pin['canonical_refresh']['base'] == prior_proof['base']
            links = prior['links']
            plan['prior_chain_verified'] = {'certificate': prior_binding, 'head': prior_proof['head'],
                                            'tree': prior_proof['tree'], 'base': prior_proof['base']}
        else:
            assert 'canonical_refresh_certificate' not in pin, 'Explicitly provide and verify the prior certificate chain'
            assert from_head == manual_head and pin['tree'] == manual_tree

        parents = text('show', '-s', '--format=%P', head).split()
        subject = text('show', '-s', '--format=%s', head)
        merge = None
        if len(parents) == 2 and parents[0] == from_head:
            actual_base = oid(parents[1])
            if subject != LAP_SUBJECT:
                merge = head
        elif len(parents) == 1:
            merge = oid(parents[0])
            merge_parents = text('show', '-s', '--format=%P', merge).split()
            assert len(merge_parents) == 2 and merge_parents[0] == from_head
            assert subject == LAP_SUBJECT
            actual_base = oid(merge_parents[1])
        else:
            raise AssertionError(('Unknown actual canonical topology', head, parents))
        tree = text('rev-parse', head+'^{tree}')
        run_binding = control['latest_run']
        run = json.loads(bound(run_binding))
        assert run['id'] == control['run_id'] and run['run_attempt'] == control['run_attempt']
        assert run['head_sha'] == control['workflow_checkout']
        assert run['status'] == 'completed' and run['conclusion'] == 'success'
        matching_jobs = []
        for item in control['job_logs'].values():
            job = json.loads(bound(item['job_record']))
            if job['name'] == 'lap':
                matching_jobs.append((job, item))
        assert len(matching_jobs) == 1, 'Retain the unique actual lap job and complete original log'
        job, original = matching_jobs[0]
        assert job['run_id'] == run['id'] and job['run_attempt'] == run['run_attempt']
        assert job['status'] == 'completed' and job['conclusion'] == 'success'
        bound(original['job_log'])
        checkout = oid(run['head_sha'])
        edge = {'from_head': from_head, 'head': head, 'tree': tree, 'base': actual_base,
                'workflow_checkout': checkout, 'run_record': run_binding,
                'job_record': original['job_record'], 'job_log': original['job_log'],
                'handoff_record': plan['inputs']['control_snapshot'], 'derived_deltas': [], 'equivalent_containers': {}}
        if merge is not None:
            edge['merge_head'] = merge
        plan.update(pr=pin['pr'], branch=pin['branch'], from_manual_head=manual_head,
                    manual_tree=manual_tree, original_policy_base=manual_base,
                    from_head=from_head, head=head, tree=tree, integration_base=actual_base,
                    topology={'head_parents': parents, 'merge_head': merge, 'head_subject': subject},
                    manual_counts=counts(blob(manual_head, CHECK)), final_counts=counts(blob(head, CHECK)))

        def collect(category, ref, required, approved=None):
            result = {}
            for name in sorted(required):
                data = blob(ref, name)
                sha = _sha(data)
                if approved and name in approved:
                    assert approved_source_matches(approved, name, sha), ('Actual automation source changed: explicit review required', ref, name)
                if category == 'protocol':
                    source = control['protocol_sources'][name]
                    assert source['ref'] == ref and source['sha256'] == sha
                    assert bound(source['retained']) == data, ('Retained actual-run protocol bytes mismatch', name)
                retained = write('sources/'+category+'/'+name, data)
                result[name] = {'ref': ref, 'sha256': sha, 'retained': retained}
            return result

        edge['protocol_sources'] = collect('protocol', checkout, set(APPROVED_PROTOCOL), APPROVED_PROTOCOL)
        edge['driver_sources'] = collect('drivers', actual_base, set(APPROVED_DRIVERS), APPROVED_DRIVERS)
        manifest_sha = _sha(blob(head, REVIEWED_DEV_PROTOCOL['manifest_path']))
        required_derivation = derivation_requirements(manifest_sha)
        edge['derivation_sources'] = collect('derivation', head, required_derivation, APPROVED_DERIVATION_PROTOCOL)
        manifest = json.loads(blob(head, 'chicago/4d/tools/derived_manifest.json'))
        owners = {}
        for step in manifest['steps']:
            for name in step.get('resolves', []):
                relative(name)
                assert name not in owners, ('Ambiguous manifest ownership', name)
                owners[name] = {'command': step['command'],
                    'verify': step.get('verify', step['command'][:2]+['--check'])}

        def same_container(name, a, b):
            if name.endswith('.gz'):
                return 'gzip-bytes' if gzip.decompress(a) == gzip.decompress(b) else None
            if name.endswith('.xlsx'):
                import openpyxl
                left = openpyxl.load_workbook(io.BytesIO(a), read_only=True, data_only=False)
                right = openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=False)
                try:
                    if left.sheetnames != right.sheetnames:
                        return None
                    for sheet in left.sheetnames:
                        x, y = left[sheet], right[sheet]
                        if (x.max_row, x.max_column, list(x.values)) != (y.max_row, y.max_column, list(y.values)):
                            return None
                    return 'xlsx-cells'
                finally:
                    left.close(); right.close()
            return None

        for name in sorted(owned):
            a, m, d, h = [entry(ref, name) for ref in (manual_base, manual_head, actual_base, head)]
            row = {'path': name, 'manual_base_sha256': a['sha256'] if a else None,
                'manual_head_sha256': m['sha256'] if m else None,
                'actual_dev_sha256': d['sha256'] if d else None, 'head_sha256': h['sha256'] if h else None}
            if name in (LIB, LIBDOC, COVERAGE):
                row['classification'] = 'requires exact focused liberty/prose/count proof by pure verifier'
            elif h and m and h['sha256'] == m['sha256'] and h['mode'] == m['mode'] and (
                    (d is None and a is None) or (d and a and d['sha256'] == a['sha256']) or (d and d['sha256'] == m['sha256'])):
                row['classification'] = 'exact Native-qualified feature bytes and unchanged-or-identical upstream'
            elif (name == FLORA_COMPOSITION['path'] and manual_base == FLORA_COMPOSITION['manual_base']
                    and manual_head == FLORA_COMPOSITION['manual_head'] and all((a, m, d, h))
                    and [v['mode'] for v in (a, m, d, h)] == ['100644'] * 4
                    and [v['sha256'] for v in (a, m, d, h)] == [FLORA_COMPOSITION[key] for key in (
                        'base_sha256', 'manual_sha256', 'upstream_sha256', 'merged_sha256')]):
                row['classification'] = 'requires pinned reviewed flora disposal/own-wind standard three-way reproduction by pure verifier'
            elif (name == TREES_COMPOSITION['path'] and manual_base == TREES_COMPOSITION['manual_base']
                    and manual_tree == TREES_COMPOSITION['manual_tree'] and all((a, m, d, h))
                    and [v['mode'] for v in (a, m, d, h)] == ['100644'] * 4
                    and [v['sha256'] for v in (a, m, d, h)] == [TREES_COMPOSITION[key] for key in (
                        'base_sha256', 'manual_sha256', 'upstream_sha256', 'expected_output_sha256')]):
                row['classification'] = 'requires exact reviewed summer metadata/checkpoint callback composition and standard three-way by pure verifier'
            elif name.endswith('.md'):
                row['classification'] = 'requires exact append-only or bounded STATUS prepend composition by pure verifier'
                if (d is None) != (a is None) or (d and a and d['sha256'] != a['sha256']) or not h or not m or h['sha256'] != m['sha256']:
                    row['review_diffs'] = {
                        'manual_feature': focused_diff(manual_base, manual_head, name, 'manual-prose'),
                        'final_feature': focused_diff(actual_base, head, name, 'final-prose')}
            else:
                issue('owned_functional_overlap_or_changed_bytes', path=name, hashes=row,
                    manual_feature_diff=focused_diff(manual_base, manual_head, name, 'manual-owned'),
                    final_feature_diff=focused_diff(actual_base, head, name, 'final-owned'))
                row['classification'] = 'pending explicit review'
            plan['owned_paths'].append(row)

        extras = set(changed(actual_base, head)) - set(owned)
        final_check = blob(head, CHECK).decode()
        for name in sorted(extras):
            a, b = entry(actual_base, name), entry(head, name)
            row = {'path': name, 'base_sha256': a['sha256'] if a else None,
                   'head_sha256': b['sha256'] if b else None}
            if a is None or b is None or a['mode'] != b['mode']:
                issue('unclassified_added_deleted_or_mode_changed_extra', path=name,
                    diff=focused_diff(actual_base, head, name, 'unknown-extra'))
                row['classification'] = 'pending explicit review'
            else:
                equivalent = same_container(name, a['data'], b['data'])
                if equivalent:
                    edge['equivalent_containers'][name] = equivalent
                    row['classification'] = equivalent
                elif name in owners and not re.search(rb'"hand_authored"\s*:\s*true', b['data']):
                    owner = owners[name]
                    if ' '.join(owner['verify']) not in final_check:
                        issue('manifest_output_without_original_gate_verifier', path=name, owner=owner,
                            diff=focused_diff(actual_base, head, name, 'ungated-extra'))
                        row['classification'] = 'pending explicit review'
                    else:
                        edge['derived_deltas'].append(name)
                        row.update(classification='reviewed manifest-owned derived output', owner=owner)
                else:
                    issue('unknown_nonfeature_functional_delta', path=name,
                        diff=focused_diff(actual_base, head, name, 'unknown-extra'))
                    row['classification'] = 'pending explicit review'
            plan['extra_paths'].append(row)

        proposed = {'schema': SCHEMA, 'repository': REPOSITORY, 'pr': pin['pr'], 'branch': pin['branch'],
            'from_manual_head': manual_head, 'manual_commit_receipt': plan['inputs']['manual_commit_receipt'],
            'manual_base': manual_base, 'owned_files': owned, 'links': [*links, edge],
            'head': head, 'tree': tree, 'base': actual_base,
            'build_inputs': plan['inputs'], 'release_qualification_claimed': False}
        plan['candidate_certificate'] = write_json('candidate-certificate-unqualified.json', proposed)
        if not plan['issues']:
            # This reads only real retained witnesses/current Git objects. It has
            # no fresh-CI/visual/preflight prerequisite and makes no such claim.
            proof = verify(repo, work, plan['candidate_certificate']['path'], manual, final_head=head)
            assert proof['head'] == head and proof['tree'] == tree and proof['base'] == actual_base
            assert proof['manual_head'] == manual_head and proof['manual_tree'] == manual_tree
            assert proof['manual_counts'] == plan['manual_counts'] and proof['final_counts'] == plan['final_counts']
            assert proof['release_qualification_claimed'] is False
            for key, value in plan['inputs'].items():
                bound(value)
                bound(config[key])  # No supplied input changed during the build.
            assert config_file.read_bytes() == config_bytes, 'Build configuration changed while being verified'
            # Successful immutable certificate is written only AFTER pure verify.
            verified_candidate = bound(plan['candidate_certificate'])
            assert _sha(verified_candidate) == proof['certificate']['sha256'], 'Candidate bytes changed after pure verification'
            verification = write_json('source-transition-verification.json', proof)
            final_binding = write('canonical-certificate.json', verified_candidate)
            plan.update(complete=True, pending_review=False, certificate=final_binding,
                        source_transition_verification=verification,
                        no_local_before_automation_commit_pass_claimed=True)
    except Exception as error:
        issue('proof_condition_refused', error_type=type(error).__name__, reason=str(error))

    plan['utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    plan_binding = write_json('build-plan.json', plan)
    return {'complete': plan['complete'], 'pending_review': plan['pending_review'],
            'plan': plan_binding, 'certificate': plan.get('certificate'),
            'issues': plan['issues'], 'head': plan.get('head'), 'tree': plan.get('tree'),
            'integration_base': plan.get('integration_base'),
            'release_qualification_claimed': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True)
    args = parser.parse_args()
    result = build(args.config)
    print(json.dumps(result, indent=2), flush=True)
    return 0 if result['complete'] else 3


if __name__ == '__main__':
    raise SystemExit(main())
