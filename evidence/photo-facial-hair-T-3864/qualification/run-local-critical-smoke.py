"""Original published stage 13 on the pinned combined candidate, original cap.

Additional local release evidence while GitHub-hosted runners are queued. This
does not replace any required GitHub CI job or any of the other smoke stages.
"""
import datetime, hashlib, json, os, socket, subprocess, sys, time
from pathlib import Path

w=Path(__file__).resolve().parent
q=json.loads((w/'release-test-merge.json').read_text())
qa=Path(q['qaLocalCheckout'])
viewport=sys.argv[1]
assert viewport in {'desktop','mobile'}
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=qa,text=True).strip()==q['head']
assert not subprocess.check_output(['git','status','--porcelain'],cwd=qa,text=True).strip()
with socket.socket() as s:
    s.bind(('127.0.0.1',0))
    port=s.getsockname()[1]
env=dict(os.environ,PATH='/workspace/chicago/chicago/4d/work/node22/node_modules/node/bin:'+os.environ['PATH'],PW_EXECUTABLE='/usr/bin/chromium',SMOKE_VIEWPORT=viewport,SMOKE_STAGE='13',SMOKE_PORT=str(port))
command=['timeout','--kill-after=5s','600s','node','tools/smoke_renderer.mjs','--published']
log=w/('local-published-'+viewport+'-stage-13.log')
assert not log.exists(),'Preserve original attempts; do not overwrite'
start=datetime.datetime.now(datetime.timezone.utc).isoformat();clock=time.monotonic()
with log.open('wb') as stream:
    result=subprocess.run(command,cwd=qa,env=env,stdout=stream,stderr=subprocess.STDOUT)
raw=log.read_bytes()
r={'at':start,'checkout':q['head'],'tree':q['tree'],'viewport':viewport,'stage':13,'published':True,'command':command,'originalCapSeconds':600,'elapsedSeconds':time.monotonic()-clock,'exitCode':result.returncode,'log':str(log),'sha256':hashlib.sha256(raw).hexdigest(),'doesNotReplaceRequiredCI':True}
log.with_suffix('.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2),flush=True)
sys.exit(result.returncode)
