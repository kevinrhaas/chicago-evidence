"""Verify an actual guarded Dev squash before ticket or served-preview claims."""
import datetime
import json
import re
import time
from living_flora_endgame_common import (
    W, PREFIX, REPOSITORY, api, digest, ensure_object, git, load, receipt, work_file,
)

p = load()
guard, binding = receipt(PREFIX+'-final-merge-guard.json', p)
request = json.loads(work_file(PREFIX+'-final-merge-request.json').read_text())
assert request == guard['merge_request'] == {
    'repository_full_name': REPOSITORY, 'pr_number': p['pr'],
    'expected_head_sha': p['head'], 'merge_method': 'squash',
}
response_path = work_file(PREFIX+'-final-merge-response.json')
response = json.loads(response_path.read_text())
assert response['merged'] is True
sha = response['sha']
assert re.fullmatch(r'[0-9a-f]{40}', sha)
ensure_object(sha)
parents = git('show', '-s', '--format=%P', sha).split()
tree = git('rev-parse', sha+'^{tree}')
assert parents == [guard['dev']], 'Actual squash parent differs from freshly qualified live Dev'
assert tree == guard['qualified_composition_tree'], 'Actual squash tree differs from qualified composition'
for attempt in range(3):
    pr = api('pulls/'+str(p['pr']))
    if pr['merged']:
        break
    time.sleep(2)
assert pr['merged'] and pr['merge_commit_sha'] == sha and pr['head']['sha'] == p['head']
assert pr['base']['ref'] == 'dev' and pr['head']['repo']['full_name'] == pr['base']['repo']['full_name'] == REPOSITORY
assert pr['number'] == p['pr'] and pr['state'] == 'closed' and pr['merged_at']
(W/(PREFIX+'-final-merged-pr.json')).write_text(json.dumps(pr, indent=2)+'\n')
load()
out = {'complete': True, 'merged': True, 'pr': p['pr'],
       'url': f"https://github.com/{REPOSITORY}/pull/{p['pr']}",
       'head': p['head'], 'source_tree': p['tree'], 'merge_sha': sha, 'merge_tree': tree,
       'merge_parents': parents, 'merged_at': pr['merged_at'], 'merge_method': 'squash',
       'expected_head_matched': True, 'equals_qualified_current_dev_composition': True,
       'guard': binding, 'merge_response_sha256': digest(response_path),
       'complete_native_and_release_checks_bound_by_guard': True,
       'scope': 'Actual Dev squash verified. No production promotion or served-preview claim is made here.',
       'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/(PREFIX+'-final-merge-receipt.json')).write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps(out))
