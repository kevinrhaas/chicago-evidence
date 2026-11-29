"""Prove the manual merge retains tree changes and every upstream declaration."""
import datetime,gzip,hashlib,json,subprocess
from pathlib import Path
from tree_refinement_h4_source import load,W,R
p=load();prep=json.loads((W/'tree-refinement-h5-manual-working-preparation.json').read_text());assert prep['canonical_prepare_complete']
root=Path(prep['workspace']);tree=prep['candidate_tree'];dev=prep['dev']
def git(*args,raw=False):
 data=subprocess.check_output(['git',*args],cwd=root)
 return data if raw else data.decode().strip()
subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',tree],cwd=root,check=True)
subprocess.run(['git','--no-optional-locks','diff','--quiet'],cwd=root,check=True)
def delta(a,b,path):
 return [s for s in git('diff','--no-ext-diff','--unified=0',a,b,'--',path).splitlines() if (s.startswith(('+','-')) and not s.startswith(('+++','---'))) or s.startswith('Binary files ')]
owned=git('diff','--name-only',p['base'],p['head']).splitlines();lib='chicago/4d/data/liberties.json';report='chicago/4d/docs/measurements/source_use_coverage.md'
repair=json.loads((W/'tree-refinement-h5-native-setup-metadata-repair.json').read_text())
containers=[r['path'] for r in repair['restored_semantically_identical_generated_containers'] if r['path'].endswith('.gz')]
for path in containers:
 payloads=[gzip.decompress(git('show',ref+':'+path,raw=True)) for ref in (p['base'],p['head'],dev,tree)]
 assert all(v==payloads[0] for v in payloads),path
for path in owned:
 if path not in (lib,report,*containers):assert delta(p['base'],p['head'],path)==delta(dev,tree,path),path
old=json.loads(git('show',p['base']+':'+lib));feature=json.loads(git('show',p['head']+':'+lib));up=json.loads(git('show',dev+':'+lib));combined=json.loads(git('show',tree+':'+lib))
byid=lambda d:{v['id']:v for v in d['liberties']}
oldids=byid(old);own={k:v for k,v in byid(feature).items() if k not in oldids};merged=byid(combined);upids=byid(up)
assert len(own)==4 and all(merged[k]==v for k,v in own.items())
assert all(merged[k]==v for k,v in upids.items()) and set(merged)==set(upids)|set(own)
assert combined['count']==len(merged)==up['count']+4
before_report=git('show',dev+':'+report).splitlines();after_report=git('show',tree+':'+report).splitlines()
assert len(before_report)==len(after_report)
changes=[(x,y) for x,y in zip(before_report,after_report) if x!=y]
assert changes==[(f"| liberties (structured citations) | {up['count']} | 0 | 0 |",f"| liberties (structured citations) | {combined['count']} | 0 | 0 |")]
for k in combined:
 if k not in ('count','liberties'):assert combined[k]==up[k],k
for path in p['exact_preserved_files']:
 assert git('show',p['head']+':'+path,raw=True)==(root/path).read_bytes(),path
tools=['smoke_renderer.mjs','measure_still_frame.mjs','still_frame_ceilings.json','measure_memory.mjs','memory_ceilings.json','measure_walk_frames.mjs','check_upload_release.mjs']
for name in tools:
 path='chicago/4d/tools/'+name;assert git('rev-parse',p['head']+':'+path)==git('rev-parse',tree+':'+path),path
q={'complete':True,'feature_head':p['head'],'feature_tree':p['tree'],'dev':dev,'candidate_tree':tree,'workspace':str(root),'owned_files':owned,'all_functional_owned_changes_preserved':True,'generated_liberty_counts_updated_by_four':True,'gzip_metadata_only_deltas_omitted_with_all_four_uncompressed_payloads_identical':containers,'exact_preserved_tree_files':p['exact_preserved_files'],'all_upstream_liberties_preserved':True,'own_liberties_preserved':sorted(own),'compiled_liberty_count':combined['count'],'original_measuring_tools_and_limits_unchanged':tools,'no_application_commit_authored_yet':git('rev-parse','HEAD')==p['head'],'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h5-working-preservation.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k not in ('owned_files','exact_preserved_tree_files','original_measuring_tools_and_limits_unchanged')}))
