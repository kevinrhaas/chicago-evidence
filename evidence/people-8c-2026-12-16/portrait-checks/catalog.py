"""Inspect compiled faces and their metadata using the Chicago 4d checkout."""
import collections,json
from pathlib import Path
out=Path(__file__).parent
def get(x):return json.loads(Path(x).read_text())
summary={}
for kind in ('pilot','children','historical'):
    source=Path('assets/humans/web/photo_faces')/kind
    review=get(source/'review.json')
    faces=review['faces']
    runtime=get(source/'runtime.json')
    assert [f['id'] for f in faces]==[f['id'] for f in runtime['faces']]
    assert len(set(f['id'] for f in faces))==len(faces)
    rights={}
    for f in faces:
        k=f['source']
        source_record=get(f'data/sources/{k}.json')
        rights[k]=[source_record['rights_status'],source_record['asset_use']]
        assert f['label'].strip() and f['source_url'].strip()
        assert f['grade'] in {'inferred','reconstructed'}
        assert (f['age']<18)==(kind=='children')
    summary[kind]=dict(rows=len(faces),rights=rights,grades=collections.Counter(f['grade'] for f in faces),age_range=[min(f['age'] for f in faces),max(f['age'] for f in faces)],tile_px=review['tile_px'],padding_px=review['padding_px'],pages=len(review['pages']))
allrows=get(out/'coverage/coverage.json')['people']
rows=[r for r in allrows if r.get('mapped')]
summary['mapped']=dict(rows=len(rows),kinds=collections.Counter(r['kind'] for r in rows),rights=collections.Counter(r['rights'] for r in rows),asset_use=collections.Counter(r['asset_use'] for r in rows),flags=[{k:r[k] for k in ['id','year','source','record','flags']} for r in rows if r['flags']])
(out/'catalog.json').write_text(json.dumps(summary,indent=2))
print(summary)
