"""Read the live Dev preview and verify this batch's qualified feature payload.

This never deploys, dispatches, promotes, or changes a checkout/ref/index. A
needed commit is fetched by exact object ID only. Pending/failed observations
are saved as complete:false and return 3, never as a served improvement claim.
"""
import datetime
import hashlib
import json
import re
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path
from living_flora_endgame_common import (
    W, R, A, PREFIX, digest, ensure_object, git, git_env, load, merged_receipt, source_path, work_file,
)
from vegetation_exact_note_folds import verify_folds

p = load()
m, binding = merged_receipt(p)
base = 'https://dev.chicago.polecat.live/4d/dev/'
now = datetime.datetime.now(datetime.timezone.utc)
nonce = now.strftime('%Y%m%dT%H%M%S%f')


def fetch(relative):
    assert not relative.startswith('/') and '..' not in Path(relative.split('?', 1)[0]).parts
    url = base+relative+('&' if '?' in relative else '?')+'living-flora='+m['merge_sha'][:12]+'&verify='+nonce
    request = urllib.request.Request(url, headers={'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(request, timeout=20) as response:
        actual = urllib.parse.urlsplit(response.geturl())
        assert response.status == 200 and actual.hostname == 'dev.chicago.polecat.live' and actual.path.startswith('/4d/dev/')
        return response.read()


out = {'complete': False, 'pr': p['pr'], 'head': p['head'], 'source_tree': p['tree'],
       'merge_sha': m['merge_sha'], 'merge_receipt': binding, 'url': base, 'time_utc': now.isoformat(),
       'scope': 'Live Dev ancestry plus the exact qualified feature JS and semantic planting/provenance JSON. Later unrelated Dev changes are not silently labelled tested by this batch.'}
try:
    build_body = fetch('build.json')
    build = json.loads(build_body)
    out['build'] = build
    out['build_sha256'] = hashlib.sha256(build_body).hexdigest()
    out['build_capture_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    assert build['tier'] == 'dev' and build['ref'] == 'refs/heads/dev'
    short = build['sha']
    assert isinstance(short, str) and re.fullmatch(r'[0-9a-f]{7,40}', short)
    live_rows = git('ls-remote', 'origin', 'refs/heads/dev').splitlines()
    assert len(live_rows) == 1
    live_dev, live_ref = live_rows[0].split()
    assert live_ref == 'refs/heads/dev'
    ensure_object(live_dev)
    ensure_object(m['merge_sha'])
    served = git('rev-parse', '--verify', short+'^{commit}')
    contains = subprocess.run(['git', '--no-optional-locks', 'merge-base', '--is-ancestor', m['merge_sha'], served],
                              cwd=R, env=git_env).returncode == 0
    in_dev = subprocess.run(['git', '--no-optional-locks', 'merge-base', '--is-ancestor', served, live_dev],
                            cwd=R, env=git_env).returncode == 0
    out.update(served_commit=served, live_dev_at_read=live_dev,
               served_commit_contains_actual_merge=contains, served_commit_on_actual_dev_lineage=in_dev)
    assert contains and in_dev, 'Dev still serves an earlier or unrelated build'
    served_tree = git('rev-parse', served+'^{tree}')
    try:
        out['only_exact_official_folds_after_actual_merge'] = verify_folds(R, m['merge_tree'], served_tree)
        out['served_full_tree_matches_qualified_merge_with_only_exact_folds'] = True
    except AssertionError:
        out['served_full_tree_matches_qualified_merge_with_only_exact_folds'] = False
        out['later_dev_paths_not_qualified_here'] = git('diff', '--name-only', m['merge_tree'], served_tree).splitlines()

    native = json.loads(work_file(p['native_qualification']).read_text())
    owned = native['source']['owned_files']
    assert owned and len(owned) == len(set(owned))
    js = sorted(name for name in owned if name.startswith('chicago/4d/renderers/web/js/') and name.endswith('.js'))
    data = sorted(name for name in owned if name.startswith('chicago/4d/data/') and name.endswith('.json'))
    assert js and {'chicago/4d/data/gardens/1835.json', 'chicago/4d/data/liberties.json'} <= set(data)
    assert set(js+data) <= p['source_sha256'].keys(), 'Every owned served feature file needs a qualified source hash'
    rows = []
    for source in js:
        source_path(source)
        relative = 'walk/'+source.removeprefix('chicago/4d/renderers/web/')
        body = fetch(relative)
        sha = hashlib.sha256(body).hexdigest()
        assert sha == p['source_sha256'][source], relative
        rows.append({'path': relative, 'source_path': source, 'sha256': sha, 'matches_qualified_source_bytes': True})
    for source in data:
        path = source_path(source)
        relative = source.removeprefix('chicago/4d/')
        body = fetch(relative)
        assert json.loads(body) == json.loads(path.read_bytes()), relative
        rows.append({'path': relative, 'source_path': source,
                     'sha256': hashlib.sha256(body).hexdigest(), 'json_matches_qualified_source': True})
    html = fetch('walk/?year=1835')
    text = html.decode()
    assert 'noindex' in text.lower() and '__devpill' in text
    final_build_body = fetch('build.json')
    final_build = json.loads(final_build_body)
    final_build_sha256 = hashlib.sha256(final_build_body).hexdigest()
    out.update(final_build=final_build, final_build_sha256=final_build_sha256,
               build_captures={'before': {'body_sha256': out['build_sha256'], 'sha': build['sha'], 'time_utc': out['build_capture_utc']},
                               'after': {'body_sha256': final_build_sha256, 'sha': final_build.get('sha'),
                                         'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}},
               stable_deployment_during_payload_reads=False)
    assert final_build_sha256 == out['build_sha256'] and final_build['sha'] == build['sha'], 'Dev deployment changed during payload/HTML reads; retry a coherent observation'
    assert final_build['tier'] == 'dev' and final_build['ref'] == 'refs/heads/dev'
    load()
    out.update(complete=True, served_feature_files=rows, served_owned_js_files=len(js), served_owned_json_files=len(data),
               served_qualified_feature_payload_matches=True, dev_noindex=True, dev_banner=True,
               dev_walk_html_sha256=hashlib.sha256(html).hexdigest(), stable_deployment_during_payload_reads=True,
               production_promoted=False)
except Exception as error:
    out['pending'] = repr(error)
    out['served_qualified_feature_payload_matches'] = False

(W/(PREFIX+'-final-dev-preview-latest.json')).write_text(json.dumps(out, indent=2)+'\n')
if out['complete']:
    (W/(PREFIX+'-final-dev-preview-verification.json')).write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps({key: out[key] for key in ('complete', 'pr', 'head', 'merge_sha', 'served_commit',
                                          'served_owned_js_files', 'served_owned_json_files', 'pending', 'time_utc') if key in out}))
raise SystemExit(0 if out['complete'] else 3)
