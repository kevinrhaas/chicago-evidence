"""Run the unchanged failing stock section locally under the original foreground cap."""
import datetime,hashlib,json,os,re,signal,subprocess,time
from pathlib import Path
from tree_refinement_h6_source import load,W,R,A
p=load();env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env.update(PATH='/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+env['PATH'],NODE_PATH='/workspace/work/node22/lib/node_modules',PW_EXECUTABLE='/workspace/work/pw-browsers/chromium-1194/chrome-linux/chrome',SMOKE_VIEWPORT='desktop',SMOKE_STAGE='3')
log=W/'tree-refinement-h6-stage3-local-diagnostic.log';receipt=W/'tree-refinement-h6-stage3-local-diagnostic.json';assert not log.exists() and not receipt.exists()
build=json.loads((R/'site/4d/build.json').read_text());assert build['version']==p['head'][:10]
start=time.monotonic();timed_out=False
with log.open('wb') as out:
 child=subprocess.Popen(['node','tools/smoke_renderer.mjs','--published'],cwd=A,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
 try:code=child.wait(timeout=590)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(child.pid,signal.SIGTERM)
  try:code=child.wait(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
raw=log.read_text(errors='replace');footer=re.findall(r'^(\d+) passed, (\d+) failed\s*$',raw,re.M);load()
q={'complete_section_verdict':not timed_out and len(footer)==1,'passed':code==0 and len(footer)==1 and int(footer[0][1])==0,'head':p['head'],'source_tree':p['tree'],'viewport':'desktop','stage':3,'published':True,'exit_code':code,'timed_out':timed_out,'original_foreground_cap_s':590,'elapsed_s':round(time.monotonic()-start,2),'footer':footer,'log':str(log),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'scope':'Diagnostic of the original stage 3 body. No assertion, invocation, scene default, timeout or CPU alias is weakened. This does not qualify later Dev.','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
receipt.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q))
