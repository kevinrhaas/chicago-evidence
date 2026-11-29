import concurrent.futures,datetime,hashlib,json,subprocess,sys,urllib.request
from pathlib import Path
w=Path('work/eye-realism');load=lambda n:json.loads((w/n).read_text())
q=load('release-test-merge.json');merged=load('merge-result.json');assert merged['merged'] and merged['sha']
base='https://dev.chicago.polecat.live/4d/dev/'
def get(path):
 url=base+path+'?photo_faces='+q['sourceHead']
 request=urllib.request.Request(url,headers={'Cache-Control':'no-cache'})
 with urllib.request.urlopen(request,timeout=30)as r:
  data=r.read();return data,{'url':url,'status':r.status,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'etag':r.headers.get('ETag'),'lastModified':r.headers.get('Last-Modified')}
data,startReceipt=get('build.json');build=json.loads(data)
assert build['tier']=='dev' and build['ref']=='refs/heads/dev' and build['host']=='dev.chicago.polecat.live'
live=subprocess.run(['git','rev-parse','--verify',build['sha']+'^{commit}'],text=True,capture_output=True)
if live.returncode:
 print(json.dumps({'status':'pending','liveBuild':build,'reason':'Live commit is not in the locally fetched dev history yet; fetch dev and retry.'}));sys.exit(75)
live=live.stdout.strip()
if subprocess.run(['git','merge-base','--is-ancestor',merged['sha'],live],capture_output=True).returncode:
 print(json.dumps({'status':'pending','liveBuild':build,'mergeCommit':merged['sha'],'reason':'Live build does not contain the merged change yet.'}));sys.exit(75)
view=load('release-native-eyes/dorothy-open.png.json');appearance=load('release-appearance-preservation.json')
module_hashes=view['modules'];assessment=None
if(w/'postmerge-upstream-assessment.json').exists():
 assessment=load('postmerge-upstream-assessment.json')
 assert assessment['actualMergeCommit']==merged['sha'] and assessment['focusedIntegrationComplete']
 assert assessment['ownPathsExactToTestedCandidate']==127 and assessment['allTestedHumanHostLinesPreservedInOrder']
 module_hashes=assessment['expectedModules']
 assert all(module_hashes[name]==sha for name,sha in view['modules'].items()if name!='humans.js')
expected={'walk/js/'+name:sha for name,sha in module_hashes.items()}
expected.update({'data/'+p.removeprefix('assets/'):sha for p,sha in appearance['exactSkinImages'].items()})
assert len(expected)==12 and len(view['modules'])==8 and len(appearance['exactSkinImages'])==4
def check(item):
 path,sha=item;_,receipt=get(path);receipt.update(expected_sha256=sha,match=receipt['sha256']==sha)
 assert receipt['match'],json.dumps(receipt);return receipt
with concurrent.futures.ThreadPoolExecutor(max_workers=6)as pool:checked=list(pool.map(check,expected.items()))
data,endReceipt=get('build.json');after=json.loads(data);assert after['sha']==build['sha'],'The deployment changed during verification; retry against one coherent build.'
report={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'url':base,'deployed':True,'sourceHead':q['sourceHead'],'qualifiedTree':q['tree'],'actualMergeTree':merged['tree'],'mergeCommit':merged['sha'],'liveCommit':live,'mergeIsAncestorOfLive':True,'liveBuild':build,'buildStartReceipt':startReceipt,'buildEndReceipt':endReceipt,'exactModules':8,'exactNewSkinImages':4,'httpFiles':checked,'upstreamAssessment':'postmerge-upstream-assessment.json'if assessment else None,'method':'Direct HTTP reads bypass the service worker and compare all eight face/crowd JS modules and all four new full-head skin/front JPGs. Seven modules and all images match the earlier full qualification; the additive humans.js ready-level host comes from the audited actual merge and passed five focused integration checks. Fetched git ancestry proves the live dev build includes this merge.'}
(w/'merged-dev-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'deployed':True,'url':base,'mergeCommit':merged['sha'],'liveCommit':live,'exactModules':8,'exactNewSkinImages':4},indent=2))
