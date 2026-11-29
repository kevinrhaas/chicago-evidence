"""Check a clean later dev merge without authoring another source commit.

The pinned image/CI candidate remains honestly labelled. Only the unrelated
street-talk and release-note delta is exercised here, after the owned local
browser smoke has exited. The owned QA worktree is restored afterward.
"""
import datetime,hashlib,json,os,subprocess,time
from pathlib import Path
w=Path(__file__).resolve().parent
load=lambda n:json.loads((w/n).read_text())
q=load('release-test-merge.json');a=load('late-upstream-assessment.json');qa=Path(q['qaLocalCheckout'])
assert load('local-published-desktop-stage-13.json')['checkout']==q['head']
assert a['cleanMechanicalMerge']and a['all8FaceModulesAndAllLoadedPhotoAssetsExact']and a['allChangedPhotoAssetsExact']
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=qa,text=True).strip()==q['head']
assert not subprocess.check_output(['git','status','--porcelain'],cwd=qa,text=True).strip()
tree=a['mechanicalCombinedTree']
catalog=load('release-step-catalog.json')
steps=[r for r in catalog['steps']if r['ordinal']in {89,939,940,1006,1008,1009}]
assert len(steps)==6
env=dict(os.environ,PATH='/workspace/chicago/chicago/4d/work/node22/node_modules/node/bin:'+os.environ['PATH'],BASE='origin/dev',C4D_GATE_REQUIRE_READERS='1',C4D_GATE_REQUIRE_BASE='1')
log=w/'late-upstream-native-checks.log';assert not log.exists(),'Retain original attempts'
checks=[];started=time.monotonic();sourceHashes={}
subprocess.run(['git','read-tree','--reset','-u',tree],cwd=qa,check=True)
try:
    assert subprocess.check_output(['git','write-tree'],cwd=qa,text=True).strip()==tree
    for path in a['changedPaths']:
        raw=subprocess.check_output(['git','show',tree+':'+path])if not path.endswith('changelog.d/T-3884.json')else None
        if raw is not None:
            f=qa.parent.parent/path
            assert f.is_file()and f.read_bytes()==raw
            sourceHashes[path]=hashlib.sha256(raw).hexdigest()
    with log.open('wb')as stream:
        for step in steps:
            stream.write(('Original native declaration '+str(step['ordinal'])+': '+step['command']+'\n').encode());stream.flush()
            remaining=600-(time.monotonic()-started)
            assert remaining>0,'Original overall foreground cap exceeded'
            mark=time.monotonic()
            result=subprocess.run(['bash','-c',step['command']],cwd=qa,env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=remaining)
            checks.append({'ordinal':step['ordinal'],'command':step['command'],'label':step['label'],'exitCode':result.returncode,'elapsedSeconds':time.monotonic()-mark})
            assert result.returncode==0,step['command']
    assert subprocess.check_output(['git','write-tree'],cwd=qa,text=True).strip()==tree
    assert not subprocess.check_output(['git','diff','--name-only'],cwd=qa,text=True).strip(),'Read-only validators changed the worktree'
    a.update(additionalChecksPending=[],additionalNativeChecksPassed=True,additionalNativeChecks=checks,additionalNativeSourceHashes=sourceHashes,additionalNativeLog=str(log),additionalNativeLogSHA256=hashlib.sha256(log.read_bytes()).hexdigest(),additionalNativeElapsedSeconds=time.monotonic()-started,additionalNativeCapSeconds=600,additionalNativeAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),authoredSourceChanged=False)
    (w/'late-upstream-assessment.json').write_text(json.dumps(a,indent=2)+'\n')
finally:
    subprocess.run(['git','read-tree','--reset','-u',q['head']],cwd=qa,check=True)
assert not subprocess.check_output(['git','status','--porcelain'],cwd=qa,text=True).strip()
print('LATE_UPSTREAM_NATIVE_CHECKS_PASS',tree,len(checks),'original checks; pinned QA worktree restored.')
