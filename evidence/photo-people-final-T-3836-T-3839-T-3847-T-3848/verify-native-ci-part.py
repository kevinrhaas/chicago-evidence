import collections,hashlib,json,re,sys
from pathlib import Path
w=Path('work/eye-realism');job=int(sys.argv[1]);p=w/'remote-job-logs'/f'job-{job}.log'
proof=json.loads(Path(str(p)+'.json').read_text());q=json.loads((w/'release-test-merge.json').read_text());c=json.loads((w/'release-step-catalog.json').read_text())
assert proof['checkout']==q['head'] and proof['tree']==q['tree']==c['source_tree']
assert hashlib.sha256(p.read_bytes()).hexdigest()==proof['sha256']
raw=p.read_bytes().decode('utf-8');body=re.sub(r'\x1b\[[0-9;]*m','',raw)
matches=re.findall(r'CHECK PASS — part (\d+)/8: (\d+) steps, none red\.',body);assert len(matches)==1
k,count=map(int,matches[0]);expected=[s for s in c['steps'] if s['every_part'] or (s['ordinal']-1)%8==k-1]
assert len(expected)==count
display=lambda s:s['label']+(' (self-test: the assertions below are meant to fire)' if s['kind']=='selftest' else '')
all_labels={display(s) for s in c['steps']};seen=[]
for line in body.splitlines():
    if 'self-test | ' in line:continue
    marker=line.find('== ')
    if marker<0:continue
    label=line[marker+3:].strip()
    if label in all_labels:seen.append(label)
assert collections.Counter(seen)==collections.Counter(display(s)for s in expected),(k,len(seen),len(expected))
assert re.search(r'C4D_GATE_REQUIRE_READERS:\s*1\b',body) and re.search(r'C4D_GATE_REQUIRE_BASE:\s*1\b',body)
assert re.search(r'timeout --kill-after=5s 900s ./tools/check.sh --part',body)
r={'part':f'{k}/8','job':job,'sourceHead':q['sourceHead'],'checkout':q['head'],'sourceTree':q['tree'],'steps':count,'exactNativeLabelsVerified':True,'requiredReadersAndBase':True,'existingCICapSeconds':900,'check_sh_sha256':c['check_sh_sha256'],'log_sha256':proof['sha256'],'log':str(p),'coveredOrdinals':[s['ordinal']for s in expected],'method':'Exact expected native labels and original final CHECK PASS on the pinned combined checkout. Existing CI900second cap is unmodified; authored source separately passed every original local600second partition.'}
(w/f'native-ci-part-{k}.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({key:r[key]for key in ['part','job','sourceTree','steps','exactNativeLabelsVerified','requiredReadersAndBase']}))
