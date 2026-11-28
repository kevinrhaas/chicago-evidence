"""Bind selected actually inspected H3 screenshots to their original case receipts."""
import datetime,hashlib,json
from pathlib import Path
from tree_refinement_h3_source import load,W
p=load();qfile=W/'tree-refinement-h3-final-visual-qualification.json';q=json.loads(qfile.read_text())
assert q['complete'] and q['head']==p['head'] and q['completed_views']==40
inspection=json.loads((W/'tree-refinement-h3-inspected-images.json').read_text())
assert inspection['head']==p['head'] and inspection['source_tree']==p['tree']
inspected={x['sha256']:x for x in inspection['images']}
choices=[(str(y),'desktop',season,None) for y in (1812,1835,1871,1904) for season in ('summer','winter')]
choices += [('1871','desktop',s,None) for s in ('spring','fall')]
choices += [('1871','mobile',s,None) for s in ('summer','winter')]
choices += [('1871',vp,'winter','street_entrance') for vp in ('desktop','mobile')]
rows=[]
for year,vp,season,stand in choices:
 folder=W/'tree-refinement-h3-current-visuals'/(f'{year}-{vp}-full'+('-street-entrance' if stand else ''))
 receipt=json.loads((folder/'receipt.json').read_text());assert receipt['complete'] and receipt['head']==p['head']
 data=json.loads((folder/f'after-{year}-{vp}.json').read_text());chosen=[x for x in data if x['season']==season];assert len(chosen)==1
 path=folder/chosen[0]['image'];h=hashlib.sha256(path.read_bytes()).hexdigest();assert receipt['images'][path.name]==h
 assert h in inspected, ('Image has not been visually inspected',str(path))
 rows.append({'path':str(path),'sha256':h,'year':year,'viewport':vp,'season':season,'stand':stand or chosen[0].get('stand'),'head':p['head'],'inspection':inspected[h]})
out={'complete':True,'head':p['head'],'source_tree':p['tree'],'inspected_current_views':rows,
     'prior_review':'tree-refinement-final-manual-visual-review.json','prior_review_head':p['previous_qualified_head'],
     'scope':'Selected H3 views inspected visually. The full H3 machine-checked grid has 40 current-source views across every year and season at both viewports, plus entrances. Historical H2 all-tier diagnostics remain separately identified; no photographic-match or real-device timing claim.',
     'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h3-final-manual-visual-review.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'complete':True,'head':p['head'],'inspected_current_views':len(rows)}))
