"""Verify retained canonical workflow/commit provenance; make no test-pass claim."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

def verify(repo, work, receipt):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=repo, text=True).strip()
    def read(name):
        assert Path(name).name == name
        return json.loads((work/name).read_text())
    q = read(receipt)
    assert q['complete'] and q['method'] == 'canonical .github/steward/pr-lap.sh'
    current = q['previous_head']
    for link in q['chain']:
        assert link['from_head'] == current
        for name, expected in link['records_sha256'].items():
            assert hashlib.sha256((work/name).read_bytes()).hexdigest() == expected, name
        run, job = read(link['run_record']), read(link['job_record'])
        assert run['id'] == job['run_id'] == link['run_id']
        assert job['id'] == link['job_id'] and job['name'] == 'lap'
        assert run['path'] == '.github/workflows/chicago-4d-pr-lap.yml'
        assert run['status'] == job['status'] == 'completed'
        assert run['conclusion'] == job['conclusion'] == 'success'
        text = (work/link['job_log']).read_text()
        text = re.sub(r'\x1b\[[0-9;]*m', '', text)
        section = text.split('=== PR #2443  (steward/t3740-t3833-t3834-t3835-tree-refinement)', 1)
        assert len(section) == 2
        section = section[1].split('=== PR #', 1)[0]
        assert f'pushed {current[:9]} → {link["head"][:9]}' in section
        assert 'REAL CONFLICT — left alone' not in section and 'regeneration failed' not in section
        parents = git('show', '-s', '--format=%P', link['head']).split()
        assert parents == [current, link['base']], parents
        assert git('show', '-s', '--format=%s', link['head']) == 'Lap onto dev: generated files regenerated, not merged'
        assert git('rev-parse', link['head']+'^{tree}') == link['tree']
        current = link['head']
    assert current == q['head'] and q['chain'][-1]['base'] == q['base']
    assert git('rev-parse', current+'^{tree}') == q['tree']
    assert q['no_local_before_automation_commit_pass_claimed']
    return q
