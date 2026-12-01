"""Run existing flora smoke sections, one foreground browser at a time. Partial coverage only."""
from pathlib import Path
from datetime import datetime, timezone
import subprocess, os, json, time

scratch = Path('/workspace/scratch/flora-shrubs-3930')
app = Path('/workspace/work/flora-shrubs/chicago/4d')
plan = [(v, p) for p in ['5', '14', '10', '11'] for v in ['mobile', 'desktop']]
deadline = datetime(2026, 12, 1, 5, 55, tzinfo=timezone.utc)
env = dict(os.environ)
env.pop('PW_EXECUTABLE', None)
env['PATH'] = '/workspace/scratch/flora-venv/bin:' + env['PATH']
env['NODE_PATH'] = '/workspace/scratch/flora-tools/pw156/node_modules'
env['PLAYWRIGHT_BROWSERS_PATH'] = '/workspace/scratch/flora-tools/pw156-browsers'
env['SMOKE_TIMING'] = '1'
rows = []
for viewport, stage in plan:
    if (deadline - datetime.now(timezone.utc)).total_seconds() < 600:
        print('Wrap window reached; remaining planned sections are unrun.', flush=True)
        break
    log = scratch / f'local-pw156-{viewport}-stage-{stage}.log'
    run_env = dict(env, SMOKE_VIEWPORT=viewport, SMOKE_STAGE=stage)
    started = datetime.now(timezone.utc).isoformat()
    clock = time.monotonic()
    print(f'BEGIN {viewport} stage{stage} at {started}', flush=True)
    with log.open('w') as out:
        result = subprocess.run(['node', 'tools/smoke_renderer.mjs', '--published'], cwd=app, env=run_env, stdout=out, stderr=subprocess.STDOUT)
    rows.append({'viewport': viewport, 'stage': stage, 'started_at': started,
                 'seconds': round(time.monotonic() - clock, 2), 'exit_code': result.returncode, 'log': log.name})
    (scratch / 'local-flora-smoke-results.json').write_text(json.dumps({
        'source_sha': 'f6fa37421b1576e0b88c9e64fb5a6c024e0b7116',
        'note': 'Supplementary staged runs only. Complete remote20-leg coverage and required PR checks remain necessary.',
        'browser': 'Official Playwright1.56.1 Chromium141; unchanged smoke options/assertions',
        'planned': [{'viewport': v, 'stage': p} for v, p in plan], 'results': rows,
    }, indent=2) + '\n')
    print(f'END {viewport} stage{stage}: exit{result.returncode}, {rows[-1]["seconds"]}s', flush=True)
    if result.returncode:
        raise SystemExit(result.returncode)
print(f'Completed{len(rows)} of{len(plan)} supplementary sections; this is not the full gate.', flush=True)
