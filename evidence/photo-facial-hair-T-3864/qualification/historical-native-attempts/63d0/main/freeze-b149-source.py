"""Freeze the complete integrated tree and replicate it in the owned QA checkout."""
import datetime,hashlib,json,subprocess
from pathlib import Path
app=Path.cwd();root=Path(subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip());w=app/'work/facial-hair-eyelids-3864'
base='0782f2f2181b369bf0eb4443142dd9a2911b8ff1';dev='b149e08dd8c1062a56f4fcf1e4f02940972fa1e9';previous='c82965eae3532f88f4e3b661854757f793996429'
def git(*args,cwd=root):return subprocess.check_output(['git',*args],cwd=cwd,text=True).strip()
assert git('rev-parse','HEAD')==base and git('rev-parse','MERGE_HEAD')==dev
assert not git('diff','--name-only')and not git('diff','--name-only','--diff-filter=U')
subprocess.run(['git','diff','--cached','--check'],cwd=root,check=True)
audit=json.loads((w/'devb149-integration-audit.json').read_text());assert audit['allFeatureCodeAndPhotoAssetsExact']and audit['allIncomingNonOverlappingFilesExact']
tree=git('write-tree');assert tree==audit['tree']=='63d0aa849b775a1028413a2fafa20e9551543893'
skin=json.loads((w/'skin-continuity-audit.json').read_text());rebuild=json.loads((w/'skin-continuity-rebuild-proof.json').read_text())
assert skin['people']==411 and skin['allOriginalSourceAndHeadFitRecordsPreserved']and skin['originalTextureBudgetsPreserved']
assert rebuild['originalProducersAllPassed']and rebuild['allImagesAndScalpShellsExactAcrossMetadataCorrection']
for p,sha in rebuild['sourceCodeSHA256'].items():assert hashlib.sha256((app/p).read_bytes()).hexdigest()==sha
catalog=json.loads((w/'step-catalog.json').read_text());plan=json.loads((w/'qualification-plan.json').read_text());assert catalog['source_tree']==plan['sourceTree']==tree and len(catalog['steps'])==plan['declarations']==1480
assert len(plan['parts'])==32 and plan['capSeconds']==600
integration=set(git('diff','--cached','--name-only').splitlines())
feature=set(git('diff','--cached','--name-only',dev).splitlines())
paths=integration|feature;assert paths and all(p.startswith('chicago/4d/')for p in paths)
deleted=sorted(p for p in paths if not(root/p).exists())
files={p:hashlib.sha256((root/p).read_bytes()).hexdigest()for p in sorted(paths)if p not in deleted}
f={'tree':tree,'base':base,'branch':git('branch','--show-current'),'integrationDev':dev,'featureAuthoredHead':base,'tickets':['T-3864','T-3881'],'frozen_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'deletedPaths':deleted,'integrationDeltaPaths':sorted(integration),'wholeFeaturePRDeltaPaths':sorted(feature),'baselineReviewedQ':previous,'priorCandidateEvidenceCommit':'dacb569','fullOriginalNativeRequiredBeforeAuthoredCommit':True,'nativeDeclarations':1480,'nativeScopeCount':32,'skinCalibration':'Unchanged65percent fictional-adult skin-only softening and same-reference exposed-skin hue with0.85..1.15 value; original child treatment.','preservation':'All75 non-canonical feature paths and109 incoming non-overlapping paths exactly preserved; three canonical metadata conflicts resolved with original writers.'}
(w/'frozen.json').write_text(json.dumps(f,indent=2)+'\n')
patch=w/'candidate.patch';patch.write_bytes(subprocess.check_output(['git','diff','--cached','--binary'],cwd=root))
aux=Path('/workspace/work/photo-qual-a')
assert git('rev-parse','HEAD',cwd=aux)==previous and not git('status','--porcelain',cwd=aux)
assert git('branch','--show-current',cwd=aux)==''
subprocess.run(['git','reset','--hard','--quiet',base],cwd=aux,check=True)
subprocess.run(['git','apply','--index','--binary',str(patch)],cwd=aux,check=True)
assert git('write-tree',cwd=aux)==tree
subprocess.run(['git','diff','--quiet'],cwd=aux,check=True)
for p,sha in files.items():assert hashlib.sha256((aux/p).read_bytes()).hexdigest()==sha,p
assert all(not(aux/p).exists()for p in deleted)
(w/'PAUSE').unlink(missing_ok=True)
s=json.loads((w/'CURRENT-STATE.json').read_text());s.update(state='Current dev b149 integrated; complete exact tree frozen in both owned checkouts. All1480 original declarations run again in32 unchanged original scopes under600s each, required readers/base; drape scope10/32 first alone. No new authored commit, merge or deployment yet.',sourceTree=tree,sourceFrozen=True,sourceMustRemainUntouched=True,sourceFrozenAt=f['frozen_at'],ownedAuxExactTree=tree,nativeSessions={},fullOriginalNativeRequiredAgain=True,actualCurrentAppImagesComplete=False,manualCurrentQReviewCompleted=False,appBudgetVerificationPassed=False,qaPublisherPassed=False,dispatchComplete=False,sourceCIStatusLastObserved='Prior candidate all8 native parts passed; aggregate last queued; source jobs passed. Superseded by dev b149 integration.',publishedCIStatusLastObserved='Prior candidate phone13 passed,29 owned obsolete scopes retired. All30 scopes required on refreshed candidate.')
(w/'CURRENT-STATE.json').write_text(json.dumps(s,indent=2)+'\n')
print(json.dumps({'tree':tree,'frozenPaths':len(files),'deletedPaths':deleted,'originalNativeDeclarations':1480,'originalScopes':32,'quietFirst':plan['quietFirst'],'ownedAuxExact':True,'candidatePatchSHA256':hashlib.sha256(patch.read_bytes()).hexdigest()},indent=2))
