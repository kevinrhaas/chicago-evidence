// Only the actual complete staged-source proof can authorize the guarded writer.
async function command(cmd) {
 let r=await tools.exec_command({cmd,workdir:'/workspace/work',yield_time_ms:1000,max_output_tokens:1600}),output=r.output;
 while(r.session_id) {r=await tools.write_stdin({session_id:r.session_id,chars:'',yield_time_ms:1000,max_output_tokens:1600});output+=r.output;}
 if(r.exit_code!==0)throw Error(output.slice(-2400)||'Inspect the retained driver log before any retry');
 return output;
}
for(let cycle=0;cycle<450;cycle++) {
 const result=JSON.parse((await command("python - <<'PY'\nimport json,pathlib\nw=pathlib.Path('/workspace/work');f=w/'tree-refinement-h9-working-native-qualification.json';p=w/'tree-refinement-h9-working-native-progress.json'\nq=json.loads(f.read_text()) if f.exists() else {};rows=json.loads(p.read_text())['parts'] if p.exists() else []\nprint(json.dumps({'complete':q.get('complete',False),'hard_failure':[r['part'] for r in rows if not r['passed'] and not (r['timed_out'] and int(r['part'].split('/')[1])<32)],'authored_exists':(w/'tree-refinement-h9-authored-document.json').exists()}))\nPY")).trim());
 if(result.hard_failure.length)throw Error('Inspect actual H9 Native failures: '+result.hard_failure.join(', '));
 if(result.authored_exists)throw Error('Reconcile actual authored receipt/local HEAD/remote before retrying a writer');
 if(result.complete) {
  await command('python -u commit_tree_refinement_h9_qualified_document.py > tree-refinement-h9-qualified-document-writer-driver.log 2>&1');
  await command('python -u save_tree_refinement_official_progress.py > tree-refinement-h9-native-and-document-evidence-driver.log 2>&1');
  text({actual_h9_native_complete_and_document_pushed:true,canonical_refresh_and_final_release_required:true});return;
 }
 await new Promise(resolve=>setTimeout(resolve,20000));
}
text({observer_window_ended:true,scope:'Read actual persisted H9 Native and authored state before resuming. No result is invented.'});
