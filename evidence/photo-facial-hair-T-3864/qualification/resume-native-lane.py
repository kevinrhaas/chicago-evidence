"""Resume the original lane after an explicit pause, retaining every assertion."""
import json, subprocess, sys
from pathlib import Path

w=Path('/workspace/work/chicago-historical-photo-deployment/chicago/4d/work/facial-hair-eyelids-3864')
lane=sys.argv[1]
app=Path('/workspace/work/chicago-historical-photo-deployment/chicago/4d' if lane=='main' else '/workspace/work/photo-qual-a/chicago/4d')
folder=app/'work/facial-hair-eyelids-3864'
tree=json.loads((w/'frozen.json').read_text())['tree']
def passed(scope):
    k,n=map(int,scope.split('/'))
    path=folder/f'native-{k}-of{n}.json'
    if not path.exists():return False
    row=json.loads(path.read_text());assert row['source_tree']==tree
    return row['passed']
for row in json.loads((w/'qualification-plan.json').read_text())['parts']:
    if row['lane']!=lane:continue
    scope=row['scope']
    if passed(scope):continue
    k,n=map(int,scope.split('/'));receipt=folder/f'native-{k}-of{n}.json'
    if receipt.exists():
        prior=json.loads(receipt.read_text())
        assert prior['exit_code']==124 and n==16,'A non-timeout failure requires an explicit diagnosis and preserved retry first.'
        for child in [f'{k}/32',f'{k+16}/32']:
            if not passed(child):subprocess.run([sys.executable,str(w/'run-native.py'),lane,child],check=True)
        continue
    result=subprocess.run([sys.executable,str(w/'run-native.py'),lane,scope])
    if not result.returncode:continue
    info=json.loads(receipt.read_text()) if receipt.exists() else {}
    if info.get('exit_code')!=124 or n!=16:raise SystemExit(result.returncode)
    for child in [f'{k}/32',f'{k+16}/32']:
        subprocess.run([sys.executable,str(w/'run-native.py'),lane,child],check=True)
