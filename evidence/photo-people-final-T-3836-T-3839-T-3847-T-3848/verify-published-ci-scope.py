import hashlib,json,re,sys
from pathlib import Path
w=Path('work/eye-realism'); job=int(sys.argv[1])
jobs=json.loads((w/'published-ci-jobs.json').read_text())['runs']
matches=[(r,j) for r in jobs for j in r['jobs'] if j['id']==job]
assert len(matches)==1
r,j=matches[0];q=json.loads((w/'release-test-merge.json').read_text())
assert j['name']=='smoke' and j['status']=='completed' and j['conclusion']=='success'
assert r['head']==j['head_sha']==q['head']
p=w/'remote-job-logs'/f'job-{job}.log';proof=json.loads(Path(str(p)+'.json').read_text())
assert proof['checkout']==q['head'] and proof['tree']==q['tree']
assert hashlib.sha256(p.read_bytes()).hexdigest()==proof['sha256']
body=re.sub(r'\x1b\[[0-9;]*m','',p.read_text())
assert re.search(r'Run node tools/smoke_renderer\.mjs --published',body)
assert re.findall(r'SMOKE_VIEWPORT:\s*(\w+)',body)==[r['viewport']]
assert re.findall(r'SMOKE_STAGE:\s*(\d+)',body)==[str(r['stage'])]
size={'desktop':'1280x800','mobile':'390x780'}[r['viewport']]
assert re.search(r'pass\s+'+r['viewport']+' '+size+r': zero page errors',body)
finals=re.findall(r'^\S+\s+(SMOKE PASS|SMOKE FAIL[^\n]*)\s*$',body,re.M)
assert finals==['SMOKE PASS'],finals
sections=re.findall(r'(\d+) staged-section check\(s\) \(stage (\d+) of 15\), (\d+) always-on check\(s\)',body)
assert len(sections)==1 and int(sections[0][1])==r['stage']
assert int(sections[0][0])>0 and int(sections[0][2])>0
report={'run':r['id'],'job':job,'url':j['html_url'],'stage':r['stage'],'viewport':r['viewport'],'size':size,'sourceHead':q['sourceHead'],'checkout':q['head'],'sourceTree':q['tree'],'published':True,'conclusion':'success','stagedChecks':int(sections[0][0]),'alwaysOnChecks':int(sections[0][2]),'zeroPageErrors':True,'originalFinalSmokePass':True,'log':str(p),'log_sha256':proof['sha256']}
(w/f"published-ci-{r['viewport']}-stage-{r['stage']}.json").write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['run','stage','viewport','conclusion','stagedChecks','alwaysOnChecks','zeroPageErrors']}))
