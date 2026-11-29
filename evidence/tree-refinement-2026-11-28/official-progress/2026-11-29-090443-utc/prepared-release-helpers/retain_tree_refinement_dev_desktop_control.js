async function command(cmd) {
 let r=await tools.exec_command({cmd,workdir:'/workspace/work',yield_time_ms:1000,max_output_tokens:1800}),out=r.output;
 while(r.session_id){r=await tools.write_stdin({session_id:r.session_id,chars:'',yield_time_ms:1000,max_output_tokens:1800});out+=r.output;}
 if(r.exit_code!==0)throw Error(out.slice(-2000));return out;
}
let terminal=false;
for(let cycle=0;cycle<50;cycle++) {
 const r=JSON.parse(await command("python -c 'import json;from vegetation_github_api_read import read;r=read(\"repos/kevinrhaas/chicago/actions/runs/46235871121\");print(json.dumps({k:r[k] for k in (\"id\",\"status\",\"conclusion\",\"head_sha\")}))'"));
 if(r.status==='completed'){terminal=true;break;}
 await new Promise(resolve=>setTimeout(resolve,40000));
}
if(!terminal){text({control_still_running:46235871121,no_pass_claimed:true});exit();}
const logged=await tools.mcp__codex_apps__github_fetch_workflow_job_logs({repo_full_name:'kevinrhaas/chicago',job_id:141261666391});
const raw=logged.structuredContent?.content;if(logged.isError||typeof raw!=='string')throw Error('Original terminal control log unavailable');
await tools.apply_patch('*** Begin Patch\n*** Add File: /workspace/work/tree-refinement-dev-desktop1to4-control-job.log\n'+raw.replace(/\n$/,'').split('\n').map(x=>'+'+x).join('\n')+'\n*** End Patch');
const result=await command(String.raw`python - <<'PY'
import datetime,hashlib,json
from pathlib import Path
from vegetation_github_api_read import read
from vegetation_smoke_log_qualification import qualify_log
r=read('repos/kevinrhaas/chicago/actions/runs/46235871121');j=read('repos/kevinrhaas/chicago/actions/jobs/141261666391')
assert r['status']==j['status']=='completed' and r['head_sha']==j['head_sha']=='948008ab13a1c8735546cd99bb4ef30951f75532'
Path('tree-refinement-dev-desktop1to4-control-job.json').write_text(json.dumps(j,indent=2)+'\n')
log=Path('tree-refinement-dev-desktop1to4-control-job.log');q={'run_id':r['id'],'job_id':j['id'],'source_head':r['head_sha'],'conclusion':r['conclusion'],'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'feature_release_coverage':False,'purpose':'Matching original accepted Dev desktop1-4 diagnostic control','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
try:
 verdict=qualify_log(log.read_text(),'desktop','1-4');assert r['conclusion']==j['conclusion']=='success'
 q.update(passed=True,original_complete_verdict=verdict)
except Exception as e:q.update(passed=False,qualification_error=repr(e),whole_requested_body_completion_not_assumed=True)
Path('tree-refinement-dev-desktop1to4-control-result.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q))
PY`);
notify(JSON.parse(result));text({diagnostic_control_retained:true,run_id:46235871121});
