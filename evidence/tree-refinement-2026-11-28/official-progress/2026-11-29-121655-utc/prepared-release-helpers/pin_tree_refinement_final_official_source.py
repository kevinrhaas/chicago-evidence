"""Pin actual canonical refresh commits after the Native-qualified manual source.

Argument: a JSON file with from_manual_head and links [{head,run_id,job_id,job_log}].
Every link must bind an actual original completed job log and real commit parents.
No expected prepared tree or local-before-automation Native verdict is invented.
"""
import datetime,gzip,hashlib,io,json,os,re,subprocess,sys
from pathlib import Path
from tree_refinement_h9_manual_source import load as manual_load,W
from tree_refinement_official_provenance import verify
from vegetation_github_api_read import read
from vegetation_exact_note_folds import verify_folds

manual=manual_load();R=W/'tree-refinement-latest-release'
specfile=Path(sys.argv[1]);assert specfile.parent in (Path('.'),W)
spec=json.loads(specfile.read_text());assert spec['from_manual_head']==manual['head'] and spec['links']
env=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(name,None)
env['PATH']=str(W/'node22/bin')+':'+env['PATH']
def git(*args,raw=False):
 data=subprocess.check_output(['git',*args],cwd=R,env=env)
 return data if raw else data.decode().strip()
def digest(file):return hashlib.sha256(Path(file).read_bytes()).hexdigest()
head=spec['links'][-1]['head'];assert git('rev-parse','HEAD')==head
assert not git('--no-optional-locks','status','--porcelain')
pr=read('repos/kevinrhaas/chicago/pulls/2443');assert pr['draft'] and not pr['merged'] and pr['head']['sha']==head
s=json.loads((W/'tree-refinement-state.json').read_text())
assert s['lap_owned'] and git('ls-remote','origin',s['lap_marker_ref']).split()[0]==s['lap_marker_oid']
chain=[];previous=manual['head']
for row in spec['links']:
 current=row['head'];assert len(current)==40 and all(c in '0123456789abcdef' for c in current)
 run_id=int(row['run_id']);job_id=int(row['job_id']);logfile=row['job_log'];assert Path(logfile).name==logfile
 run=read(f'repos/kevinrhaas/chicago/actions/runs/{run_id}');job=read(f'repos/kevinrhaas/chicago/actions/jobs/{job_id}')
 runfile=f'tree-refinement-h7-final-canonical-run-{run_id}.json';jobfile=f'tree-refinement-h7-final-canonical-job-{job_id}.json'
 for name,value in ((runfile,run),(jobfile,job)):(W/name).write_text(json.dumps(value,indent=2)+'\n')
 parents=git('show','-s','--format=%P',current).split();assert len(parents)==2 and parents[0]==previous
 chain.append({'from_head':previous,'head':current,'tree':git('rev-parse',current+'^{tree}'),'base':parents[1],
               'run_id':run_id,'job_id':job_id,'run_record':runfile,'job_record':jobfile,'job_log':logfile,
               'records_sha256':{name:digest(W/name) for name in (runfile,jobfile,logfile)}})
 previous=current
base=chain[-1]['base'];tree=chain[-1]['tree']
live=git('ls-remote','origin','refs/heads/dev').split()[0]
subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin',live],cwd=R,env=env,check=True)
folds=verify_folds(R,base,live) # A later functional Dev change requires another real refresh.
record={'complete':True,'method':'canonical .github/steward/pr-lap.sh','previous_head':manual['head'],
        'head':head,'tree':tree,'base':base,'chain':chain,'live_dev_at_pin':live,'later_exact_folds':folds,
        'no_local_before_automation_commit_pass_claimed':True,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
recordname='tree-refinement-h7-official-integration.json';assert not (W/recordname).exists()
(W/recordname).write_text(json.dumps(record,indent=2)+'\n');verify(R,W,recordname)
def delta(a,b,name):
 return [line for line in git('diff','--no-ext-diff','--unified=0',a,b,'--',name).splitlines()
         if (line.startswith(('+','-')) and not line.startswith(('+++','---'))) or line.startswith('Binary files ')]
lib='chicago/4d/data/liberties.json';coverage='chicago/4d/docs/measurements/source_use_coverage.md';libdoc='chicago/4d/docs/LIBERTIES.md'
owned=manual['owned_files']
for name in owned:
 if name not in (lib,coverage,libdoc):assert delta(manual['base'],manual['head'],name)==delta(base,head,name),name
def byid(ref):
 data=json.loads(git('show',ref+':'+lib));return data,{row['id']:row for row in data['liberties']}
_,prior=byid(manual['base']);_,feature=byid(manual['head']);up,upids=byid(base);combined,ids=byid(head)
own={key:value for key,value in feature.items() if key not in prior}
assert len(own)==4 and ids=={**upids,**own} and combined['count']==len(ids)==up['count']+4
for key in combined:
 if key not in ('count','liberties'):assert combined[key]==up[key],key
old=json.loads((W/'tree-refinement-h6-source.json').read_text())
old_base_doc=git('show',old['base']+':'+libdoc,raw=True);old_feature_doc=git('show',old['head']+':'+libdoc,raw=True)
assert old_feature_doc.startswith(old_base_doc);addition=old_feature_doc[len(old_base_doc):].lstrip(b'\n')
up_doc=git('show',base+':'+libdoc,raw=True);new_doc=git('show',head+':'+libdoc,raw=True)
variants=[b'\n'*n+addition for n in range(3) if len(new_doc)-len(up_doc)==len(addition)+n]
assert len(variants)==1;added=variants[0];at=new_doc.find(added)
assert at>=0 and new_doc.count(added)==1 and new_doc[:at]+new_doc[at+len(added):]==up_doc
a=git('show',base+':'+coverage).splitlines();b=git('show',head+':'+coverage).splitlines()
assert len(a)==len(b) and [(x,y) for x,y in zip(a,b) if x!=y]==[(f"| liberties (structured citations) | {up['count']} | 0 | 0 |",f"| liberties (structured citations) | {combined['count']} | 0 | 0 |")]
for name in manual['exact_preserved_files']:
 assert git('show',manual['head']+':'+name,raw=True)==(R/name).read_bytes(),name
for name in manual['accepted_upstream_extensions']:
 assert git('show',manual['head']+':'+name,raw=True)==(R/name).read_bytes(),name
extras=set(git('diff','--name-only',base,head).splitlines())-set(owned);equivalent=[]
for name in sorted(extras):
 old_bytes=git('show',base+':'+name,raw=True);new_bytes=(R/name).read_bytes()
 if name.endswith('.gz'):assert gzip.decompress(old_bytes)==gzip.decompress(new_bytes),name;kind='identical uncompressed bytes'
 elif name.endswith('.xlsx'):
  import openpyxl
  a=openpyxl.load_workbook(io.BytesIO(old_bytes),read_only=True,data_only=False);b=openpyxl.load_workbook(io.BytesIO(new_bytes),read_only=True,data_only=False)
  assert a.sheetnames==b.sheetnames,name
  for sheet in a.sheetnames:assert (a[sheet].max_row,a[sheet].max_column,list(a[sheet].values))==(b[sheet].max_row,b[sheet].max_column,list(b[sheet].values)),(name,sheet)
  a.close();b.close();kind='identical workbook sheets, dimensions, values and formulas'
 else:raise AssertionError('Review unexpected non-feature canonical delta: '+name)
 equivalent.append({'path':name,'equivalence':kind,'base_sha256':hashlib.sha256(old_bytes).hexdigest(),'head_sha256':hashlib.sha256(new_bytes).hexdigest()})
counter="import fs from'node:fs';import{declaredSteps}from'./tools/measure_step_isolation.mjs';console.log(declaredSteps(fs.readFileSync('tools/check.sh','utf8')).length)"
ordinary=int(subprocess.check_output(['node','--input-type=module','-e',counter],cwd=R/'chicago/4d',env=env,text=True))
shared=len(re.findall(r'^every_part (?:step|selftest) ',(R/'chicago/4d/tools/check.sh').read_text(),re.M))
paths=set(manual['source_sha256'])|set(manual['source_absent'])|set(git('diff','--name-only',manual['head'],head).splitlines())
present=sorted(name for name in paths if (R/name).is_file());absent=sorted(name for name in paths if not (R/name).exists())
proofnames=['tree-refinement-h9-manual-source.json',manual['current_manual_native_qualification'],manual['current_manual_authored_integration'],recordname]
p={'phase':'canonical-official-dev-integration','head':head,'tree':tree,'base':base,'dev_at_pin':live,
   'integration_method':'canonical .github/steward/pr-lap.sh','integration_receipt':recordname,
   'previous_manual_head':manual['head'],'previous_manual_tree':manual['tree'],
   'current_manual_native_qualification':manual['current_manual_native_qualification'],'current_manual_authored_integration':manual['current_manual_authored_integration'],
   'previous_proofs_sha256':{name:digest(W/name) for name in proofnames},'feature_changes_preserved':True,
   'owned_files':owned,'exact_preserved_files':manual['exact_preserved_files'],'compiled_liberty_count':combined['count'],
   'canonical_equivalent_container_deltas':equivalent,'all_upstream_liberties_preserved':True,
   'includes_1871_seasons_and_snow':True,'upstream_ground_tree_positions_and_cards_preserved':True,
   'street_tree_records':manual['street_tree_records'],'street_trees':manual['street_trees'],'ground_trees':manual['ground_trees'],'street_trees_relocated':manual['street_trees_relocated'],
   'source_sha256':{name:digest(R/name) for name in present},'source_absent':absent,
   'declared_steps':ordinary,'every_part_steps':shared,'runtime_steps':ordinary+shared,
   'preflight_prefix':'tree-refinement-h7-final-preflight','no_local_before_final_automation_commit_pass_claimed':True,
   'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
file=W/'tree-refinement-h7-source.json';assert not file.exists();file.write_text(json.dumps(p,indent=2)+'\n')
subprocess.run(['git','update-ref','refs/remotes/origin/dev',base],cwd=R,env=env,check=True)
s.update(head=head,source_tree=tree,base=base,repo=str(R),source_receipt=file.name,release_active_prefix='tree-refinement-h7',release_head=head,
         stage='Actual latest canonical source pinned; fresh complete current-source release qualification required',
         current_dev_integration_required=False,current_head_ci_complete=False,native_ci_complete=False,
         current_head_local_preflight_complete=False,current_head_seasonal_review_complete=False,current_head_individually_inspected_images=0,
         current_head_required_native_checks=ordinary+shared,native_runtime_checks_expected=ordinary+shared,native_passed_parts=[],
         all_feature_head_release_qualifications_complete=False,time_utc=p['time_utc'])
(W/'tree-refinement-state.json').write_text(json.dumps(s,indent=2)+'\n')
from tree_refinement_h7_source import load
load();print(json.dumps({key:p[key] for key in ('head','tree','base','runtime_steps','compiled_liberty_count')}),flush=True)
