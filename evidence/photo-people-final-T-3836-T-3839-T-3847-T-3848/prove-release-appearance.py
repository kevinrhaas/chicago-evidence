from pathlib import Path
import json, subprocess, hashlib, datetime
w=Path('work/eye-realism')
q=json.loads((w/'release-test-merge.json').read_text())
c=json.loads((w/'candidate.json').read_text())
app=Path(q['qaLocalCheckout']); prefix='chicago/4d/'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert subprocess.check_output(['git','rev-parse','HEAD^{tree}'],cwd=app,text=True).strip()==q['tree']
assert not subprocess.check_output(['git','status','--porcelain'],cwd=app,text=True).strip()
before=json.loads((w/'retired-a96-source-index/appearance-inputs.json').read_text())
changed=[]
for p,h in before['files'].items():
    now=sha(app/p)
    if now!=h: changed.append({'file':p,'captured_sha256':h,'release_sha256':now})
expected={'renderers/web/js/'+p+'.js' for p in ['changelog','human-days','main','street-talk','crowd','city-context','city-fire']}
assert {x['file'] for x in changed}==expected
for x in changed:
    assert (app/x['file']).read_bytes()==subprocess.check_output(['git','show',q['baseHead']+':'+prefix+x['file']])
    x['exact_upstream_bytes']=True
exact={}; hosts={}
for p,h in c['source_modules'].items():
    now=sha(app/p)
    if now==h: exact[p]=now
    else:
        assert p=='renderers/web/js/crowd.js'
        hosts[p]={'authored_sha256':h,'release_sha256':now,'exact_upstream_bytes':True}
assert len(exact)==7 and len(hosts)==1
assert all(sha(app/p)==h for p,h in c['skin_assets'].items())
run=lambda args:subprocess.check_output(args,text=True).strip()
paths=run(['git','diff','--name-only',c['parent'],q['sourceHead']]).splitlines()
same=[]; shared=[]
for p in paths:
    a=run(['git','rev-parse',q['authoredTree']+':'+p])
    b=run(['git','rev-parse',q['tree']+':'+p])
    (same if a==b else shared).append(p)
assert len(paths)==128 and set(shared)=={prefix+'docs/LIBERTIES.md',prefix+'data/liberties.json'}
base_md=subprocess.check_output(['git','show',c['parent']+':'+prefix+'docs/LIBERTIES.md'])
own_md=Path('docs/LIBERTIES.md').read_bytes(); assert own_md.startswith(base_md)
append=own_md[len(base_md):]; assert append in (app/'docs/LIBERTIES.md').read_bytes()
r={'capturedSourceTree':c['appearance_evidence_tree'],'authoredSourceTree':c['tree'],
   'releaseTestTree':q['tree'],'releaseTestCommit':q['head'],'baseHead':q['baseHead'],
   'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
   'exactCapturedAppearanceRuntimeFiles':len(before['files'])-len(changed),
   'changedHostModules':changed,'exactIndividualRenderingModules':exact,
   'changedCrowdHostModule':hosts,'exactSkinImages':c['skin_assets'],
   'authoredPathsTotal':128,'authoredPathsExact':len(same),'sharedUpstreamRecords':shared,
   'ownLibertiesAppendExact':True,'ownLibertiesAppendBytes':len(append),
   'combinedLibertiesCompilerCheck':'PASS; release-liberties-check.log',
   'combinedSourceIndexCompilerCheck':'PASS; release-source-index-check.log',
   'nativeReleaseDeclarations':q['nativeDeclarations'],
   'scope':'The original31 app images retain their a96 metadata. All individual face/head/skin/body/hair/eye inputs and seven individual rendering modules remain exact. Seven scene/crowd host modules have exact upstream dev bytes. Combined native CI and all30 published browser scopes target this actual GitHub test tree. This is preservation evidence, not physical GPU timing.'}
(w/'release-appearance-preservation.json').write_text(json.dumps(r,indent=2)+'\n')
print('PASS:',r['exactCapturedAppearanceRuntimeFiles'],'captured appearance/runtime files exact;',len(same),'of128 authored paths exact; own liberties append exact; seven individual face modules and four skin images exact.')
