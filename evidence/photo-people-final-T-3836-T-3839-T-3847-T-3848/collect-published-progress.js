async function collectPublishedProgress(){
 const app='/workspace/work/chicago-historical-photo-deployment/chicago/4d';
 const quote=s=>"'"+s.replaceAll("'","'\\''")+"'";
 const cmd="python3 - <<'PY'\nimport json\nfrom pathlib import Path\nw=Path('work/eye-realism');m=json.loads((w/'published-smoke-runs.json').read_text())\nprint(json.dumps([{'id':r['databaseId'],'stage':r['stage'],'viewport':r['viewport'],'head':r['head']}for r in m['runs']if r['conclusion']=='success'and not(w/f\"published-ci-{r['viewport']}-stage-{r['stage']}.json\").exists()]))\nPY";
 const list=await tools.exec_command({cmd,workdir:app,max_output_tokens:3000});if(list.exit_code!==0)throw Error(list.output);
 const rows=JSON.parse(list.output);if(!rows.length){text('No newly completed scopes to archive');return;}
 const jobs=await Promise.allSettled(rows.map(async r=>{const v=await tools.mcp__codex_apps__github_fetch({url:`https://api.github.com/repos/kevinrhaas/chicago/actions/runs/${r.id}/jobs?per_page=100&filter=all`});if(v.isError)throw Error(JSON.stringify(v));const d=JSON.parse(v.structuredContent.content),attempt=Math.max(...d.jobs.map(j=>j.run_attempt));return {...r,...d,allJobs:d.jobs,selectedRunAttempt:attempt,jobs:d.jobs.filter(j=>j.run_attempt===attempt)};}));
 const good=[];for(let i=0;i<jobs.length;i++){if(jobs[i].status==='rejected'){text({run:rows[i].id,error:String(jobs[i].reason)});continue;}good.push(jobs[i].value);}
 const meta=await tools.exec_command({cmd:'python3 work/eye-realism/record-published-job-metadata.py '+quote(JSON.stringify(good)),workdir:app,max_output_tokens:1000});if(meta.exit_code!==0)throw Error(meta.output);text(meta.output);
 const logs=await Promise.allSettled(good.map(async r=>{const job=r.jobs[0];if(job.conclusion!=='success')throw Error('Job not successful');const v=await tools.mcp__codex_apps__github_fetch_workflow_job_logs({repo_full_name:'kevinrhaas/chicago',job_id:job.id});if(v.isError)throw Error(JSON.stringify(v));return{job:job.id,log:v.structuredContent.content};}));
 for(let i=0;i<logs.length;i++){
  if(logs[i].status==='rejected'){text({run:good[i].id,error:String(logs[i].reason)});continue;}
  const{job,log}=logs[i].value;if(typeof log!=='string'||!log.endsWith('\n'))throw Error('Invalid decoded log');
  const p=app+`/work/eye-realism/remote-job-logs/job-${job}.log`;
  await tools.apply_patch(`*** Begin Patch\n*** Add File: ${p}\n${log.slice(0,-1).split('\n').map(s=>'+'+s).join('\n')}\n*** End Patch\n`);
  let utf8Bytes=0,codepoints=0;for(const ch of log){const n=ch.codePointAt(0);utf8Bytes+=n<128?1:n<2048?2:n<65536?3:4;codepoints++;}
  const v={utf8Bytes,codepoints,lineFeeds:log.split('\n').length-1,carriageReturns:log.split('\r').length-1,endsWithNewline:true};
  const check=await tools.exec_command({cmd:`python3 work/eye-realism/verify-patched-job-log.py ${job} ${quote(JSON.stringify(v))} >/dev/null\npython3 work/eye-realism/verify-published-ci-scope.py ${job}`,workdir:app,max_output_tokens:1400});text(check.output);if(check.exit_code!==0)throw Error('Scope qualification failed '+job);
 }
}
