import datetime,hashlib,json,re
from pathlib import Path
w=Path('work/eye-realism');load=lambda name:json.loads((w/name).read_text())
q=load('release-test-merge.json');s=load('final-workflow-jobs.json');catalog=load('release-step-catalog.json')
assert catalog['source_tree']==q['tree'] and len(catalog['steps'])==q['nativeDeclarations']==1464
assert len(s['sourceCI'])==3 and len(s['publishedRuns'])==30
for r in s['sourceCI']:
 assert r['sha']==q['sourceHead'] and r['event']=='pull_request'
 assert r['status']=='completed' and r['conclusion']=='success'
for r in s['publishedRuns']:
 assert r['sha']==q['head'] and r['branch']==q['branch'] and r['event']=='workflow_dispatch'
 assert r['status']=='completed' and r['conclusion']=='success'
native=s['sourceJobs']['46200807940'];assert len(native)==9
byname={j['name']:j for j in native};assert set(byname)=={'gate'}|{f'gate part {k}/8'for k in range(1,9)}
for j in native:
 assert j['status']=='completed' and j['conclusion']=='success' and j['head_sha']==q['sourceHead']
covered=set();parts=[]
for k in range(1,9):
 p=load(f'native-ci-part-{k}.json');assert p['job']==byname[f'gate part {k}/8']['id']
 assert p['checkout']==q['head'] and p['sourceTree']==q['tree'] and p['sourceHead']==q['sourceHead']
 assert p['exactNativeLabelsVerified'] and p['requiredReadersAndBase']
 assert p['check_sh_sha256']==q['check_sh_sha256']==catalog['check_sh_sha256']
 assert hashlib.sha256(Path(p['log']).read_bytes()).hexdigest()==p['log_sha256']
 expected={x['ordinal']for x in catalog['steps']if x['every_part']or(x['ordinal']-1)%8==k-1}
 assert set(p['coveredOrdinals'])==expected
 covered.update(expected);parts.append(p)
assert covered=={x['ordinal']for x in catalog['steps']} and len(covered)==1464
agg=load('native-ci-aggregate.json');assert agg['job']==byname['gate']['id'] and agg['conclusion']=='success'
assert agg['sourceHead']==q['sourceHead'] and agg['allEightPartsSuccess']
assert hashlib.sha256(Path(agg['log']).read_bytes()).hexdigest()==agg['log_sha256']
other=load('completed-source-qualified.json');required=[]
markers={'humans':['all 8 files reproduce byte for byte','288 human GLB(s) opened at 1280x800 and 390x780; OK'],'moving-frames':['PASS — every moving frame inside the ceiling'],'upload-release':['PASS upload release: 32 checks']}
alljobs=[j for rows in s['sourceJobs'].values()for j in rows]
for p in other['requiredJobs']:
 j=next(j for j in alljobs if j['id']==p['job'])
 assert j['name']==p['name'] and j['status']=='completed' and j['conclusion']=='success'
 assert p['checkout']==q['head'] and p['tree']==q['tree']
 raw=Path(p['file']).read_bytes();assert hashlib.sha256(raw).hexdigest()==p['sha256']
 assert all(t in raw.decode('utf-8')for t in markers[p['name']]);required.append(p)
assert {p['name']for p in required}==set(markers)
skipped=[{'job':j['id'],'name':j['name'],'conclusion':j['conclusion']}for j in alljobs if j['conclusion']=='skipped']
assert len(skipped)==5
manifest=load('published-smoke-runs.json');pairs=set();pub=[]
assert len(manifest['runs'])==30 and manifest['head']==q['head'] and manifest['sourceTree']==q['tree']
for r in manifest['runs']:
 p=load(f"published-ci-{r['viewport']}-stage-{r['stage']}.json")
 assert p['run']==r['databaseId'] and p['published'] and p['conclusion']=='success'
 assert p['sourceTree']==q['tree'] and p['checkout']==q['head'] and p['sourceHead']==q['sourceHead']
 assert p['zeroPageErrors'] and p['originalFinalSmokePass']
 current=next(run for run in s['publishedRuns']if run['id']==p['run'])
 js=[j for j in s['publishedJobs'][str(p['run'])]if j['run_attempt']==current['attempt']];assert len(js)==1;j=js[0]
 assert j['id']==p['job'] and j['name']=='smoke' and j['head_sha']==q['head']
 assert j['status']=='completed' and j['conclusion']=='success'
 assert hashlib.sha256(Path(p['log']).read_bytes()).hexdigest()==p['log_sha256']
 pairs.add((p['stage'],p['viewport']));pub.append(p)
assert pairs=={(k,v)for k in range(1,16)for v in ['desktop','mobile']}
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
retries=[json.loads(p.read_text())for p in w.glob('*attempt-*-failure.json')]
published={'at':now,'sourceHead':q['sourceHead'],'checkout':q['head'],'sourceTree':q['tree'],'scopes':30,'all15StagesBothViewports':True,'published':True,'zeroPageErrors':True,'originalAssertionsPreserved':True,'runs':sorted(pub,key=lambda p:(p['stage'],p['viewport'])),'retainedFailedAttempts':retries}
(w/'published-smoke-qualification.json').write_text(json.dumps(published,indent=2)+'\n')
report={'at':now,'sourceHead':q['sourceHead'],'checkout':q['head'],'sourceTree':q['tree'],'baseHead':q['baseHead'],'sourceWorkflows':s['sourceCI'],'native':{'declarations':1464,'all1464DeclarationsCovered':True,'all8PartsSuccess':True,'requiredAggregateSuccess':True,'requiredReadersAndBase':True,'check_sh_sha256':q['check_sh_sha256'],'existingCICapSeconds':900,'parts':[{'part':p['part'],'job':p['job'],'steps':p['steps'],'log_sha256':p['log_sha256']}for p in parts],'aggregate':agg},'published':{'scopes':30,'all15StagesBothViewports':True,'zeroPageErrors':True,'proof':'published-smoke-qualification.json'},'otherRequiredJobs':required,'optionalSkippedJobs':skipped,'releaseQualificationComplete':True,'scope':'Actual combined dev candidate. No assertion, partition or workflow cap changed for qualification. SwiftShader evidence does not measure physical GPU crowd performance.'}
(w/'release-ci-qualification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'sourceHead':q['sourceHead'],'sourceTree':q['tree'],'nativeDeclarations':1464,'nativeParts':8,'aggregate':'success','publishedScopes':30,'all15StagesBothViewports':True,'zeroPageErrors':True,'otherRequiredJobs':[p['name']for p in required],'releaseQualificationComplete':True},indent=2))
