"""Small inert readers shared by the prepared living-flora endgame wrappers."""
import base64
import datetime
import json
import re
import subprocess
from pathlib import Path
from living_flora_source import W, R, A, digest, git_env, iso, load, source_path, work_file
from vegetation_github_api_read import read

REPOSITORY = 'kevinrhaas/chicago'
PREFIX = 'living-flora'


def visual_file(name):
    path = Path(name)
    path = (path if path.is_absolute() else W/path).resolve()
    scoped_tmp = False
    if path.is_relative_to(Path('/tmp')):
        first = path.relative_to(Path('/tmp')).parts[0]
        scoped_tmp = bool(re.fullmatch(r'living-flora-final-visual-[A-Za-z0-9._-]+', first))
    assert (path.is_relative_to(W) or scoped_tmp) and path.is_file(), str(path)
    return path


def git(*args, at=R):
    return subprocess.check_output(['git', '--no-optional-locks', *args], cwd=at,
                                   env=git_env, text=True).strip()


def api(path):
    return read('repos/'+REPOSITORY+'/'+path)


def receipt(name, p, *, complete=True, source=True):
    path = work_file(name)
    value = json.loads(path.read_text())
    if complete:
        assert value['complete'] is True, str(path)
    if source:
        assert value['head'] == p['head'] and value['source_tree'] == p['tree'], str(path)
    if 'pr' in value:
        assert value['pr'] == p['pr'], str(path)
    return value, {'path': str(path), 'sha256': digest(path)}


def state(p):
    path = work_file(p.get('release_state', PREFIX+'-state.json'))
    value = json.loads(path.read_text())
    assert value['pr'] == p['pr'] and value['head'] == p['head'] and value['branch'] == p['branch']
    assert value['tickets'] == p.get('tickets', ['T-3866']) and value['tickets']
    assert all(re.fullmatch(r'T-\d+', ticket) for ticket in value['tickets'])
    assert value['lap_marker_ref'] == f"refs/heads/lap/pr-{p['pr']}"
    assert re.fullmatch(r'[0-9a-f]{40}', value['lap_marker_oid'])
    assert value['lap_status'].strip().split(' — ')[-1]
    return value, path


def ensure_object(sha):
    assert re.fullmatch(r'[0-9a-f]{40}', sha)
    exists = subprocess.run(['git', '--no-optional-locks', 'cat-file', '-e', sha+'^{commit}'],
                            cwd=R, env=git_env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if exists.returncode:
        subprocess.run(['git', 'fetch', '--quiet', '--no-write-fetch-head', '--refmap=', 'origin', sha],
                       cwd=R, env=git_env, check=True)


def live_refs(p, lap_ref):
    names = ['refs/heads/dev', f"refs/pull/{p['pr']}/head", f"refs/pull/{p['pr']}/merge", lap_ref]
    rows = [line.split() for line in git('ls-remote', 'origin', *names).splitlines()]
    assert all(len(row) == 2 and re.fullmatch(r'[0-9a-f]{40}', row[0]) for row in rows)
    return {name: sha for sha, name in rows}


def own_lap_status(p, saved, *, require_live):
    """Read the project's marker semantics without its CLI's ref-writing fetch."""
    ref = saved['lap_marker_ref']
    remote = git('ls-remote', 'origin', ref).splitlines()
    if not remote:
        assert not require_live, 'Own lap is absent before merge'
        return None
    assert len(remote) == 1 and remote[0].split() == [saved['lap_marker_oid'], ref], 'Own lease changed'
    ensure_object(saved['lap_marker_oid'])
    raw = git('log', '-1', '--format=%ct%n%B', saved['lap_marker_oid'])
    stamp, message = raw.split('\n', 1)
    assert message.startswith(f"lap PR #{p['pr']} — ")
    display = ' | '.join(line for line in message.strip().split('\n') if not line.startswith('nonce: '))
    holder = display.split(' — ')[-1]
    assert holder == saved['lap_status'].strip().split(' — ')[-1], 'Own lease holder differs from saved acquisition'
    script = git('show', p['head']+':chicago/4d/tools/ticket.mjs')
    match = re.search(r'^const RUN_HOURS = (\d+(?:\.\d+)?);$', script, re.M)
    assert match and 'ageHours !== null && ageHours > RUN_HOURS' in script
    limit = float(match[1])
    age = (datetime.datetime.now(datetime.timezone.utc).timestamp()-int(stamp))/3600
    held = age <= limit
    assert held or not require_live, 'Own lap is stale before merge'
    return {'ref': ref, 'oid': saved['lap_marker_oid'], 'holder': holder,
            'age_hours': age, 'run_hours_limit_from_committed_ticket_tool': limit,
            'status': 'held' if held else 'stale',
            'reading': 'Exact marker SHA/holder and the committed ticket.mjs markerDead rule; no checkout/ref/FETCH_HEAD change'}


def all_reviews(pr):
    rows = []
    for page in range(1, 21):
        batch = api(f'pulls/{pr}/reviews?per_page=100&page={page}')
        assert isinstance(batch, list)
        rows.extend(batch)
        if len(batch) < 100:
            return rows
    raise AssertionError('Review pagination incomplete; no empty-review assumption is permitted')


def canonical_ticket(T, ticket, expected_state, pr):
    paths = list(T.rglob(ticket+'-*.md'))
    assert len(paths) == 1, ticket
    relative = paths[0].relative_to(T).as_posix()
    item = read('repos/kevinrhaas/chicago-tickets/contents/'+relative+'?ref=main')
    assert item['type'] == 'file' and item['encoding'] == 'base64' and item['path'] == relative
    raw = base64.b64decode(item['content']).decode()
    fields = ticket_frontmatter(raw)['fields']
    assert fields['id'] == ticket and fields['state'] == expected_state and fields['pr'] == str(pr), ticket
    return {'ticket': ticket, 'path': relative, 'blob_sha': item['sha'], 'state': expected_state,
            'pr': pr, 'canonical_repo': 'kevinrhaas/chicago-tickets'}


def ticket_frontmatter(raw):
    """Identity/state comes from the YAML header, never quoted body examples."""
    match = re.match(r'\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)', raw, re.S)
    assert match, 'Ticket YAML frontmatter is missing'
    header = match[1]
    fields = {}
    for name in ('id', 'state', 'pr', 'blocked_on'):
        values = re.findall(r'^'+name+r':[ \t]*([^\r\n]*)$', header, re.M)
        assert len(values) <= 1, ('Duplicate ticket header field', name)
        if values:
            value = values[0].strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
                value = value[1:-1]
            fields[name] = value
    return {'fields': fields, 'raw_frontmatter': header}


def merged_receipt(p):
    value, binding = receipt(PREFIX+'-final-merge-receipt.json', p)
    assert value['merged'] is True and value['merge_method'] == 'squash'
    assert re.fullmatch(r'[0-9a-f]{40}', value['merge_sha'])
    assert value['expected_head_matched'] and value['equals_qualified_current_dev_composition']
    return value, binding
