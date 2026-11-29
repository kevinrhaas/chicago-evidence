"""Diagnostic only: hold the departing page's frames while its pictures settle.

The real source and original harness remain untouched. A temporary copy runs
the same section3 assertions with the original590s outer cap. A diagnostic
success is not final release coverage and never bypasses a Native gate.
"""
import datetime,difflib,hashlib,json,os,re,signal,subprocess,time,sys
from pathlib import Path
from tree_refinement_h7_manual_source import load,W,R,A
p=load();source=A/'tools/smoke_renderer.mjs';original=source.read_text()
assert sys.argv[1:] in ([],['--retry-paths'])
stem='tree-refinement-h7-reload-hold-diagnostic'+('-retry1' if sys.argv[1:] else '')
folder=Path('/tmp')/stem;folder.mkdir(exist_ok=False)
# Reuse the existing screenshot instrument verbatim: wait for the already
# requested frame, then hold subsequent animation callbacks. Fetch, decode
# and worker promises continue; every original console/error listener stays.
start=original.index('  await page.evaluate(() => new Promise((done) => {',original.index('async function stillShot(page)'))
end=original.index('\n  try {',start)
hold=original[start:end].replace('await page.evaluate(', 'await p.evaluate(',1)
needle='async function settlePictureWork(p, filesOnWire) {\n  const from = Date.now();'
assert original.count(needle)==1
experiment=original.replace(needle,needle+'\n'+hold,1)
# The temporary copy imports the actual original tools. This only restores
# module/path resolution to the source location; no assertion is substituted.
resolved,imports_rebased=re.subn(r"(from\s+)(['\"])(\./[^'\"]+)\2",lambda m:m[1]+m[2]+(source.parent/m[3]).resolve().as_uri()+m[2],experiment)
assert imports_rebased==7,('Review temporary-copy path resolution',imports_rebased)
# Dynamic imports evaluated inside the browser keep their original HTTP-relative
# URLs. They are deliberately not rebased to Node's file:// module location.
here='const HERE = path.dirname(fileURLToPath(import.meta.url));'
assert resolved.count(here)==1
resolved=resolved.replace(here,'const HERE = '+json.dumps(str(source.parent))+';',1)
script=folder/'smoke_renderer_hold_diagnostic.mjs';script.write_text(resolved)
saved_script=W/(stem+'.mjs');assert not saved_script.exists();saved_script.write_text(resolved)
diff=''.join(difflib.unified_diff(original.splitlines(keepends=True),experiment.splitlines(keepends=True),fromfile='original-smoke-renderer',tofile='diagnostic-hold-before-settle'))
(W/(stem+'.patch')).write_text(diff)
env=dict(os.environ)
for key in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR','SMOKE_ROOT','SMOKE_YEAR','SMOKE_SHOTS'):env.pop(key,None)
env.update(PATH=str(W/'node22/bin')+':'+str(W/'vegetation-venv/bin')+':'+env['PATH'],NPM_CONFIG_PREFIX=str(W/'node22'),NODE_PATH=str(W/'node22/lib/node_modules'),PW_EXECUTABLE=str(W/'pw-browsers/chromium-1194/chrome-linux/chrome'),SMOKE_VIEWPORT='desktop',SMOKE_STAGE='3',SMOKE_TIMING='1')
log=W/(stem+'.log');receipt=W/(stem+'.json')
assert not log.exists() and not receipt.exists()
q={'source_head':p['head'],'source_tree':p['tree'],'original_harness_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
   'diagnostic_script':str(script),'diagnostic_script_saved':saved_script.name,'diagnostic_script_sha256':hashlib.sha256(script.read_bytes()).hexdigest(),
   'patch':stem+'.patch','source_modified':False,'final_release_coverage':False,
   'original_assertions_and_inner_caps_retained':True,'outer_cap_seconds':590,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
receipt.write_text(json.dumps({**q,'complete':False},indent=2)+'\n')
started=time.monotonic();timed_out=False
with log.open('wb') as out:
 child=subprocess.Popen(['node',str(script),'--published'],cwd=A,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
 try:code=child.wait(timeout=590)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(child.pid,signal.SIGTERM)
  try:code=child.wait(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
load();assert hashlib.sha256(source.read_bytes()).hexdigest()==q['original_harness_sha256']
q.update(complete=True,exit_code=code,timed_out=timed_out,seconds=round(time.monotonic()-started,2),log=log.name,log_sha256=hashlib.sha256(log.read_bytes()).hexdigest())
from vegetation_smoke_log_qualification import qualify_log
try:
 result=qualify_log(log.read_text(),'desktop','3');assert code==0 and not timed_out
 q.update(passed=True,original_section_verdict=result)
except Exception as error:q.update(passed=False,qualification_error=repr(error),whole_requested_body_completion_not_assumed=True)
receipt.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
