// Observe the one already-accepted request, then prepare its actual new source.
// Never dispatch another lap, merge the PR, or claim old tests for the new head.
const quote = s => "'" + s.replace(/'/g, "'\\''") + "'";
async function run(cmd, max=2000) {
  let result=await tools.exec_command({cmd,workdir:'/workspace/work',yield_time_ms:1000,max_output_tokens:max});
  let output=result.output;
  while(result.session_id) {
    result=await tools.write_stdin({session_id:result.session_id,chars:'',yield_time_ms:1000,max_output_tokens:max});
    output+=result.output;
  }
  if(result.exit_code!==0)throw Error(output.slice(-2500));
  return output;
}
let observed;
for(let cycle=0;cycle<120;cycle++) {
  observed=JSON.parse(await run('python observe_tree_refinement_official_lap_retry.py'));
  if(observed.merged)throw Error('Unexpected already-merged state: inspect it before any action.');
  if(observed.head_changed||observed.run_status==='completed')break;
  if(cycle%2===0)notify({canonical_run:observed.run_id,status:observed.run_status,current_step:'Canonical Dev integration; no new source-bound release verdict yet.'});
  await new Promise(resolve=>setTimeout(resolve,20000));
}
if(!observed.head_changed) {
  if(observed.run_status==='completed'&&!observed.draft) {
    const draft=await tools.mcp__codex_apps__github_convert_pull_request_to_draft({repository_full_name:'kevinrhaas/chicago',pr_number:2443});
    if(draft.isError)throw Error('Inspect accepted draft transition.');
  }
  text({new_push:false,observation:observed});
  exit();
}
if(!/^[0-9a-f]{40}$/.test(observed.head))throw Error('Invalid observed commit.');
if(!observed.draft) {
  const draft=await tools.mcp__codex_apps__github_convert_pull_request_to_draft({repository_full_name:'kevinrhaas/chicago',pr_number:2443});
  if(draft.isError)throw Error('Inspect accepted draft transition.');
}
const lease=JSON.parse(await run('python -u take_tree_refinement_lap_after_official_push.py'));
notify({new_head:observed.head,draft_restored:true,new_own_lease:lease.lap});
await run('env -u GH_TOKEN -u GITHUB_TOKEN git -C tree-refinement-official-current fetch --quiet --no-write-fetch-head --refmap= origin '+quote(observed.head));
notify({stage:'Materializing the exact canonical tree in the private checkout'});
await run('python -u materialize_tree_refinement_official_tree.py '+quote(observed.head)+' > tree-refinement-official-final-checkout.log 2>&1');
for(let tries=0;tries<30;tries++) {
  const status=JSON.parse(await run('python observe_tree_refinement_official_lap_retry.py'));
  if(status.head!==observed.head)throw Error('Head changed again: reconcile live ownership/source before proceeding.');
  if(status.run_status==='completed') {
    if(status.conclusion!=='success')throw Error('Canonical job did not finish successfully: inspect its raw log.');
    observed=status;break;
  }
  if(tries===29)throw Error('Push is saved but canonical workflow completion still needs observation.');
  await new Promise(resolve=>setTimeout(resolve,2000));
}
if(observed.jobs.length!==1)throw Error('Inspect unexpected canonical job set.');
const job=observed.jobs[0];
const log=await tools.mcp__codex_apps__github_fetch_workflow_job_logs({repo_full_name:'kevinrhaas/chicago',job_id:job.id});
const raw=log.structuredContent?.content;
if(log.isError||typeof raw!=='string')throw Error('Canonical job log unavailable; do not fabricate provenance.');
await tools.apply_patch('*** Begin Patch\n*** Add File: /workspace/work/tree-refinement-official-final-lap-job.log\n'+raw.replace(/\n$/,'').split('\n').map(x=>'+'+x).join('\n')+'\n*** End Patch');
const pin=await run('python -u pin_tree_refinement_official_source.py '+quote(observed.head)+' '+observed.run_id+' '+job.id+' > tree-refinement-h7-source-pin.log 2>&1');
await run('python -u prepare_tree_refinement_h7_stock_proof.py > tree-refinement-h7-stock-proof.log 2>&1');
notify({stage:'Canonical source and upstream snow preservation verified; requesting fresh original release checks',head:observed.head});
await run('python -u dispatch_tree_refinement_h7_ci.py > tree-refinement-h7-push-dispatch-driver.log 2>&1');
await run('python -u index_tree_refinement_h7_ci.py > tree-refinement-h7-ci-index-driver.log 2>&1');
const preflight=await tools.exec_command({cmd:'python -u run_tree_refinement_h7_preflight.py preflight 2/32 > tree-refinement-h7-preflight-driver.log 2>&1',workdir:'/workspace/work',yield_time_ms:1000,max_output_tokens:1500});
if(preflight.exit_code!==undefined&&preflight.exit_code!==0)throw Error(preflight.output);
store('tree_refinement_h7_preflight_session',preflight.session_id??null);
await tools.apply_patch('*** Begin Patch\n*** Add File: /workspace/work/tree-refinement-h7-active-preflight-session.json\n+'+JSON.stringify({head:observed.head,session_id:preflight.session_id??null,foreground_command:'python -u run_tree_refinement_h7_preflight.py preflight 2/32',claim:'Running only; no preflight verdict yet.'})+'\n*** End Patch');
text({canonical_push_ready_for_release_qualification:true,head:observed.head,run_id:observed.run_id,job_id:job.id,preflight_session:preflight.session_id??null,all_nine_original_manual_requests_bound:true,next:'Launch H7 CI retention watcher; wait for actual preflight verdict, canonical published snapshot, fresh eight dated seasonal views, individually inspect all eight. No merge until every qualification and fresh guard pass.'});
