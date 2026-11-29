for(let cycle=0;cycle<180;cycle++) {
 let result=await tools.exec_command({cmd:'python /workspace/work/observe_tree_refinement_official_lap_retry.py',yield_time_ms:1000,max_output_tokens:2500});
 let output=result.output;
 while(result.session_id){result=await tools.write_stdin({session_id:result.session_id,chars:'',yield_time_ms:1000,max_output_tokens:2500});output+=result.output;}
 if(result.exit_code!==0)throw Error('Inspect official lap observation before continuing');
 const r=JSON.parse(output);
 if(r.merged) { text({unexpected_merged_state:r});return; }
 if(r.head_changed||r.run_status==='completed') {
  if(!r.draft){const draft=await tools.mcp__codex_apps__github_convert_pull_request_to_draft({repository_full_name:'kevinrhaas/chicago',pr_number:2443});if(draft.isError)throw Error('Restore draft after the lap; inspect accepted mutation');}
  if(r.head_changed) {
   let take=await tools.exec_command({cmd:'python -u /workspace/work/take_tree_refinement_lap_after_official_push.py',yield_time_ms:1000,max_output_tokens:1600});
   while(take.session_id)take=await tools.write_stdin({session_id:take.session_id,chars:'',yield_time_ms:1000,max_output_tokens:1600});
   if(take.exit_code!==0)throw Error('Inspect lap ownership; never steal a marker');
   text({official_push_observed:true,head:r.head,draft_restored:true,new_own_lap:take.output});
  } else text({official_run_complete_without_push:r});
  return;
 }
 if(cycle%2===0)notify({official_lap:r.run_id,status:r.run_status,jobs:r.jobs});
 await new Promise(resolve=>setTimeout(resolve,20000));
}
text({observer_paused:true,scope:'Official request remains persisted; inspect actual run and PR before retrying.'});
