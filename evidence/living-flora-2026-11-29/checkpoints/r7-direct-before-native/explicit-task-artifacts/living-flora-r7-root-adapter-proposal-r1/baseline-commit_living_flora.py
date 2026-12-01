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
intent={'source':str(source_path),'native_qualification':str(native_path),
        'native_qualification_sha256':digest(native_path),'tree':p['candidate_tree'],
        'parent':p['head_before_commit'],'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
intent_path.write_text(json.dumps(intent,indent=2)+'\n')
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
receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
