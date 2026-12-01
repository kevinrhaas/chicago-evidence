"""One read-only, diagnostic-only observation after the closed r6-r2 case.

Preserves the original failed verdict. Never runs a browser, publisher, snapshot
main, source guard, Native check, or modified acceptance path.
"""
import ast
import datetime
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path

W=Path('/workspace/work'); R=W/'living-flora'
CASE=Path('/tmp/living-flora-reported-shrub-candidate-r6-r2/candidate-six')
OUT=W/'living-flora-reported-shrub-candidate-r6-r2-equivalence-observation.json'
OLD=W/'living-flora-publisher-layout-continuity-preparation/snapshot_living_flora_published.py'
ACTIVE=W/'snapshot_living_flora_published.py'
OLD_SHA='a5833986399b5b305476ba4de5494b8e0d104a21376b9dc386806a9284b99343'
NEW_SHA='b97331912c885b8147444bc858828df4c0b9843ef0578a28c7bc878e2a5cde3d'


def sha(p):
    with Path(p).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def ref(p): return {'path':str(Path(p).resolve()),'sha256':sha(p)}


def main():
    assert not OUT.exists()
    b=json.loads((CASE/'binding.json').read_text()); inv=json.loads((CASE/'invocation.json').read_text())
    report=json.loads((CASE/'report.json').read_text())
    assert b['mode']=='CANDIDATE_DIAGNOSTIC' and inv['passed'] is False and inv['exit_code']==1
    assert inv['timed_out'] is False and len(report['images'])==len(report['rows'])==6
    assert b['head']=='79c238dca750617a1d262f6354346f6c4f2f165d'
    assert b['source_tree']=='35c78d7230a5f4a8104a031c8c066ffefff879be'
    original_refs={n:ref(CASE/n) for n in ['binding.json','invocation.json','report.json','run.log']}
    inputs=[]
    for row in b['input_refs']:
        current=ref(row['path']) if Path(row['path']).is_file() else None
        inputs.append({'expected':row,'actual':current,'matches':current==row})
    differences=[r for r in inputs if not r['matches']]
    observation={'schema':'living-flora-candidate-diagnostic-equivalence-observation/v1',
                 'diagnostic_only':True,'release_qualification':False,'case_reclassified_as_pass':False,
                 'original_failed_case':original_refs,'original_exit_code':1,'original_timed_out':False,
                 'original_seconds':inv['seconds'],'original_image_count':6,'head':b['head'],
                 'candidate_tree':b['source_tree'],'all_input_refs':inputs,'all_input_ref_differences':differences,
                 'observer':ref(__file__),'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
                 'observation_complete':False,'browser_or_publisher_or_snapshot_main_run':False}
    OUT.write_text(json.dumps(observation,indent=2)+'\n')
    assert len(differences)==1 and differences[0]['expected']=={'path':str(ACTIVE),'sha256':OLD_SHA}
    assert differences[0]['actual']=={'path':str(ACTIVE),'sha256':NEW_SHA}
    assert sha(OLD)==OLD_SHA and sha(ACTIVE)==NEW_SHA
    driver=W/'run_living_flora_reported_shrubs.py'
    assert ref(driver)==inv['driver']
    dt=ast.parse(driver.read_text()); check=next(n for n in dt.body if isinstance(n,ast.FunctionDef) and n.name=='check_source')
    checked_refs=next(n.lineno for n in ast.walk(check) if isinstance(n,ast.For) and ast.unparse(n.iter)=="b['input_refs']")
    inventory_line=min(n.lineno for n in ast.walk(check) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='inventory')
    assert checked_refs<inventory_line and 'line 112' in report['failure']
    trees=[ast.parse(p.read_text()) for p in [OLD,ACTIVE]]
    funcs=[{n.name:n for n in t.body if isinstance(n,ast.FunctionDef)} for t in trees]
    pending=['inventory']; reachable=set()
    while pending:
        name=pending.pop()
        if name in reachable: continue
        reachable.add(name)
        pending.extend(n.func.id for n in ast.walk(funcs[0][name]) if isinstance(n,ast.Call)
                       and isinstance(n.func,ast.Name) and n.func.id in funcs[0])
    function_proof=[]
    for name in sorted(reachable):
        dumps=[ast.dump(f[name],include_attributes=False) for f in funcs]
        assert dumps[0]==dumps[1],name
        function_proof.append({'function':name,'old_ast_sha256':hashlib.sha256(dumps[0].encode()).hexdigest(),
                               'active_ast_sha256':hashlib.sha256(dumps[1].encode()).hexdigest(),'same':True})
    imports=[[ast.dump(n,include_attributes=False) for n in t.body if isinstance(n,(ast.Import,ast.ImportFrom))] for t in trees]
    # Load ONLY the preserved original module, under an alias that cannot invoke
    # its __main__. The proven inventory and its old globals perform read-only IO.
    spec=importlib.util.spec_from_file_location('closed_candidate_original_inventory_observation',OLD)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    site=Path(b['site']); entries,_=module.inventory(site)
    wanted_inventory=json.loads(Path(b['publication_inventory']['path']).read_text())
    assert ref(b['publication_inventory']['path'])==b['publication_inventory'] and entries==wanted_inventory
    env=dict(os.environ)
    for k in ['GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR']:env.pop(k,None)
    env.update(GIT_NO_LAZY_FETCH='1',GIT_OPTIONAL_LOCKS='0',GIT_TERMINAL_PROMPT='0')
    git=lambda *args:subprocess.check_output(['git','--no-optional-locks',*args],cwd=R,env=env)
    assert git('rev-parse','HEAD').decode().strip()==b['head']
    for args in [('diff','--quiet'),('diff','--cached','--quiet',b['source_tree'])]:
        subprocess.run(['git','--no-optional-locks',*args],cwd=R,env=env,check=True)
    assert not git('ls-files','--others','--exclude-standard','chicago/4d').strip()
    # The unchanged driver's inert blob reader is not its check_source function.
    from run_living_flora_reported_shrubs import tree_blobs
    preview_path=W/'living-flora-candidate-r6-preview-source.json'; preview=json.loads(preview_path.read_text())
    assert preview['head_before_commit']==b['head'] and preview['candidate_tree']==b['source_tree']
    paths=sorted(set(preview['source_sha256'])|{r['source'] for r in b['bindings']})
    blobs=tree_blobs(b['source_tree'],paths); source_rows=[]
    for name in paths:
        actual=sha(R/name); blob_sha=hashlib.sha256(blobs[name]).hexdigest(); assert actual==blob_sha,name
        if name in preview['source_sha256']: assert actual==preview['source_sha256'][name],name
        source_rows.append({'source':name,'actual_sha256':actual,'candidate_blob_sha256':blob_sha,
                            'preview35_input':name in preview['source_sha256']})
    assert sum(r['preview35_input'] for r in source_rows)==35
    for row in b['bindings']:
        assert sha(R/row['source'])==row['source_sha256']
        if row.get('published'): assert sha(site/row['published'])==row['published_sha256']
    assets=[]
    for row in b['asset_bindings']:
        refs=[row['master'],row['derivative'],row['published'],*row['external_sheets']]
        for r in refs: assert ref(r['path'])==r
        assets.append({'name':row['name'],'comparison_originally_used':row['comparison'],'exact_bound_files':refs})
    assert json.loads((site/'build.json').read_text())==b['actual_build']
    for name,row in original_refs.items(): assert ref(CASE/name)==row
    assert sha(OLD)==OLD_SHA and sha(ACTIVE)==NEW_SHA
    observation.update(observation_complete=True,preview_source=ref(preview_path),source_rows=source_rows,
        all35_preview_sources_match_candidate_tree=True,all_captured_source_and_published_bindings_unchanged=True,
        source_assets_and_published_glbs_sheets=assets,full_publication_inventory_equal=True,
        publication_entry_count=len(entries),publication_merkle_sha256=entries['.']['sha256'],
        original_inventory_helper=ref(OLD),active_snapshot_helper=ref(ACTIVE),inventory_reachable_ast_proof=function_proof,
        snapshot_top_level_imports_same=imports[0]==imports[1],
        candidate_control_flow={'input_refs_checked_at_line':checked_refs,'inventory_called_later_at_line':inventory_line,
            'recorded_after_guard_refusal':'Driver line112 input_ref assertion; occurs before deferred inventory import/call.',
            'original_before_guard_used_old_pinned_helper':report['guard_before']['source_and_publication_unchanged'],
            'new_continuity_adapter_executed_by_candidate_route':False,
            'strict_final_source_loader_executed_by_candidate_route':False,
            'basis':'CANDIDATE branch reads publisher receipt; FINAL-only source.load is skipped. inventory is the only deferred snapshot import; post-case guard aborts at earlier hash check. Added snapshot-main continuity path is not called.'},
        original_files_unchanged=True,source_and_publication_edit_performed=False,original_guard_rewritten_or_bypassed=False,
        diagnostic_images_reused_for_final=False,completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    OUT.write_text(json.dumps(observation,indent=2)+'\n');print(json.dumps(ref(OUT)))


if __name__=='__main__':main()
