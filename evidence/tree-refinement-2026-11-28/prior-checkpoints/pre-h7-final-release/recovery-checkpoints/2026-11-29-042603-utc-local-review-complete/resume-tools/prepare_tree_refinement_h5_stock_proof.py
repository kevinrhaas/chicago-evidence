"""Bind the new source to the original six stock measuring tools and policies."""
import datetime,hashlib,json,subprocess
from tree_refinement_h5_source import load,W,R
p=load();old=json.loads((W/'tree-refinement-final-integration-proof.json').read_text())
rows=[]
for row in old['unchanged_stock_policy_files']:
 data=(R/row['path']).read_bytes()
 original=subprocess.check_output(['git','show',old['original_policy_reference']+':'+row['path']],cwd=R)
 assert data==original and hashlib.sha256(data).hexdigest()==row['unchanged_sha256'],row['path']
 rows.append(row)
out={'complete':True,'repo':str(R),'final_head':p['head'],'final_tree':p['tree'],
     'native_candidate_tree':old['native_candidate_tree'],'current_ci_native_qualification':'tree-refinement-h5-final-native-qualification.json',
     'previous_h2_local_native_qualification':'tree-refinement-current-native-qualification.json',
     'original_policy_reference':old['original_policy_reference'],'unchanged_stock_policy_files':rows,
     'scope':'The historical native_candidate_tree is used only for the existing original-policy byte comparison. H5 Native is qualified independently from its actual eight CI checkouts. No old Native pass or old stock measurement is relabelled as H5.',
     'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h5-final-integration-proof.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'complete':True,'head':p['head'],'source_tree':p['tree'],'unchanged_policy_files':len(rows)}))
