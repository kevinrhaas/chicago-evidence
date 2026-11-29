"""Audit the combined current Dev planting, original tree hunks and upstream ground trees."""
import datetime,hashlib,json,subprocess
from pathlib import Path
from tree_refinement_h6_source import load,W
old=load();prep=json.loads((W/'tree-refinement-h7-manual-working-preparation.json').read_text())
assert prep['canonical_prepare_complete'] and prep.get('metadata_normalization')
root=Path(prep['workspace']);dev=prep['dev'];tree=prep['candidate_tree']
def git(*args,raw=False):
 data=subprocess.check_output(['git',*args],cwd=root)
 return data if raw else data.decode().strip()
assert git('rev-parse','HEAD')==prep['from_head']
subprocess.run(['git','diff','--cached','--quiet',tree],cwd=root,check=True)
assert not git('diff','--name-only')
def delta(a,b,path):
 return [line for line in git('diff','--no-ext-diff','--unified=0',a,b,'--',path).splitlines()
         if (line.startswith(('+','-')) and not line.startswith(('+++','---'))) or line.startswith('Binary files ')]
owned=git('diff','--name-only',old['base'],old['head']).splitlines()
lib='chicago/4d/data/liberties.json';coverage='chicago/4d/docs/measurements/source_use_coverage.md';plant='chicago/4d/data/street_trees/1871.json'
libdoc='chicago/4d/docs/LIBERTIES.md'
old_doc=git('show',old['base']+':'+libdoc,raw=True);feature_doc=git('show',old['head']+':'+libdoc,raw=True)
up_doc_bytes=git('show',dev+':'+libdoc,raw=True);combined_doc=git('show',tree+':'+libdoc,raw=True)
assert feature_doc.startswith(old_doc)
owned_doc_addition=feature_doc[len(old_doc):]
# Git coalesced one of two leading blank lines at the insertion boundary. Require
# the entire upstream file and every byte of the four declarations themselves;
# accept exactly this one formatting difference, never a changed field/body.
assert owned_doc_addition.startswith(b'\n\n')
variants=[value for value in (owned_doc_addition,owned_doc_addition[1:]) if len(combined_doc)-len(up_doc_bytes)==len(value)]
assert len(variants)==1
merged_doc_addition=variants[0];at=combined_doc.find(merged_doc_addition)
assert at>=0 and combined_doc.count(merged_doc_addition)==1
assert combined_doc[:at]+combined_doc[at+len(merged_doc_addition):]==up_doc_bytes
differences=[name for name in owned if name not in (lib,coverage,plant,libdoc) and delta(old['base'],old['head'],name)!=delta(dev,tree,name)]
actual=git('diff','--name-only',dev,tree).splitlines()
diagnostic={'owned_hunk_differences':differences,'additional_files':sorted(set(actual)-set(owned)),
            'missing_files':sorted(set(owned)-set(actual)),'candidate_tree':tree,'dev':dev}
(W/'tree-refinement-h7-working-preservation-differences.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
assert not differences, differences
assert set(actual)==set(owned),diagnostic
def liberties(ref):
 value=json.loads(git('show',ref+':'+lib));return value,{row['id']:row for row in value['liberties']}
_,before_ids=liberties(old['base']);_,feature_ids=liberties(old['head']);up,up_ids=liberties(dev);value,combined=liberties(tree)
own={key:row for key,row in feature_ids.items() if key not in before_ids}
assert len(own)==4 and combined=={**up_ids,**own}
assert value['count']==len(combined)==up['count']+4
for key in value:
 if key not in ('count','liberties'):assert value[key]==up[key],key
a=git('show',dev+':'+coverage).splitlines();b=git('show',tree+':'+coverage).splitlines()
assert len(a)==len(b)
assert [(x,y) for x,y in zip(a,b) if x!=y]==[(f"| liberties (structured citations) | {up['count']} | 0 | 0 |",f"| liberties (structured citations) | {value['count']} | 0 | 0 |")]
up_doc=json.loads(git('show',dev+':'+plant));doc=json.loads(git('show',tree+':'+plant))
up_trees={row['id']:row for row in up_doc['trees']};trees={row['id']:row for row in doc['trees']}
assert set(trees)==set(up_trees) and len(trees)==6693
moved=[]
for key,row in trees.items():
 previous=up_trees[key]
 assert {k:v for k,v in row.items() if k not in ('e','n')}=={k:v for k,v in previous.items() if k not in ('e','n')},key
 if (row['e'],row['n'])!=(previous['e'],previous['n']):moved.append(key)
assert doc['summary']==up_doc['summary'] and doc['summary']=={'trees':6693,'young':1326,'ground_trees':24}
assert doc['ground_trees']==up_doc['ground_trees'] and doc['grounds']==up_doc['grounds']
for key in doc:
 if key not in ('trees','placement'):assert doc[key]==up_doc[key],key
assert doc['placement'].keys()==up_doc['placement'].keys()
for key in doc['placement']:
 if key!='note':assert doc['placement'][key]==up_doc['placement'][key],key
assert '(T-3740)' in doc['placement']['note']
accepted_extensions={'chicago/4d/renderers/web/js/street-trees.js','chicago/4d/tools/lay_1871_street_furniture.py',plant}
exact=[path for path in old['exact_preserved_files'] if path not in accepted_extensions]
for path in exact:assert git('show',old['head']+':'+path,raw=True)==(root/path).read_bytes(),path
q={'complete':True,'candidate_tree':tree,'dev':dev,'from_head':prep['from_head'],
   'original_feature_head':old['head'],'owned_files':owned,'all_original_functional_hunks_preserved':True,
   'exact_preserved_tree_files':exact,'accepted_upstream_extensions':sorted(accepted_extensions),
   'all_upstream_liberties_preserved':True,'own_liberties_preserved':sorted(own),
   'liberty_document_upstream_bytes_and_all_four_owned_declarations_preserved':True,
   'liberty_document_coalesced_leading_blank_lines':len(owned_doc_addition)-len(merged_doc_addition),
   'compiled_liberty_count':value['count'],'street_trees':6693,'young_street_trees':1326,
   'street_trees_relocated_against_current_dev':len(moved),'street_trees_removed':0,
   'ground_trees':24,'upstream_ground_tree_positions_and_cards_preserved':True,
   'renderer_tree_records':len(trees)+len(doc['ground_trees']),
   'no_application_commit_authored':git('rev-parse','HEAD')==prep['from_head'],
   'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-working-preservation.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps({key:value for key,value in q.items() if key not in ('owned_files','exact_preserved_tree_files')}),flush=True)
