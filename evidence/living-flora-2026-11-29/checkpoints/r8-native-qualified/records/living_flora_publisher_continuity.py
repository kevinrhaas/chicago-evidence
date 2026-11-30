#!/usr/bin/env python3
"""Verify an explicit R6 publisher epoch chain; imports are inert.

verify() takes auth from the strict current living_flora_source.load(). It does
not transfer a local Native pass to an automation head or certify payload bytes.
The original snapshot's current-head publication/preflight/inode checks remain.
"""
import argparse, datetime as dt, hashlib, json, re
from pathlib import Path
from living_flora_publisher_epoch import (W,R,D,BRANCH,REPAIR,ANCHOR,REPAIR_SHA,
    ANCHOR_SHA,binding,encoded,git,read_epoch,verify_before,work_file,write)

SOURCE=W/'living-flora-final-source.json'
ANSI=re.compile(r'\x1b\[[0-9;]*m')
COUNTS={'runtime_steps':1475,'every_part_steps':3,'declared_steps':1472}
SCHEMA='living-flora-publisher-layout-after-native/v1'
def when(value):
    result=dt.datetime.fromisoformat(value.replace('Z','+00:00')); assert result.tzinfo is not None
    return result
def read(row): return json.loads(work_file(row).read_bytes())
def named(value):
    p=Path(value); p=(p if p.is_absolute() else W/p).resolve(strict=True)
    assert p.is_relative_to(W) and not p.is_relative_to(R) and p.is_file(); return p
def native_evidence(auth):
    assert auth['pr']==2500 and auth['branch']==BRANCH and auth['base']==D
    assert auth['manual_counts']==COUNTS
    native=named(auth['native_qualification']); q=json.loads(native.read_bytes())
    receipt=named(auth['manual_commit_receipt']); manual=json.loads(receipt.read_bytes())
    candidate=named(manual['source_pin']); pin=json.loads(candidate.read_bytes())
    assert manual['source_pin_sha256']==binding(candidate)['sha256']
    assert manual['native_qualification_sha256']==binding(native)['sha256']
    assert manual['head']==auth['manual_head'] and manual['tree']==auth['manual_tree'] and manual['parent']==D
    assert q['complete'] is True and q['complete_before_manual_commit'] is True and q['source']==pin
    assert q['jobs']==4 and q['outer_cap_seconds_per_original_part']==590 and q['unique_runtime_steps']==1475
    assert q['all32_residues_exactly_once'] is True and q['coverage32']==[1]*32
    assert pin['head_before_commit']==pin['base']==D and pin['candidate_tree']==auth['manual_tree']
    assert pin['branch']==BRANCH and pin['runtime_steps']==1475 and pin['every_part_steps']==3
    assert pin['manual_commit_created'] is False
    separate_execution=('execution_layout' in pin or pin.get('native_execution_root',str(R))!=str(R)
                        or q.get('execution_root',str(R))!=str(R))
    execution=auth.get('manual_native_execution')
    if separate_execution:
        assert pin['primary_layout_scope']=='manual-checkout-only'
        assert execution and execution['complete'] is True and execution['manual_root']==str(R)
        assert execution['execution_root']==pin['native_execution_root']=='/dev/shm/living-flora-native-source-r7'
        assert execution['publication_root']==execution['execution_root']+'/site/4d'
        assert execution['no_local_primary_native_claim'] is True
        assert execution['post']==manual['native_execution_post']
        assert execution['native_qualification']==binding(native)
        work_file(q['execution_layout_reader'])
        post_reader=work_file(pin['execution_post_verifier'])
        assert post_reader in (W/'living_flora_native_execution_post.py',W/'living_flora_native_execution_post_r8.py')
        assert execution['execution_post_verifier']==pin['execution_post_verifier']
    else:
        assert execution is None
    before_binding=pin['publisher_layout']; before=verify_before(before_binding)
    assert before['source_tree']==auth['manual_tree'] and before['head_before_commit']==D
    assert when(before['created_utc'])<=when(pin['created_utc'])
    logs=[]; starts=[]
    for row in q['parts']:
        assert row['source_tree']==auth['manual_tree'] and row['original_check_sha256']==q['original_check_sha256']
        log=named(row['log']); assert binding(log)['sha256']==row['log_sha256']
        logs.append({'part':row['part'],'passed':row['passed'],**binding(log)})
        starts.append(when(row['utc'])-dt.timedelta(seconds=row['seconds']))
    assert starts and when(pin['created_utc'])<=min(starts)+dt.timedelta(milliseconds=20)
    assert when(q['utc'])<=when(manual['committed_at'])
    evidence={'manual_head':auth['manual_head'],'manual_tree':auth['manual_tree'],'manual_base':D,
            'native_qualification':binding(native),'manual_commit_receipt':binding(receipt),
            'candidate_source':binding(candidate),'before_native':before_binding,'raw_native_logs':logs}
    if separate_execution:
        evidence.update(native_execution=execution,execution_layout_reader=q['execution_layout_reader'],
                        execution_post_verifier=pin['execution_post_verifier'],
                        primary_publisher_anchor_scope='manual-checkout-only',Native_used_primary_publisher=False)
    return evidence,before
def manual_preflight(row,head,tree,native):
    path=work_file(row); proof=json.loads(path.read_bytes())
    assert proof['complete'] is True and proof['kind']=='preflight' and proof['part']=='2/32'
    assert proof['passed'] is True and proof['exit_code']==0 and proof['timed_out'] is False
    assert proof['head']==head and proof['tree']==proof['source_tree']==tree
    assert proof['source_guard_passed_before_and_after'] is True
    assert proof['full_native_qualification_sha256']==native['sha256']
    assert named(proof['full_native_before_manual_commit'])==Path(native['path'])
    log=named(proof['log']); assert binding(log)['sha256']==proof['log_sha256']
    outer=ANSI.sub('',log.read_text(errors='replace'))
    assert re.findall(r'^PREFLIGHT PASS — CI has nothing left to ask\. Open the PR\.$',outer,re.M)==[
        'PREFLIGHT PASS — CI has nothing left to ask. Open the PR.']
    assert 'PREFLIGHT FAIL' not in outer and not re.search(r'^\s*FAIL\s',outer,re.M)
    for text in ('1/3  the gate a run already runs','2/3  does this change carry a changelog entry?',
                 '3/3  did a sibling slice take a ticket id this branch minted?'): assert text in outer
    assert re.search(r'^\s*ok\s+check\.sh\s*$',outer,re.M)
    check=git('show',head+':chicago/4d/tools/check.sh').decode().splitlines()
    declarations=[bool(m[1]) for s in check if (m:=re.match(r'^\s*(every_part\s+)?(step|selftest) ',s))]
    expected=sum(every or i%32==1 for i,every in enumerate(declarations))
    assert len(declarations)==1475 and sum(declarations)==3
    assert len(proof['internal_logs'])==3; texts=[]; internals=[]
    for internal in proof['internal_logs']:
        p=work_file(internal); internals.append(binding(p)); texts.append(ANSI.sub('',p.read_text(errors='replace')))
    checks=[t for t in texts if re.search(r'^CHECK PASS — part ',t,re.M)]
    assert len(checks)==1 and re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$',checks[0],re.M)==[('2/32',str(expected))]
    assert 'CHECK FAIL —' not in checks[0]
    assert sum(bool(re.match(r'^changelog entry: present —',t)) for t in texts)==1
    assert sum(bool(re.match(r'^ticket ids: (?:not applicable —|no collision —)',t)) for t in texts)==1
    return {'receipt':row,'outer_log':binding(log),'internal_logs':internals,'utc':proof['utc'],
            'head':head,'tree':tree,'part':'2/32','steps':expected}
def verify(auth,witness_binding):
    """Called only after strict source.load verified all manual Native raw gates."""
    witness_path=work_file(witness_binding); witness=json.loads(witness_path.read_bytes())
    assert witness['schema']==SCHEMA and witness['complete'] is True
    evidence,before=native_evidence(auth)
    assert witness['manual_evidence']==evidence and witness['pr']==2500 and witness['branch']==BRANCH
    assert witness['manual_head']==auth['manual_head'] and witness['manual_tree']==auth['manual_tree']
    assert witness['manual_base']==D and witness['epoch']==before['epoch']==read_epoch()
    assert witness['prior_repair']==binding(REPAIR) and witness['historical_epoch_anchor']==binding(ANCHOR)
    assert witness['historical_R5_repair_relabelled'] is False and witness['R5_Native_pass_inherited'] is False
    assert witness['payload_identity_to_R5_claimed'] is False and witness['release_qualification_claimed'] is False
    assert witness['Native_used_primary_publisher'] is (evidence.get('native_execution') is None)
    for row in witness['files'].values(): work_file(row)
    assert witness['files']['epoch_reader']['sha256']==before['executed_helper']['sha256']
    assert witness['files']['witness_helper']['sha256']==witness['executed_helper']['sha256']
    if evidence.get('native_execution'):
        assert witness['files']['execution_layout_reader']['sha256']==evidence['execution_layout_reader']['sha256']
        assert witness['files']['execution_post_verifier']['sha256']==evidence['execution_post_verifier']['sha256']
    assert witness['executed_helper']==binding(Path(__file__).resolve())
    work_file(witness['executed_helper'])
    old_source=read(witness['files']['source_pin_at_witness'])
    assert old_source['head']==auth['manual_head'] and old_source['tree']==auth['manual_tree'] and old_source['base']==D
    guard=read(witness['files']['source_guard_at_witness'])
    assert guard['head']==guard['manual_head']==auth['manual_head']
    assert guard['tree']==guard['manual_tree']==auth['manual_tree'] and guard['manual_counts']==COUNTS
    preflight=manual_preflight(witness['manual_preflight']['receipt'],auth['manual_head'],auth['manual_tree'],evidence['native_qualification'])
    assert preflight==witness['manual_preflight']
    assert when(preflight['utc'])<=when(witness['created_utc'])
    return {'complete':True,'kind':('verified primary manual-checkout publisher epoch with separate R7 Native source proof'
                                   if evidence.get('native_execution') else 'verified actual R6 pre-Native-to-manual publisher epoch continuity'),
            'witness':witness_binding,'before_native':evidence['before_native'],
            'manual_head':auth['manual_head'],'manual_tree':auth['manual_tree'],'manual_base':D,
            'current_head':auth['head'],'current_tree':auth['tree'],'epoch':witness['epoch'],
            'historical_repair':binding(REPAIR),'historical_epoch_anchor':binding(ANCHOR),
            'manual_native':evidence['native_qualification'],'raw_native_logs':evidence['raw_native_logs'],
            'native_execution':evidence.get('native_execution'),
            'Native_used_primary_publisher':evidence.get('native_execution') is None,
            'primary_publisher_anchor_scope':evidence.get('primary_publisher_anchor_scope','actual primary Native/manual checkout'),
            'manual_preflight':preflight,'retained_files':witness['files'],
            'verifier':binding(Path(__file__).resolve()),
            'strict_current_source_guard_verified_manual_Native':True,
            'local_Native_pass_for_current_automation_head_claimed':False,
            'historical_R5_Native_inherited':False,'R5_payload_equality_claimed':False,
            'current_publication_and_current_head_preflight_required_separately':True}
def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--preflight',required=True); parser.add_argument('--out-dir',required=True)
    args=parser.parse_args(); out=Path(args.out_dir).resolve()
    assert out.parent==W and re.fullmatch('living-flora-publisher-layout-after-[A-Za-z0-9_-]+',out.name)
    assert not out.exists()
    from living_flora_source import load
    source_bytes=SOURCE.read_bytes(); auth=load()
    assert SOURCE.read_bytes()==source_bytes and auth['head']==auth['manual_head'] and auth['tree']==auth['manual_tree']
    evidence,before=native_evidence(auth); epoch=read_epoch(); assert epoch==before['epoch']
    pf=named(args.preflight); preflight=manual_preflight(binding(pf),auth['head'],auth['tree'],evidence['native_qualification'])
    own=Path(__file__).resolve(); own_bytes=own.read_bytes(); reader=W/'living_flora_publisher_epoch.py'
    out.mkdir(); files={}
    for name,path in [('witness_helper',own),('epoch_reader',reader),('source_guard_helper',W/'living_flora_source.py')]:
        files[name]=write(out/(name+'.py'),path.read_bytes())
    if evidence.get('native_execution'):
        files['execution_layout_reader']=write(out/'execution-layout-reader.py',work_file(evidence['execution_layout_reader']).read_bytes())
        files['execution_post_verifier']=write(out/'execution-post-verifier.py',work_file(evidence['execution_post_verifier']).read_bytes())
    files['source_pin_at_witness']=write(out/'source-pin-at-witness.json',source_bytes)
    files['source_guard_at_witness']=write(out/'source-guard-at-witness.json',encoded(auth))
    assert load()==auth and SOURCE.read_bytes()==source_bytes and read_epoch()==epoch and own.read_bytes()==own_bytes
    q={'schema':SCHEMA,'complete':True,'pr':2500,'branch':BRANCH,'manual_head':auth['manual_head'],
       'manual_tree':auth['manual_tree'],'manual_base':D,'manual_evidence':evidence,'epoch':epoch,
       'prior_repair':binding(REPAIR),'historical_epoch_anchor':binding(ANCHOR),'manual_preflight':preflight,
       'files':files,'executed_helper':binding(own),'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),
       'historical_R5_repair_relabelled':False,'R5_Native_pass_inherited':False,
       'payload_identity_to_R5_claimed':False,'release_qualification_claimed':False}
    q['Native_used_primary_publisher']=evidence.get('native_execution') is None
    witness_bytes=encoded(q); provisional=write(out/'candidate-witness.json',witness_bytes); verify(auth,provisional)
    assert load()==auth and SOURCE.read_bytes()==source_bytes and own.read_bytes()==own_bytes
    assert Path(provisional['path']).read_bytes()==witness_bytes
    result=write(out/'witness.json',witness_bytes)
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__': main()
