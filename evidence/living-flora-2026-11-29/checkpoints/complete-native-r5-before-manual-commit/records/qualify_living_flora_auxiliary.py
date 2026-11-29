"""Bind the original moving/upload gates and all other automatic CI verdicts."""
import datetime, hashlib, json, re
from pathlib import Path
from living_flora_source import load, W
from qualify_living_flora_native import plain

p = load()
index = json.loads((W/'living-flora-final-ci-index.json').read_text())
plan = json.loads((W/'living-flora-ci-retention-plan.json').read_text())
native = json.loads((W/'living-flora-final-native-qualification.json').read_text())
assert index['head'] == plan['head'] == native['head'] == p['head']
assert index['tree'] == plan['tree'] == native['source_tree'] == p['tree']
assert index['pr'] == plan['pr'] == native['pr'] == p['pr']
assert native['complete'] and not index['missing_required_automatic']
assert not index.get('unaccounted_dispatch_runs'), 'Reconcile any late accepted dispatch before qualifying all current-head workflows'
assert all(r['status']=='completed' and r['conclusion']=='success' for r in index['runs'].values())
assert all(r['status']=='completed' and r['conclusion'] in ('cancelled','success') for r in index.get('retired_dispatch_runs',[]))
rows = []
for row in plan['jobs']:
    jobfile = Path(row['folder'])/'job.json'
    job = json.loads(jobfile.read_text())
    if row.get('retired_duplicate'):
        assert row['run_id'] in {r['id'] for r in index.get('retired_dispatch_runs',[])}
        retirement=json.loads((W/row['retirement_receipt']).read_text())
        assert retirement['pr']==p['pr'] and retirement['head']==p['head'] and retirement['run_id']==row['run_id']
        expected_run=row['run_id']
    else:
        expected_run=index['runs'][row['name']]['id']
    assert job['head_sha']==p['head'] and job['head_branch']==p['branch'] and job['run_id']==expected_run
    assert job['status']=='completed' and job['conclusion'] in (('success','skipped','cancelled') if row.get('retired_duplicate') else ('success','skipped'))
    log = Path(row['log'])
    if job['steps'] and (job['conclusion']=='success' or row.get('retired_duplicate')):
        assert log.is_file(), row
    proof = {'workflow':row['name'],'job_id':job['id'],'name':job['name'],'conclusion':job['conclusion'],
             'job_metadata_sha256':hashlib.sha256(jobfile.read_bytes()).hexdigest()}
    proof['counts_as_release_coverage'] = not row.get('retired_duplicate',False)
    if row.get('retired_duplicate'):
        proof['retirement_receipt'] = row['retirement_receipt']
        proof['retirement_receipt_sha256'] = hashlib.sha256((W/row['retirement_receipt']).read_bytes()).hexdigest()
    if log.exists():
        proof['log_sha256'] = hashlib.sha256(log.read_bytes()).hexdigest()
    if row['name']=='moving_upload':
        assert job['conclusion']=='success'
        text = plain(log.read_text(errors='replace'))
        checkouts = re.findall(r'\[command\].*git log -1 --format=%H\n([0-9a-f]{40})\s*\n',text)
        assert checkouts == [native['actual_checkout']], (job['name'],checkouts)
        assert native['actual_checkout'][:8] in text
        proof['actual_checkout'] = checkouts[0]
        if job['name']=='moving-frames':
            assert text.count('PASS — every moving frame inside the ceiling') == 1
            motions = re.findall(r'^(full|balanced|light)\s+(walk|turn|flight|travel)\s+\d+\s+\d+\s+\|',text,re.M)
            assert len(motions)==12 and set(motions)=={(tier,move) for tier in ('full','balanced','light') for move in ('walk','turn','flight','travel')}
            assert 'node tools/measure_walk_frames.mjs --only desktop --verify --gate' in text
            proof['stock_moving_cases'] = len(motions)
            proof['all_original_moving_limits_passed'] = True
        elif job['name']=='upload-release':
            footer = re.findall(r'^PASS upload release: (\d+) checks$',text,re.M)
            assert len(footer)==1 and int(footer[0])>0
            assert not re.search(r'^FAIL (?:upload release|phone:|desktop:)',text,re.M)
            assert 'node tools/check_upload_release.mjs' in text
            proof['stock_upload_assertions'] = int(footer[0])
        else:
            raise AssertionError(job['name'])
    rows.append(proof)
moving = [r for r in rows if r['workflow']=='moving_upload']
assert {r['name'] for r in moving} == {'moving-frames','upload-release'}
out = {'complete':True,'head':p['head'],'source_tree':p['tree'],'pr':p['pr'],'actual_tested_merge':native['actual_checkout'],
       'all_selected_release_workflows_successful':True,'workflow_count':len(index['runs']),'retired_redundant_dispatches':index.get('retired_dispatch_runs',[]),'jobs':rows,
       'scope':'Original automatic workflows, including published desktop moving-frame ceilings and published phone/desktop upload-release assertions. Skipped content-bake jobs remain explicitly skipped.',
       'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'living-flora-final-auxiliary-qualification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='jobs'}))
