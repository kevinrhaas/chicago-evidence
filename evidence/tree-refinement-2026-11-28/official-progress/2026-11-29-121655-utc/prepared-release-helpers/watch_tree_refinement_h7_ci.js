const quote = s => "'" + s.replace(/'/g, "'\\''") + "'";
async function run(cmd, max=5500) {
  let r=await tools.exec_command({cmd,workdir:'/workspace/work',yield_time_ms:1000,max_output_tokens:max}), output=r.output;
  while(r.session_id) { r=await tools.write_stdin({session_id:r.session_id,chars:'',yield_time_ms:1000,max_output_tokens:max}); output+=r.output; }
  if(r.exit_code!==0) throw Error(output.slice(-2200));
  return output;
}
const command=`set -e
python -u index_tree_refinement_h7_ci.py > tree-refinement-h7-ci-index-driver.log
python -u plan_tree_refinement_h7_ci_retention.py > tree-refinement-h7-ci-plan-driver.log
python - <<'PY'
import json,pathlib
i=json.load(open('tree-refinement-h7-final-ci-index.json'));p=json.load(open('tree-refinement-h7-ci-retention-plan.json'));r=pathlib.Path('tree-refinement-h7-final-ci/grid')
print(json.dumps({'runs':{k:[v['status'],v['conclusion']] for k,v in i['runs'].items()},'need':[{'id':v['job_id'],'log':v['log']} for v in p['jobs'] if v['need_log']],'pending':sum(v['status']!='completed' for v in p['jobs']),'missing':i['missing_required_automatic'],'all_complete':all(v['status']=='completed' and v['conclusion']=='success' for v in i['runs'].values()) and all(v['status']=='completed' for v in i.get('retired_dispatch_runs',[])),'bad':[(k,v['conclusion']) for k,v in i['runs'].items() if v['status']=='completed' and v['conclusion']!='success'],'extras':i['unaccounted_dispatch_runs'],'retired':[(v['id'],v['status'],v['conclusion']) for v in i.get('retired_dispatch_runs',[])],'grid_id':i['runs'].get('standard_grid',{}).get('id'),'artifacts':{p.name:json.loads((p/'retention.json').read_text()).get('job_bound',False) for p in r.glob('*') if (p/'retention.json').exists()}}))
PY`;
for(let cycle=0;cycle<120;cycle++) {
  const p=JSON.parse((await run(command)).trim());
  for(let offset=0;offset<p.need.length;offset+=3) {
    const batch=p.need.slice(offset,offset+3);
    const results=await Promise.allSettled(batch.map(v=>tools.mcp__codex_apps__github_fetch_workflow_job_logs({repo_full_name:'kevinrhaas/chicago',job_id:v.id})));
    for(let j=0;j<batch.length;j++) {
      const result=results[j], raw=result.status==='fulfilled'?result.value.structuredContent?.content:undefined;
      if(typeof raw!=='string'||(result.status==='fulfilled'&&result.value.isError)) { notify({retry_log:batch[j].id}); continue; }
      const contents=raw.endsWith('\n')?raw.slice(0,-1):raw;
      await tools.apply_patch('*** Begin Patch\n*** Add File: '+batch[j].log+'\n'+contents.split('\n').map(x=>'+'+x).join('\n')+'\n*** End Patch');
    }
  }
  await run('python -u mirror_tree_refinement_h7_retained_logs.py',1000);
  let bound=Object.values(p.artifacts).filter(Boolean).length;
  if(bound<15) {
    const listed=await tools.mcp__codex_apps__github_fetch_workflow_run_artifacts({repo_full_name:'kevinrhaas/chicago',run_id:p.grid_id});
    if(listed.isError) throw Error('Artifact metadata unavailable');
    for(const artifact of listed.structuredContent.artifacts) {
      if(p.artifacts[artifact.name]) continue;
      let url=null;
      if(!(artifact.name in p.artifacts)) {
        const downloaded=await tools.mcp__codex_apps__github_download_workflow_artifact({repo_full_name:'kevinrhaas/chicago',artifact_id:artifact.id,file_name:artifact.name+'.zip'});
        if(downloaded.isError) throw Error('Artifact download unavailable');
        url=downloaded.structuredContent?.file_uri?.download_url;
        if(typeof url!=='string') throw Error('Unexpected artifact URI');
      }
      const body=JSON.stringify({artifact,download_url:url});
      const code='import json,sys;from retain_tree_refinement_h7_grid_artifact import retain;print(json.dumps(retain(json.loads(sys.argv[1]))))';
      const receipt=JSON.parse((await run('python -c '+quote(code)+' '+quote(body),1500)).trim());
      notify({artifact:receipt.name,job_bound:receipt.job_bound});
      if(receipt.job_bound) bound++;
    }
  }
  const statuses=Object.values(p.runs).reduce((counts,v)=>{const key=v[1]||v[0];counts[key]=(counts[key]||0)+1;return counts;},{});
  notify({cycle,pending_jobs:p.pending,new_logs:p.need.length,bound_artifacts:bound,bad:p.bad,extras:p.extras,retired:p.retired,run_counts:statuses});
  if(p.bad.length||p.extras.length) { text({stopped:'Inspect retained failure or reconcile an unaccounted dispatch.',bad:p.bad,extras:p.extras}); return; }
  if(p.all_complete&&!p.pending&&!p.missing.length&&bound===15) { text({complete:true}); return; }
  await new Promise(resolve=>setTimeout(resolve,55000));
}
text({stopped:'Observer window elapsed; resume from persisted receipts.'});
