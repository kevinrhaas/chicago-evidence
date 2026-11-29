"""Observe canonical settlement after an actual verified merge.

Default observes a clean canonical main clone only. --release-own-lap permits
exact own-OID release, including while tickets remain pending. The separate
--run-canonical-settle flag runs the WHOLE canonical closer (other review tickets
and successor unblocks included) and retains all observed changed files/states.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import signal
import stat
import subprocess
from pathlib import Path
from living_flora_endgame_common import (
    W, R, A, PREFIX, api, digest, git, git_env, load, merged_receipt,
    own_lap_status, state, ticket_frontmatter,
)

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--release-own-lap', action='store_true')
parser.add_argument('--run-canonical-settle', action='store_true')
args = parser.parse_args()
p = load()
m, merge_binding = merged_receipt(p)
pr = api('pulls/'+str(p['pr']))
assert pr['merged'] and pr['merge_commit_sha'] == m['merge_sha'] and pr['head']['sha'] == p['head'] and pr['base']['ref'] == 'dev'
s, state_path = state(p)
T = A/'tickets'
assert T.is_dir() and not T.is_symlink() and T.resolve().is_relative_to(R)
assert git('remote', 'get-url', 'origin', at=T).removesuffix('.git').endswith('kevinrhaas/chicago-tickets')
env = dict(git_env)
env.update(PATH=str(W/'node22/bin')+':'+env['PATH'], CHICAGO_TICKETS_DIR=str(T))


def exact_main(*, refresh):
    assert git('symbolic-ref', '--short', 'HEAD', at=T) == 'main', 'Ticket clone must be on main'
    assert not git('status', '--porcelain', at=T), 'Refuse local ticket edits'
    before = git('rev-parse', 'HEAD', at=T)
    if refresh:
        subprocess.run(['git', 'fetch', '--quiet', 'origin', 'main'], cwd=T, env=env, check=True)
    remote = git('rev-parse', 'refs/remotes/origin/main', at=T)
    if before != remote:
        ancestry = subprocess.run(['git', '--no-optional-locks', 'merge-base', '--is-ancestor', before, remote],
                                  cwd=T, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        assert ancestry.returncode == 0, 'Refuse clean but unpublished/divergent ticket commits'
        subprocess.run(['git', 'merge', '--ff-only', 'origin/main'], cwd=T, env=env, check=True)
    assert git('rev-parse', 'HEAD', at=T) == git('rev-parse', 'refs/remotes/origin/main', at=T)
    assert not git('status', '--porcelain', at=T)
    return git('rev-parse', 'HEAD', at=T)


def owned_tickets(head):
    rows = []
    for ticket in s['tickets']:
        paths = list(T.rglob(ticket+'-*.md'))
        assert len(paths) == 1, ticket
        relative = paths[0].relative_to(T).as_posix()
        body = subprocess.check_output(['git', '--no-optional-locks', 'show', head+':'+relative], cwd=T, env=env)
        meta = ticket_frontmatter(body.decode())
        fields = meta['fields']
        assert fields['id'] == ticket and fields['pr'] == str(p['pr']), ticket
        assert fields['state'] in ('review', 'done'), (ticket, fields['state'])
        rows.append({'ticket': ticket, 'path': relative, 'state': fields['state'], 'pr': p['pr'],
                     'canonical_repo': 'kevinrhaas/chicago-tickets', 'canonical_ref': head,
                     'blob_sha256': hashlib.sha256(body).hexdigest(), 'frontmatter': meta})
    return rows


def snapshot_files():
    # Used only for explicit global-CLI mode; includes ignored generated exports.
    result = {}
    for current, dirs, files in os.walk(T, followlinks=False):
        dirs[:] = [name for name in dirs if name != '.git']
        for name in files:
            path = Path(current)/name
            if name == '.git':
                continue
            body = os.readlink(path).encode() if path.is_symlink() else path.read_bytes()
            result['ticket_repo/'+path.relative_to(T).as_posix()] = (body, stat.S_IMODE(path.lstat().st_mode), path.is_symlink())
    mirror = R/'site/4d/tickets.json'
    if mirror.is_file():
        result['app_mirror/site/4d/tickets.json'] = (mirror.read_bytes(), stat.S_IMODE(mirror.stat().st_mode), False)
    return result


def retain_changes(before, after, folder):
    rows = []
    for name in sorted(before.keys() | after.keys()):
        a, b = before.get(name), after.get(name)
        if a == b:
            continue
        row = {'path': name, 'change': 'added' if a is None else 'deleted' if b is None else 'modified'}
        for label, value in (('before', a), ('after', b)):
            if value is None:
                row[label] = None
                continue
            body, mode, symlink = value
            path = folder/label/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
            row[label] = {'path': str(path), 'sha256': hashlib.sha256(body).hexdigest(), 'mode': mode, 'symlink_target_bytes': symlink}
            if re.fullmatch(r'ticket_repo/T-\d+-\d+/T-\d+-.+\.md', name):
                row[label]['ticket'] = ticket_frontmatter(body.decode(errors='replace'))
        old = (row.get('before') or {}).get('ticket', {}).get('fields', {})
        new = (row.get('after') or {}).get('ticket', {}).get('fields', {})
        if old or new:
            row.update(ticket_id=new.get('id', old.get('id')), state_before=old.get('state'), state_after=new.get('state'),
                       blocked_on_before=old.get('blocked_on'), blocked_on_after=new.get('blocked_on'),
                       became_unblocked=old.get('state') == 'blocked-tech' and new.get('state') == 'open')
        rows.append(row)
    return rows


head = exact_main(refresh=True)
stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%f')
attempt = W/(PREFIX+'-postmerge-observations')/stamp
attempt.mkdir(parents=True, exist_ok=False)
initial = owned_tickets(head)
cli = {'requested': args.run_canonical_settle, 'executed': False,
       'scope': 'ALL canonical review tickets, eligible blocked-tech successors, queue and generated exports; never own-ticket-only.'}
cli_good = True
if args.run_canonical_settle:
    before_head = exact_main(refresh=True)
    before = snapshot_files()
    mirror = R/'site/4d/tickets.json'
    if mirror.is_file() and mirror.stat().st_nlink > 1:
        private = mirror.with_name(mirror.name+'.living-flora-private')
        assert not private.exists()
        private.write_bytes(mirror.read_bytes())
        private.chmod(stat.S_IMODE(mirror.stat().st_mode))
        private.replace(mirror)
    assert exact_main(refresh=False) == before_head
    log = attempt/'canonical-settle.log'
    timed_out = False
    with log.open('w') as stream:
        child = subprocess.Popen(['node', 'tools/ticket.mjs', 'settle'], cwd=A, env=env,
                                 stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            code = child.wait(timeout=180)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(child.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                code = child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                code = child.wait()
    changes = retain_changes(before, snapshot_files(), attempt/'canonical-cli-file-changes')
    dirty = git('status', '--porcelain', at=T)
    cli_good = code == 0 and not timed_out and not dirty
    cli.update(executed=True, exit_code=code, timed_out=timed_out, before_head=before_head,
               after_head=git('rev-parse', 'HEAD', at=T), log=str(log), log_sha256=digest(log),
               changed_paths=changes, changed_ticket_states=[row for row in changes if 'ticket_id' in row],
               unblocked_tickets=[row['ticket_id'] for row in changes if row.get('became_unblocked')],
               working_status_after=dirty,
               attribution='All before/after file differences are retained, including concurrent remote changes pulled by the CLI; they are not all attributed to this invocation.')
    if cli_good:
        try:
            head = exact_main(refresh=True)
        except Exception as error:
            cli_good = False
            cli['post_mutator_main_verification_error'] = repr(error)
    (attempt/'canonical-cli-audit.json').write_text(json.dumps(cli, indent=2)+'\n')

observed = owned_tickets(head) if cli_good else initial
done = [row['ticket'] for row in observed if row['state'] == 'done']
pending = [row for row in observed if row['state'] != 'done']
lap = git('ls-remote', 'origin', s['lap_marker_ref'])
released = False
lease_log = None
if args.release_own_lap and cli_good and lap:
    assert lap.split()[0] == s['lap_marker_oid'], 'Never release another or renewed lease'
    status = own_lap_status(p, s, require_live=False)
    lease_log = attempt/'own-lap-release.log'
    if status is None:
        lease_log.write_text('Own lap disappeared after verified merge; no deletion performed.\n')
    else:
        with lease_log.open('w') as stream:
            stream.write(json.dumps(status)+'\n')
            stream.flush()
            subprocess.run(['git', 'push', '--force-with-lease='+s['lap_marker_ref']+':'+s['lap_marker_oid'],
                            'origin', ':'+s['lap_marker_ref']], cwd=R, env=env,
                           stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=120)
        released = True
remaining = git('ls-remote', 'origin', s['lap_marker_ref'])
if remaining:
    assert remaining.split()[0] == s['lap_marker_oid'], 'A different lease is present and was not touched'
load()
complete = cli_good and not pending and not remaining
out = {'complete': complete, 'pr': p['pr'], 'head': p['head'], 'source_tree': p['tree'],
       'merge_sha': m['merge_sha'], 'merge_receipt': merge_binding,
       'mode': 'explicit-canonical-cli' if args.run_canonical_settle else 'observe-canonical-only',
       'canonical_tickets_done': not pending, 'tickets_done': done, 'tickets_pending': pending,
       'canonical_ticket_observations': observed, 'tickets_head': head, 'canonical_cli': cli,
       'release_own_lap_requested': args.release_own_lap, 'own_lap_released': released, 'own_lap_absent_after': not remaining,
       'app_source_unchanged': True,
       'own_lap_release_method': 'Explicit flag only; exact own ref and saved OID Git compare-and-swap deletion',
       'scope': 'Default observes automatic canonical settlement only. Optional canonical CLI is global and audited; explicit own-lap release may precede ticket scheduler completion.',
       'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
if lease_log:
    out.update(lap_release_log=str(lease_log), lap_release_log_sha256=digest(lease_log))
if not complete:
    out['pending'] = 'Canonical closer is still pending.' if pending else 'Own lap is still held; explicit release flag was not requested.'
    if not cli_good:
        out['pending'] = 'Explicit canonical CLI failed or left unpublished/local changes; all observed changes retained; no lease released.'
receipt_path = attempt/'observation.json'
receipt_path.write_text(json.dumps(out, indent=2)+'\n')
out.update(observation_receipt=str(receipt_path), observation_sha256=digest(receipt_path))
(W/(PREFIX+'-final-settle-latest.json')).write_text(json.dumps(out, indent=2)+'\n')
if complete:
    (W/(PREFIX+'-final-settle-receipt.json')).write_text(json.dumps(out, indent=2)+'\n')
s.update(stage='Merged to Dev; canonical settlement/own-lap observation recorded', merged=True, merge_sha=m['merge_sha'],
         lap_owned=bool(remaining), tickets_done=done, tickets_pending=[row['ticket'] for row in pending])
state_path.write_text(json.dumps(s, indent=2)+'\n')
print(json.dumps({key: out[key] for key in ('complete', 'pr', 'mode', 'tickets_done', 'own_lap_released', 'own_lap_absent_after', 'observation_receipt', 'pending') if key in out}))
raise SystemExit(0 if complete else 3)
