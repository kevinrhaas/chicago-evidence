"""Bind this source to its own pre-work stock tools and original policies."""
import datetime
import hashlib
import json
import subprocess
from living_flora_source import load, W, R, git_env

p = load()
paths = [
    'chicago/4d/tools/still_frame_ceilings.json',
    'chicago/4d/tools/memory_ceilings.json',
    'chicago/4d/tools/measure_still_frame.mjs',
    'chicago/4d/tools/measure_memory.mjs',
    'chicago/4d/tools/measure_walk_frames.mjs',
    'chicago/4d/tools/check_upload_release.mjs',
]
rows = []
for name in paths:
    data = (R/name).read_bytes()
    for ref in (p['base'], p['manual_tree'], p['tree']):
        original = subprocess.check_output(['git', '--no-optional-locks', 'show', ref+':'+name],
                                           cwd=R, env=git_env)
        assert data == original, (name, ref, 'Original stock tool or policy changed')
    rows.append({'path': name, 'unchanged_sha256': hashlib.sha256(data).hexdigest()})
out = {'complete': True, 'repo': str(R), 'final_head': p['head'], 'final_tree': p['tree'],
       'pr': p['pr'], 'native_candidate_tree': p['manual_tree'],
       'current_ci_native_qualification': 'living-flora-final-native-qualification.json',
       'before_manual_commit_native_qualification': p['native_qualification'],
       'original_policy_reference': p['base'], 'unchanged_stock_policy_files': rows,
       'scope': 'Original stock tools and limits match this batch\'s pre-work Dev base, its Native-qualified manual tree and final source. CI Native is qualified separately from the actual eight CI checkouts; no previous batch passes or reports are inherited.',
       'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'living-flora-final-integration-proof.json').write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps({'complete': True, 'head': p['head'], 'source_tree': p['tree'],
                  'unchanged_policy_files': len(rows)}))
