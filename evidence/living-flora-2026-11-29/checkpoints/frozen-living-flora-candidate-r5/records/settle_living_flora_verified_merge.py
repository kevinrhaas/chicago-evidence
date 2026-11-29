"""Explicit post-merge canonical settlement and exact-own-lease release.

Unlike the other endgame readers this is a mutator. It is prepared only and
must be run separately after review and actual merge verification.
"""
import datetime
import json
import os
import re
import stat
import subprocess
from living_flora_endgame_common import (
    W, R, A, PREFIX, api, canonical_ticket, digest, git, git_env, load, merged_receipt, own_lap_status, state,
)

p = load()
m, merge_binding = merged_receipt(p)
pr = api('pulls/'+str(p['pr']))
assert pr['merged'] and pr['merge_commit_sha'] == m['merge_sha'] and pr['head']['sha'] == p['head'] and pr['base']['ref'] == 'dev'
s, state_path = state(p)
T = A/'tickets'
assert T.is_dir() and not T.is_symlink() and T.resolve().is_relative_to(R)
assert git('remote', 'get-url', 'origin', at=T).removesuffix('.git').endswith('kevinrhaas/chicago-tickets')
assert not git('status', '--porcelain', at=T), 'Never overwrite local ticket edits'
env = dict(git_env)
env.update(PATH=str(W/'node22/bin')+':'+env['PATH'], CHICAGO_TICKETS_DIR=str(T))
subprocess.run(['git', 'fetch', '--quiet', 'origin', 'main'], cwd=T, env=env, check=True)
subprocess.run(['git', 'merge', '--ff-only', 'origin/main'], cwd=T, env=env, check=True)
mirror = R/'site/4d/tickets.json'
if mirror.is_file() and mirror.stat().st_nlink > 1:
    private = mirror.with_name(mirror.name+'.living-flora-private')
    assert not private.exists()
    private.write_bytes(mirror.read_bytes())
    private.chmod(stat.S_IMODE(mirror.stat().st_mode))
    private.replace(mirror)
stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%f')
settle_log = W/(PREFIX+'-final-settle-'+stamp+'.log')
assert not settle_log.exists()
with settle_log.open('w') as stream:
    subprocess.run(['node', 'tools/ticket.mjs', 'settle'], cwd=A, env=env,
                   stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=180)
for ticket in s['tickets']:
    paths = list(T.rglob(ticket+'-*.md'))
    assert len(paths) == 1
    text = paths[0].read_text()
    assert re.search(r'^state:\s*done\s*$', text, re.M), ticket
    assert re.search(r'^pr:\s*'+str(p['pr'])+r'\s*$', text, re.M), ticket
assert not git('status', '--porcelain', at=T)
canonical = [canonical_ticket(T, ticket, 'done', p['pr']) for ticket in s['tickets']]
lap = git('ls-remote', 'origin', s['lap_marker_ref'])
released = False
release_log = W/(PREFIX+'-final-lap-release-'+stamp+'.log')
assert not release_log.exists()
if lap:
    assert lap.split()[0] == s['lap_marker_oid'], 'Never release a different or renewed lease'
    status = own_lap_status(p, s, require_live=False)
    if status is None:
        release_log.write_text('Verified own lap disappeared after the confirmed merge. No lease was released by this invocation.\n')
    else:
        with release_log.open('w') as stream:
            stream.write(json.dumps(status)+'\n')
            stream.flush()
            # ticket.mjs's release path currently deletes without an expected OID.
            # Use the same ref deletion with an atomic exact-own-lease comparison,
            # so a renewal/transfer between status and push is never deleted.
            subprocess.run(['git', 'push', '--force-with-lease='+s['lap_marker_ref']+':'+s['lap_marker_oid'],
                            'origin', ':'+s['lap_marker_ref']], cwd=R, env=env,
                           stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=120)
        released = True
else:
    release_log.write_text('Verified this task lap is already absent after the confirmed merge. No lease was released by this invocation.\n')
assert not git('ls-remote', 'origin', s['lap_marker_ref'])
load()
out = {'complete': True, 'pr': p['pr'], 'head': p['head'], 'source_tree': p['tree'],
       'merge_sha': m['merge_sha'], 'merge_receipt': merge_binding,
       'tickets_done': s['tickets'], 'canonical_ticket_bindings': canonical,
       'tickets_head': git('rev-parse', 'HEAD', at=T), 'own_lap_released': released,
       'own_lap_absent_after': True, 'app_source_unchanged': True,
       'own_lap_release_method': 'Exact-ref and exact-saved-OID Git compare-and-swap deletion; a changed lease refuses',
       'settle_log': str(settle_log), 'settle_log_sha256': digest(settle_log),
       'lap_release_log': str(release_log), 'lap_release_log_sha256': digest(release_log),
       'scope': 'Canonical ticket CLI after an actual verified merge, with exact own-lap release only.',
       'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/(PREFIX+'-final-settle-receipt.json')).write_text(json.dumps(out, indent=2)+'\n')
s.update(stage='Merged to Dev; canonical tickets done; verify served Dev and publish evidence',
         merged=True, merge_sha=m['merge_sha'], lap_owned=False, tickets_done=s['tickets'])
state_path.write_text(json.dumps(s, indent=2)+'\n')
print(json.dumps(out))
