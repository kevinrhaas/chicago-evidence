"""Create the sole manual application commit only after exact-source full Native."""
import datetime, hashlib, json, os, re, subprocess, sys
from pathlib import Path

W=Path('/workspace/work');R=W/'living-flora'
assert sys.argv[1:] == ['--execute'], 'Use --execute only after full Native completes'
env=dict(os.environ)
for name in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):
    env.pop(name,None)
def git(*args):
    return subprocess.check_output(['git',*args],cwd=R,env=env,text=True).strip()
def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
active=json.loads((W/'living-flora-request.json').read_text())
source_path=W/active['candidate_source'];native_path=W/active['native_qualification']
p=json.loads(source_path.read_text());q=json.loads(native_path.read_text())
receipt_name=active.get('manual_commit_receipt','living-flora-manual-commit-receipt.json')
intent_name=active.get('manual_commit_intent','living-flora-manual-commit-intent.json')
assert all(isinstance(n,str) and re.fullmatch(r'living-flora-[a-z0-9-]+\.json',n) for n in (receipt_name,intent_name))
receipt_path=W/receipt_name;intent_path=W/intent_name
assert receipt_path!=intent_path
assert all(not p.exists() and not p.is_symlink() for p in (receipt_path,intent_path)), 'Inspect an existing attempt before retrying'
assert q['source']==p and q['complete'] and q['complete_before_manual_commit']
assert q['coverage32']==[1]*32 and q['all32_residues_exactly_once']
assert q['unique_runtime_steps']==p['runtime_steps']==1475
assert q['outer_cap_seconds_per_original_part']==590 and q['jobs']==4
assert q['original_check_sha256']==digest(R/'chicago/4d/tools/check.sh')
positive=[]
for row in q['parts']:
    assert row['source_tree']==p['candidate_tree']
    assert digest(row['log'])==row['log_sha256']
    if not row['passed']:
        continue
    assert row['exit_code']==0 and not row['timed_out']
    assert row['jobs']==4 and row['strict_base'] and row['strict_real_readers']
    raw=re.sub(r'\x1b\[[0-9;]*m','',Path(row['log']).read_text(errors='replace'))
    assert re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$',raw,re.M)==[(row['part'],str(row['steps']))]
    assert 'CHECK FAIL —' not in raw
    positive.append(row)
assert [sum(i%int(r['part'].split('/')[1])==int(r['part'].split('/')[0])-1 for r in positive) for i in range(32)]==[1]*32
assert sum(r['steps'] for r in positive)-(len(positive)-1)*p['every_part_steps']==1475
assert git('rev-parse','--abbrev-ref','HEAD')==p['branch']
assert git('rev-parse','HEAD')==p['head_before_commit']
assert git('write-tree')==p['candidate_tree']
assert not git('diff','--name-only')
assert set(git('diff','--cached','--name-only').splitlines())==set(p['owned_files'])
for name,sha in p['source_sha256'].items():
    assert digest(R/name)==sha,name
execution_post=None; cache_post=None; execution=None
if ('execution_layout' in p or p.get('native_execution_root',str(R))!=str(R)
        or q.get('execution_root',str(R))!=str(R)):
    post_reader=Path(p['execution_post_verifier']['path']).resolve()
    if post_reader==W/'living_flora_native_execution_post_r8.py':
        from living_flora_native_execution_post_r8 import verify
    else:
        assert post_reader==W/'living_flora_native_execution_post.py'
        from living_flora_native_execution_post import verify
    assert p['primary_layout_scope']=='manual-checkout-only'
    def evidence_path(value):
        path=(W/value).resolve()
        assert path.is_relative_to(W) and not path.is_relative_to(R)
        assert not path.is_relative_to(W/'chicago-evidence') and path.is_file()
        return path
    post=evidence_path(active['native_execution_post'])
    execution_post={'path':str(post),'sha256':digest(post)}
    execution=verify(p,native_path,execution_post)
    assert execution['complete'] is True and execution['manual_root']==str(R)
    assert execution['execution_root']==p['native_execution_root']=='/dev/shm/living-flora-native-source-r7'
    assert execution['publication_root']==execution['execution_root']+'/site/4d'
    assert execution['no_local_primary_native_claim'] is True
    cache=evidence_path(p['required_data_cache_post_native']); cached=json.loads(cache.read_bytes())
    cache_post={'path':str(cache),'sha256':digest(cache)}
    assert cached['schema']=='living-flora-data-cache-layout/v1' and cached['complete'] is True
    assert cached['phase']=='post-native' and cached['tree']==p['candidate_tree'] and cached['head']==p['base']
    assert cached['baseline']==p['data_cache_layout'] and cached['primary_layout_scope']=='manual-checkout-only'
    for row in (cached['baseline'],cached['inventory'],cached['helper']):
        assert digest(evidence_path(row['path']))==row['sha256']
    cache_baseline=json.loads(evidence_path(cached['baseline']['path']).read_bytes())
    assert cached['mount']==cache_baseline['mount'] and cached['data_merkle_sha256']==cache_baseline['data_merkle_sha256']
    assert datetime.datetime.fromisoformat(q['utc'])<=datetime.datetime.fromisoformat(cached['utc'])
    nb=cached['native_binding']
    assert nb['qualification']=={'path':str(native_path.resolve()),'sha256':digest(native_path)}
    assert nb['candidate']=={'path':str(source_path.resolve()),'sha256':digest(source_path)}
    assert nb['execution_post']==execution_post and nb['execution_root']==execution['execution_root']
    assert nb['Native_uses_this_manual_cache'] is False
intent={'source':str(source_path),'native_qualification':str(native_path),
        'native_qualification_sha256':digest(native_path),'tree':p['candidate_tree'],
        'parent':p['head_before_commit'],'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
if execution is not None:
    intent.update(native_execution_post=execution_post,manual_data_cache_post_native=cache_post,
                  native_execution_root=execution['execution_root'],manual_root=str(R),native_execution_proof=execution)
intent_path.write_text(json.dumps(intent,indent=2)+'\n')
if execution is not None:
    assert digest(execution_post['path'])==execution_post['sha256'] and digest(cache_post['path'])==cache_post['sha256']
    assert git('write-tree')==p['candidate_tree'] and not git('diff','--name-only')
subprocess.run(['git','commit','--quiet','-m','T-3866: Living gardens, seasonal vines and coherent wind'],cwd=R,env=env,check=True)
head=git('rev-parse','HEAD')
assert git('rev-parse','HEAD^{tree}')==p['candidate_tree']
assert git('show','-s','--format=%P','HEAD')==p['head_before_commit']
assert not git('status','--porcelain')
receipt={'complete':True,'complete_native_before_commit':True,'head':head,
         'tree':p['candidate_tree'],'parent':p['head_before_commit'],
         'native_qualification':native_path.name,
         'native_qualification_sha256':digest(native_path),
         'source_pin':source_path.name,'source_pin_sha256':digest(source_path),
         'committed_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
if execution is not None:
    receipt.update(native_execution_post=execution_post,manual_data_cache_post_native=cache_post,
                   native_execution_root=execution['execution_root'],manual_root=str(R),native_execution_proof=execution)
receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
