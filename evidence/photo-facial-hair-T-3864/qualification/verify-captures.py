import datetime,hashlib,json,subprocess
from pathlib import Path
w=Path('work/facial-hair-eyelids-3864');q=json.loads((w/'release-test-merge.json').read_text());proof=json.loads((w/'final/capture-proof.json').read_text());assert proof['base']==q['head']and proof['tree']==q['tree']and not proof['errors']
def blob(path):return subprocess.check_output(['git','show',q['head']+':chicago/4d/'+path])
assert len(proof['moduleHashes'])==8
for name,sha in proof['moduleHashes'].items():assert hashlib.sha256(blob('renderers/web/js/'+name)).hexdigest()==sha,name
for path,sha in proof['assetHashes'].items():
 assert path.startswith('data/humans/web/'),path
 assert hashlib.sha256(blob('assets/'+path.removeprefix('data/'))).hexdigest()==sha,path
files=sorted((w/'final').glob('*.png.json'));assert len(files)==58
frames=[];budget=[];hair=[];skin=[]
records={r['id']:r for name in ['pilot','children','historical']for r in json.loads(blob('assets/humans/web/photo_faces/'+name+'/review.json'))['faces']}
expected_people={'pa1904_glessner_john_j_c1900_charles_nelson','pa1904_mckinlock_george_a','pa1904_otis_f_r','pa1904_buckingham_e','pa1904_shortall_john_g','glessner_john_j','pa1904_keith_elbridge_g','pa1904_clark_john_m','pa1904_field_marshall','pa1904_glessner_john_j_c1900_august_billings','pa1904_gorton_frank_s','pa1904_kimball_william_w','pa1904_pike_eugene_s','pa1904_walker_henry_h','pa1904_grey_w_l','pa1904_grey_mrs_w_l','pa1904_stirling_william_r_c1900_dorothy_sterling','pa1904_stirling_william_r_c1900_alice_m_sterling','glessner_williamson_martha_l','glessner_frances_m'}
extra=json.loads((w/'skin-review-people.json').read_text())['selected'];assert len(extra)==7
expected_people|={'pa1904_henderson_mrs_charles_m_c1900_arthur_george_parker'}|{r['person']for r in extra};assert len(expected_people)==28
original_names=['charles','mckinlock','otis','buckingham','shortall','john','keith','clark','field','august','gorton','kimball','pike','walker','william','sarah','dorothy','alice','martha','frances']
required={n+'-front-in-app-face.png'for n in original_names}
required|={n+'-'+side+'-in-app-face.png'for n in ['charles','mckinlock','otis','buckingham','shortall']for side in ['left','right']}
required|={n+'-'+state+'-in-app-eyes.png'for n in ['sarah','dorothy','alice']for state in ['open','mid','closed']}
required|={n+'-'+mode+'-in-app-face.png'for n in ['charles','mckinlock','otis']for mode in ['mobile','light']};assert len(required)==45
required|={'arthur-'+side+'-in-app-face.png'for side in ['front','left','right','mobile','light']}
required.add('arthur-neck-in-app-bodice.png');required|={r['key']+'-front-in-app-face.png'for r in extra};assert len(required)==58
assert {Path(str(p)[:-5]).name for p in files}==required,'All original45 frames and all13 added skin frames are mandatory'
assert proof['nativePublishedSourceWithoutOverrides']and proof['actualAppImages']==58 and proof['people']==28
for p in files:
 m=json.loads(p.read_text());im=Path(str(p)[:-5]);assert m['sourceTree']==q['tree']and not m['errors']and m['year']=='1904'and m['assetQueuesAwaited']
 assert all(proof['moduleHashes'][n]==v for n,v in m['moduleHashes'].items())
 assert all(proof['assetHashes'][n]==v for n,v in m['assetHashes'].items())
 assert not m.get('diagnosticOnly')and not m.get('diagnosticTextureOverride'),'Diagnostic overrides never qualify the published source'
 s=m['skinUniforms'];assert s['person']==m['personId']and s['photoId']==m['photoId']and s['materials']
 record=records.get(m['photoId']);colour=bool(record and not record.get('historical',{}).get('monochrome')and not s['ownSkinSheet'])
 if record:assert max(abs(a-b)for a,b in zip(s['referenceTone'],record['tone_rgb']))<1e-9
 for material in s['materials']:
  tone=material['bodyTone'];assert tone is not None and len(tone)==4 and all(abs(x)<1e-12 for x in material['emissive'])
  assert 'chicago-skin-v4'in material['programKey']
  if colour:
   assert tone[3]==1 and max(abs(a-b)for a,b in zip(tone[:3],record['tone_rgb']))<1e-6,'Actual GPU body tone must be the face reference\'s own linear RGB'
  else:assert tone==[0,0,0,0],'Existing monochrome/whole-head/stock palette path must stay intact'
 skin.append({'image':im.name,'person':m['personId'],'photo':m['photoId'],'colourReferenceBodyToneVerified':colour,'nativeGPUUniforms':s['materials']})
 b=m.get('photoPages')
 if b:
  assert b['pendingPages']==0 and b['pendingBytes']==0 and b['residentPages']<=b['pageLimit']and b['residentBytes']<=b['byteLimit']
  budget.append({'image':im.name,'lod':m['lod'],**b})
 h=m['hair'];lod=m['lod']
 if lod>=2:
  assert not h['photoRootFieldDecoded'] and not h['facialDraws'],'Light must add no photographic facial geometry'
 field=(record or{}).get('facial_hair')
 if field and lod<=1:
  kind=field['kind'];maximum=({0:800,1:360}if kind=='beard'else{0:220,1:100})[lod]
  count=h['grown']['facial']['photo_facial'];assert 0<count<=maximum and h['photoRootFieldDecoded']
  assert len(h['facialDraws'])==1 and h['admitted'];g=h['facialDraws'][0];assert g['visible']
  assert .0001<g['maxRibbonWidthM']<.00036,'actual photo ribbons must be fine rather than coarse bright blades'
  assert g['vertices']==count*(8 if lod==0 else 6) and g['triangles']==count*(6 if lod==0 else 4)
  assert h['addedTriangles']==g['triangles'] and h['chargedTriangles']>=h['addedTriangles']
  assert all(abs(a-b)<1e-6 for a,b in zip(g['colour'],field['colour_linear']))
  assert g['environment']==2.1 and g['environmentScale']==2.1,'pale hair receives the same sky-fill scale as skin'
  hair.append({'image':im.name,'person':m['personId'],'kind':kind,'lod':lod,'cards':count,'maxRibbonWidthM':g['maxRibbonWidthM'],'actualTypedBufferBytes':g['attributeBytes']+g['indexBytes']+g['morphBytes'],'rendererOverheadExcluded':True,'addedTriangles':h['addedTriangles'],'admitted':True})
 frames.append({'image':im.name,'sha256':hashlib.sha256(im.read_bytes()).hexdigest(),'person':m['personId'],'lod':m['lod'],'frame':m['frame'],'blink':m['naturalBlink']})
assert {f['person']for f in frames}==expected_people
reviews=json.loads((w/'manual-app-review.json').read_text());seen={}
for group in reviews['groups']:
 assert group['checkout']==q['head']
 for r in group['images']:
  assert r['image']not in seen;seen[r['image']]=r['sha256']
assert seen=={f['image']:f['sha256']for f in frames},'Every final app PNG needs an actual manual review'
r={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checkout':q['head'],'sourceTree':q['tree'],'authoredTree':q['authoredTree'],'actualAppImages':58,'people':len({f['person']for f in frames}),'allOriginal45FramesRetained':True,'allPNGHashesManuallyReviewed':True,'all8RendererModulesExact':True,'loadedPhotoAssetsExact':len(proof['assetHashes']),'allObservedPhotoPagesWithinOriginalLimits':True,'allObservedQueuesSettled':True,'errors':[],'hardwareGPUFPSMeasured':False,'frames':frames,'photoPageObservations':budget,'facialHairObservations':hair,'nativeSkinUniformObservations':skin,'sameReferenceBodyToneVerifiedOnActualGPU':True,'photographedHairPalettesAndAdmissionVerified':True,'LightAddedFacialGeometry':0,'limitations':'Skin-texture reconstruction and existing head geometry remain approximations; unseen fine facial detail remains reconstructed. No perfect photographic reconstruction or physical-GPU frame-rate claim.'}
(w/'capture-budget-summary.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k]for k in ['checkout','sourceTree','actualAppImages','people','allPNGHashesManuallyReviewed','loadedPhotoAssetsExact','allObservedPhotoPagesWithinOriginalLimits','errors']},indent=2))
