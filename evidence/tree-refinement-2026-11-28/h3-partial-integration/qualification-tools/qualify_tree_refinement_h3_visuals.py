"""Require the full current-head seasonal rectangle and entrance views."""
import datetime,hashlib,json
from pathlib import Path
from PIL import Image
from tree_refinement_h3_source import load,W
p=load();root=W/'tree-refinement-h3-current-visuals';binding=json.loads((W/'tree-refinement-h3-current-published-source.json').read_text())
assert binding['head']==p['head'] and binding['source_tree']==p['tree']
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
for path,h in binding['published_sha256'].items():assert sha(Path(binding['path'])/path)==h,path
expected=[(str(year),vp,tier,None) for year in (1812,1835,1871,1904) for vp in ('desktop','mobile') for tier in ('full',)]
expected += [('1871',vp,'full','street_entrance') for vp in ('desktop','mobile')]
priorfile=W/'tree-refinement-final-visual-qualification.json'
prior=json.loads(priorfile.read_text());assert prior['complete'] and prior['head']==p['previous_qualified_head'] and prior['completed_views']==104 and prior['all4years_all4seasons_all3tiers_both_viewports']
old=json.loads((W/'tree-refinement-final-source.json').read_text())
for path in p['exact_preserved_files']:
 if '/renderers/web/js/' in path or path=='chicago/4d/data/street_trees/1871.json':assert old['source_sha256'][path]==p['source_sha256'][path],path
assert p['own_main_patch_preserved']
missing=[];cases=[];dates={};invocations=0
for year,vp,tier,stand in expected:
 folder=root/(f'{year}-{vp}-{tier}'+('-street-entrance' if stand else ''))
 if not (folder/'receipt.json').exists():missing.append(folder.name);continue
 r=json.loads((folder/'receipt.json').read_text());assert r['complete'] and r['exit_code']==0 and not r['timed_out'],folder.name
 assert r['head']==p['head'] and r['source_tree']==p['tree'] and r['year']==year and r['viewport']==vp and r['tier']==tier
 assert sha(r['log'])==r['log_sha256'];rows=json.loads((folder/f'after-{year}-{vp}.json').read_text())
 assert len(rows)==4 and {x['season'] for x in rows}=={'spring','summer','fall','winter'}
 assert r['rows']==4 and len(r['images'])==4
 if r.get('partitioned'):
  covered=[];original=[]
  assert len(r['parts'])==r['successful_invocations']==2
  for part in r['parts']:
   partfile=folder/part['receipt'];assert sha(partfile)==part['receipt_sha256']
   pr=json.loads(partfile.read_text());assert pr['complete'] and pr['exit_code']==0 and not pr['timed_out']
   assert pr['foreground_cap_s']==590 and pr['head']==p['head'] and pr['source_tree']==p['tree']
   assert pr['year']==year and pr['viewport']==vp and pr['tier']==tier and pr['seasons']==part['seasons']
   assert pr['official_qa_sha256']==r['official_qa_sha256'] and pr['qa_fixture_sha256']==r['qa_fixture_sha256']
   assert sha(partfile.parent/'run.log')==pr['log_sha256']
   data=json.loads((partfile.parent/f'after-{year}-{vp}.json').read_text())
   assert len(data)==pr['rows']==len(pr['images'])==len(part['seasons'])==2
   assert {x['season'] for x in data}==set(part['seasons'])
   for item in data:
    assert sha(partfile.parent/item['image'])==pr['images'][Path(item['image']).name]
    original.append({**item,'image':str(partfile.parent.relative_to(folder)/item['image'])})
   covered.extend(part['seasons'])
  assert len(covered)==4 and set(covered)=={'spring','summer','fall','winter'} and original==rows
  invocations+=2
 else:invocations+=1
 for x in rows:
  assert x['year']==year and x['viewport']==vp and x['detail']==tier and not x['errors']
  assert x['sunDate'].startswith(year+'-');dates.setdefault(year,{}).setdefault(x['season'],set()).add(x['sunDate'])
  image=folder/x['image'];assert sha(image)==r['images'][image.name]
  with Image.open(image) as im:assert im.size==((1280,800) if vp=='desktop' else (390,780))
  if year=='1871':
   a=x['contextAudit'];assert a['recordedContext']==a['handedOff']==a['grownContext']==3543
   assert a['currentStreetRecords']==6693 and a['portableContextMeshes']==0 and not a['oldPumpingTreeStillPresent']
   assert x['stand']==(stand or 'water_tower')
 cases.append({'case':folder.name,'head':r['head'],'source_tree':r['source_tree'],'views':4,'errors':0,'receipt_sha256':sha(folder/'receipt.json'),'elapsed_s':r['elapsed_s']})
for year,byseason in dates.items():
 for season,values in byseason.items():assert len(values)==1,(year,season,values)
negatives=[]
for file in (W/'tree-refinement-h3-visual-negatives').glob('*/receipt.json'):
 negative=json.loads(file.read_text());assert not negative['complete']
 assert sha(file.parent/'run.log')==negative['log_sha256']
 negatives.append({'receipt':str(file),'sha256':sha(file),'retained_log':str(file.parent/'run.log'),'head':negative['head'],'timed_out':negative['timed_out'],'included_in_positive_coverage':False})
out={'complete':not missing and len(cases)==10,'head':p['head'],'source_tree':p['tree'],'published_binding':'tree-refinement-h3-current-published-source.json','expected_cases':10,'expected_views':40,'completed_cases':len(cases),'successful_bounded_invocations':invocations,'completed_views':len(cases)*4,'missing':missing,'all4years_all4seasons_full_both_viewports':not missing,'entrance_views':8 if not missing else None,'view_dates':{y:{s:next(iter(v)) for s,v in d.items()} for y,d in dates.items()},'cases':cases,'retained_incomplete_attempts':negatives,'prior_all_tier_diagnostic':{'head':prior['head'],'source_tree':prior['source_tree'],'views':104,'qualification':str(priorfile),'sha256':sha(priorfile),'scope':'Historical H2 diagnostics only; never counted as H3 views. Tree modules and the own Main date/rebuild patch survive unchanged, and H3 has fresh Native, full smoke and stock qualification.'},'scope':'Published fixed-camera visual, shader and layout diagnostics only. Stock CI qualifies timing and memory separately. Earlier diagnostics and incomplete attempts are excluded from current-source coverage. Complete season partitions are explicitly bound where used.','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h3-final-visual-qualification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('cases','view_dates')}))
raise SystemExit(0 if out['complete'] else 1)
