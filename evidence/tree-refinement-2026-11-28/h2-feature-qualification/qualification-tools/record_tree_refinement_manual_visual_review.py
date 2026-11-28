"""Record the selected source-bound screenshots actually inspected by the reviewer."""
import datetime, hashlib, json, subprocess
from pathlib import Path
from tree_refinement_final_source import load, W, R

p=load()
q=json.loads((W/'tree-refinement-final-visual-qualification.json').read_text())
assert q['complete'] and q['head']==p['head']
views=[
('1812-desktop-full','after-1812-desktop-full-spring-garden.jpg','Sparse spring foliage at the garden/fort stand.'),
('1812-desktop-full','after-1812-desktop-full-winter-garden.jpg','Bare distant deciduous branches and winter ground.'),
('1835-desktop-full','after-1835-desktop-full-summer.jpg','Dense crowns and visible trunk/branch joins at street distance.'),
('1835-desktop-full','after-1835-desktop-full-winter.jpg','The same stand exposes bare winter structure.'),
('1871-desktop-full','after-1871-desktop-full-spring-water_tower.jpg','Sparse young spring leaves in the Water Tower view.'),
('1871-desktop-full','after-1871-desktop-full-fall-water_tower.jpg','Retained yellow fall foliage in the Water Tower view.'),
('1871-mobile-full','after-1871-mobile-full-summer-water_tower.jpg','Summer crown arrangement and open street approaches at phone size.'),
('1904-mobile-full','after-1904-mobile-full-summer-back_yard.jpg','Summer foliage in the published backyard scene.'),
('1904-mobile-full','after-1904-mobile-full-winter-back_yard.jpg','The same backyard trees lose deciduous foliage for winter.'),
('1871-desktop-full-street-entrance','after-1871-desktop-full-summer-street_entrance.jpg','Representative relocated-tree entrance approach, summer.'),
('1871-desktop-full-street-entrance','after-1871-desktop-full-winter-street_entrance.jpg','Representative relocated-tree entrance approach with bare branches.'),
('1871-mobile-full-street-entrance','after-1871-mobile-full-summer-street_entrance.jpg','The entrance approach at phone size, summer.'),
('1871-mobile-full-street-entrance','after-1871-mobile-full-winter-street_entrance.jpg','The entrance approach at phone size, winter.'),
]
rows=[]
for folder,image,note in views:
    path=W/'tree-refinement-current-visuals'/folder/image
    receipt=json.loads((path.parent/'receipt.json').read_text())
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert receipt['complete'] and receipt['head']==p['head'] and receipt['images'][image]==digest
    rows.append({'path':str(path),'sha256':digest,'note':note,'head':p['head']})
models=[]
for folder,image,note in [
('tree-refinement-baseline-gallery-wide','before-gallery-ulmus_americana_vase-full-summer.jpg','Fixed-camera baseline elm.'),
('tree-refinement-final-gallery','after-gallery-ulmus_americana_vase-full-summer.jpg','The same elm has less flat foliage sprays while retaining its supporting skeleton.'),
('tree-refinement-final-gallery','after-gallery-ulmus_americana_vase-full-winter.jpg','Bare elm branch and root structure.'),
('tree-refinement-final-gallery','after-gallery-salix_nigra-full-fall.jpg','Thinned, turned fall willow foliage.'),
('tree-refinement-final-gallery','after-gallery-quercus_alba-full-spring.jpg','The later-leafing oak remains sparse at the spring sample date.'),
]:
    path=W/folder/image
    models.append({'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'note':note,'scope':'Historical fixed-camera model diagnostic; not a current-head CI or hardware performance result.'})
modules={}
historical='07e4fa28fbdb0796807a96e46d2cce6f1fed5687'
for name in ('tree-model.js','tree-instances.js','tree-surface.js','tree-phenology.js','season.js'):
    path='chicago/4d/renderers/web/js/'+name
    before=subprocess.check_output(['git','show',historical+':'+path],cwd=R)
    after=subprocess.check_output(['git','show',p['head']+':'+path],cwd=R)
    assert before==after,path
    modules[path]=hashlib.sha256(after).hexdigest()
out={'complete':True,'head':p['head'],'source_tree':p['tree'],'inspected_current_published_views':rows,
     'inspected_model_diagnostics':models,'gallery_model_modules_unchanged_from_feature_head':historical,'unchanged_module_sha256':modules,
     'scope':'Selected screenshots inspected by eye, supported by machine checks of all 104 final published views. No claim that every image was individually inspected, every crown clears every roof, or that historical planting is attested. This is an incremental visual refinement, not a photographic-match certificate.',
     'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-final-manual-visual-review.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'complete':True,'head':p['head'],'inspected_current_views':len(rows),'inspected_model_diagnostics':len(models)}))
