import json,sys,re,hashlib,subprocess
from pathlib import Path
job=sys.argv[1];assert job.isdigit();expected=json.loads(sys.argv[2]);w=Path('work/eye-realism')
p=w/'remote-job-logs'/('job-'+job+'.log');data=p.read_bytes();log=data.decode('utf-8')
assert len(data)==expected['utf8Bytes'] and len(log)==expected['codepoints']
assert log.count('\n')==expected['lineFeeds'] and log.count('\r')==expected['carriageReturns']
assert log.endswith('\n')==expected['endsWithNewline']
q=json.loads((w/'release-test-merge.json').read_text());m=re.search(r'git log -1 --format=%H[^\n]*\n[^\n]*?\b([0-9a-f]{40})\b',log)
assert m and m.group(1)==q['head'];tree=subprocess.check_output(['git','rev-parse',m.group(1)+'^{tree}'],text=True).strip();assert tree==q['tree']
r={'job':int(job),'checkout':m.group(1),'tree':tree,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'file':str(p),'method':'GitHub connector decoded UTF-8 log written with apply_patch; UTF-8 byte, Unicode codepoint, LF, CR and trailing-newline counts verified against the original connector string.'}
Path(str(p)+'.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
