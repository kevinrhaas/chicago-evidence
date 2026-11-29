"""One authorized earlier-candidate doctor-garden browser diagnostic; original590s child cap."""
import datetime,hashlib,json,os,signal,subprocess,time
from pathlib import Path
W=Path('/workspace/work');out=W/'living-flora-preliminary-doctor-review'
assert not out.exists();out.mkdir()
helper=W/'living-flora-review.mjs'
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env.update(PATH='/workspace/work/node22/bin:'+env['PATH'],NODE_PATH='/workspace/work/node22/lib/node_modules',PW_EXECUTABLE='/workspace/work/pw-browsers/chromium-1194/chrome-linux/chrome')
cmd=['node',str(helper),'--repo',str(W/'living-flora'),'--site','/tmp/living-flora-published',
     '--head','465e548de4b47658b88e563a9ebed78e27b690a9','--tree','b05a50277c492cff664d753d4c4a7354b92906c6',
     '--year','1835','--viewport','desktop','--tiers','full','--seasons','summer','--stands','doctor-garden',
     '--capture','full:summer','--motion','off','--fire','off',
     '--label','Earlier b05a candidate diagnostic only; wind clock-wrap defect known and awaiting correction; not final release qualification',
     '--out',str(out)]
log=out/'run.log';receipt=out/'invocation.json'
q={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'command':cmd,'helper_sha256':hashlib.sha256(helper.read_bytes()).hexdigest(),'original_child_cap_seconds':590,'preliminary':True,'final_release_qualification':False,'complete':False}
receipt.write_text(json.dumps(q,indent=2)+'\n');started=time.monotonic();timed=False
with log.open('wb') as f:
 p=subprocess.Popen(cmd,cwd=W/'living-flora/chicago/4d',env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
 try:code=p.wait(timeout=590)
 except subprocess.TimeoutExpired:
  timed=True;os.killpg(p.pid,signal.SIGTERM)
  try:code=p.wait(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);code=p.wait()
q.update(complete=True,exit_code=code,timed_out=timed,seconds=round(time.monotonic()-started,2),completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),log_sha256=hashlib.sha256(log.read_bytes()).hexdigest())
receipt.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
print(log.read_text()[-10000:],flush=True)
raise SystemExit(0 if code==0 and not timed else 1)
