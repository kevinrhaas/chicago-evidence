import hashlib,json,re,sys
from pathlib import Path
w=Path('work/eye-realism');q=json.loads((w/'release-test-merge.json').read_text())
jobs=json.loads((w/'native-aggregate-fresh-jobs.json').read_text())['jobs'];gate=[j for j in jobs if j['name']=='gate'];assert len(gate)==1;gate=gate[0]
assert len(jobs)==9 and all(j['status']=='completed'and j['conclusion']=='success'and j['head_sha']==q['sourceHead']for j in jobs)
expected=json.loads(sys.argv[1]);p=w/'remote-job-logs'/f"job-{gate['id']}.log";raw=p.read_bytes();log=raw.decode('utf-8')
assert len(raw)==expected['utf8Bytes']and len(log)==expected['codepoints']
assert log.count('\n')==expected['lineFeeds']and log.count('\r')==expected['carriageReturns']and log.endswith('\n')==expected['endsWithNewline']
assert re.search(r'PARTS_RESULT:\s*success',log)and'test "$PARTS_RESULT" = success'in log
for k in range(1,9):
 r=json.loads((w/f'native-ci-part-{k}.json').read_text());j=next(j for j in jobs if j['name']==f'gate part {k}/8')
 assert r['job']==j['id']and r['sourceTree']==q['tree']and r['checkout']==q['head']and r['exactNativeLabelsVerified']
report={'job':gate['id'],'url':gate['html_url'],'sourceHead':q['sourceHead'],'coveredThroughPartsTree':q['tree'],'conclusion':'success','allEightPartsSuccess':True,'log':str(p),'log_sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'method':'Original required aggregate gate test passed with PARTS_RESULT=success; all eight actual successful matrix job IDs match the verified part receipts. This aggregate performs no source checkout. Exact decoded UTF-8 byte/codepoint/newline counts are preserved.'}
(w/'native-ci-aggregate.json').write_text(json.dumps(report,indent=2)+'\n');Path(str(p)+'.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
