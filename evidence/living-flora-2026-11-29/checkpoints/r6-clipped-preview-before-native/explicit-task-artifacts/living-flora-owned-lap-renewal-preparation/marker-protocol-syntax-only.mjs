// SYNTAX ONLY: never executed during preparation.
import { spawnSync } from 'node:child_process';
const ROOT="/workspace/work/living-flora";
function gitTry(args) {
  const r = spawnSync('git', args, {
    cwd: ROOT,
    encoding: 'utf8',
    timeout: 30_000,
    // The identity is forced rather than assumed. `commit-tree` dies with
    // `fatal: empty ident name` on a runner that never configured one, and that
    // is not hypothetical — it is the bug that silently broke every PR lap until
    // 2026-09-10 (.github/steward/pr-lap.sh). A tool that only writes an orphan
    // marker should never be the thing that needs a configured git user.
    // `||`, NOT `??`, and the test holds it there: git refuses an EMPTY ident
    // (`fatal: empty ident name (for <>) not allowed`) exactly as it refuses an
    // absent one, and `??` passes an empty string straight through. Caught by
    // test_ticket_claim_lock case 7, which reported a claim that succeeded and
    // wrote no marker — the lock silently doing nothing, which is worse than
    // refusing, because the run believes it holds the ticket.
    env: {
      ...process.env,
      GIT_AUTHOR_NAME: process.env.GIT_AUTHOR_NAME || 'polecat-steward',
      GIT_AUTHOR_EMAIL: process.env.GIT_AUTHOR_EMAIL || 'steward@polecat.live',
      GIT_COMMITTER_NAME: process.env.GIT_COMMITTER_NAME || 'polecat-steward',
      GIT_COMMITTER_EMAIL: process.env.GIT_COMMITTER_EMAIL || 'steward@polecat.live',
    },
  });
  return {
    ok: r.status === 0,
    out: (r.stdout ?? '').trim(),
    err: `${r.stderr ?? ''}${r.error ? ` ${r.error.message}` : ''}`.trim(),
  };
}
function runUrl() {
  const { GITHUB_SERVER_URL: server, GITHUB_REPOSITORY: repo, GITHUB_RUN_ID: id } = process.env;
  return server && repo && id ? `${server}/${repo}/actions/runs/${id}` : null;
}
function markerCommit(subject, by, run) {
  const tree = gitTry(['hash-object', '-w', '-t', 'tree', '/dev/null']);
  if (!tree.ok || !tree.out) return null;
  const nonce = `${Date.now().toString(36)}${process.pid.toString(36)}${Math.random().toString(36).slice(2, 10)}`;
  const msg = `${subject} — ${by}${run ? `\n\nrun: ${run}` : ''}\nnonce: ${nonce}`;
  const c = gitTry(['commit-tree', tree.out, '-m', msg]);
  return c.ok && c.out ? c.out : null;
}
const by="Living flora session"+` ${new Date().toLocaleString('en-US', { timeZone: 'America/Chicago' })} CT`;
const oid=markerCommit('lap PR #2500',by,runUrl());if(!oid)throw Error('No marker created');console.log(oid);
