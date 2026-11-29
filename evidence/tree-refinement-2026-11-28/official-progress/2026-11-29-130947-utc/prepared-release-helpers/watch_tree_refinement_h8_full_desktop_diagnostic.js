async function run(cmd,max=2000) {
 let r=await tools.exec_command({cmd,workdir:'/workspace/work',yield_time_ms:1000,max_output_tokens:max}),output=r.output;
 while(r.session_id){r=await tools.write_stdin({session_id:r.session_id,chars:'',yield_time_ms:1000,max_output_tokens:max});output+=r.output;}
 if(r.exit_code!==0)throw Error(output.slice(-2500));return output;
}
for(let cycle=0;cycle<180;cycle++) {
 const state=JSON.parse((await run('python observe_tree_refinement_h8_full_desktop_diagnostic.py')).trim());
 if(state.status==='completed') {
  for(const job of state.jobs) {
   if(job.status!=='completed')throw Error('Reconcile completed-run jobs');
   const r=await tools.mcp__codex_apps__github_fetch_workflow_job_logs({repo_full_name:'kevinrhaas/chicago',job_id:job.id});
   const raw=r.structuredContent?.content;
   if(r.isError||typeof raw!=='string')throw Error('Retry retention only; never dispatch another diagnostic');
   const body=raw.endsWith('\n')?raw.slice(0,-1):raw;
   await tools.apply_patch('*** Begin Patch\n*** Add File: /workspace/work/tree-refinement-h8-full-desktop1to4-diagnostic-job-'+job.id+'.log\n'+body.split('\n').map(s=>'+'+s).join('\n')+'\n*** End Patch');
  }
  text(JSON.parse((await run('python qualify_tree_refinement_h8_full_desktop_diagnostic.py',4500)).trim()));return;
 }
 if(cycle%3===0)notify({h8_supporting_full_desktop_diagnostic:state.run_id,status:state.status,jobs:state.jobs,final_release_coverage:false});
 await new Promise(resolve=>setTimeout(resolve,20000));
}
text({observer_paused:true,scope:'Accepted H8 diagnostic remains persisted; resume retention without a duplicate dispatch.'});
