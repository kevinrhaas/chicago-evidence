"""Combine two complete fresh season partitions; never reuse incomplete views."""
import datetime, hashlib, json, shutil, sys
from pathlib import Path
from tree_refinement_h3_source import load, W

p=load()
assert len(sys.argv)==4
year,vp,tier=sys.argv[1:]
case=f'{year}-{vp}-{tier}'
out=W/'tree-refinement-h3-current-visuals'/case
assert not out.exists()
rows=[];parts=[];images={};logs=[];total=0
for seasons in (['summer','spring'],['fall','winter']):
    source=W/'tree-refinement-h3-visual-parts'/case/('-'.join(seasons))
    receipt=json.loads((source/'receipt.json').read_text())
    assert receipt['complete'] and receipt['exit_code']==0 and not receipt['timed_out']
    assert receipt['head']==p['head'] and receipt['source_tree']==p['tree'] and receipt['seasons']==seasons
    assert receipt['foreground_cap_s']==590 and len(receipt['images'])==2
    data=json.loads((source/f'after-{year}-{vp}.json').read_text())
    assert len(data)==2 and {r['season'] for r in data}==set(seasons)
    relative=Path('parts')/('-'.join(seasons))
    shutil.copytree(source,out/relative)
    for row in data:
        assert row['errors']==[] and row['detail']==tier and row['viewport']==vp and row['year']==year
        image=source/row['image'];digest=hashlib.sha256(image.read_bytes()).hexdigest()
        assert receipt['images'][image.name]==digest
        row['image']=str(relative/image.name)
        rows.append(row);images[image.name]=digest
    log=(source/'run.log').read_bytes()
    assert hashlib.sha256(log).hexdigest()==receipt['log_sha256']
    logs.append(('Season partition '+','.join(seasons)+'\n').encode()+log)
    parts.append({'seasons':seasons,'receipt':str(relative/'receipt.json'),'receipt_sha256':hashlib.sha256((source/'receipt.json').read_bytes()).hexdigest()})
    total+=receipt['elapsed_s']
assert len(rows)==len(images)==4 and {r['season'] for r in rows}=={'summer','spring','fall','winter'}
(out/f'after-{year}-{vp}.json').write_text(json.dumps(rows,indent=2)+'\n')
log=b'\n'.join(logs);(out/'run.log').write_bytes(log)
receipt={**receipt,'rows':4,'images':images,'seasons':['summer','spring','fall','winter'],
         'elapsed_s':round(total,2),'log':str(out/'run.log'),'log_sha256':hashlib.sha256(log).hexdigest(),
         'partitioned':True,'parts':parts,'successful_invocations':2,'foreground_cap_s':None,
         'scope':'Four-season published diagnostic from two complete fresh partitions, each capped at 590 seconds. No row from the incomplete four-season attempt is reused.',
         'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k!='images'}))
