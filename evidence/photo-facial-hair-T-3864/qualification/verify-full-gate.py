"""Prove all unchanged native gate declarations are covered by passing parts."""
from pathlib import Path
import collections,hashlib,json,re,subprocess
w=Path('work/facial-hair-eyelids-3864');candidate=json.loads((w/'frozen.json').read_text());tree=candidate['tree']
assert subprocess.check_output(['git','write-tree'],text=True).strip()==tree
subprocess.run(['git','diff','--quiet'],check=True)
catalog=json.loads((w/'step-catalog.json').read_text());assert catalog['source_tree']==tree
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert catalog['check_sh_sha256']==digest('tools/check.sh')
key=lambda s:(s['kind'],s['command'].strip(),s['label'])
source_keys={key(s)for s in catalog['steps']}
coverage=collections.Counter();parts=[]
for path in sorted([*w.glob('native-*-of*.json'), *Path('/workspace/work/photo-qual-a/chicago/4d/work/facial-hair-eyelids-3864').glob('native-*-of*.json')]):
 r=json.loads(path.read_text())
 if not r['passed']:continue
 assert r['source_tree']==tree and r['exit_code']==0 and r['cap_seconds']==600
 assert r['required_readers_and_base'] and r['check_sh_sha256']==catalog['check_sh_sha256']
 assert digest(r['log'])==r['log_sha256'] and digest(r['timings'])==r['timings_sha256']
 k,n=map(int,r['part'].split('/'))
 expected=[s for s in catalog['steps'] if s['every_part'] or (s['ordinal']-1)%n==k-1]
 timings=Path(r['timings']).read_text().splitlines()
 observed=collections.Counter()
 for line in timings:
  seconds,kind,command,label=line.split('\t',3);assert float(seconds)>=0
  observed[(kind,command.strip(),label)]+=1
 # test_check_harness.sh deliberately executes synthetic child harnesses. They
 # inherit CHECK_TIMINGS and append gate1/start-prerequisite fixture timings.
 # Require EVERY original command/kind/label exactly once; fixture records do
 # not count as source coverage and are retained intact in the hashed log.
 native=collections.Counter({q:v for q,v in observed.items()if q in source_keys})
 supplemental=sum(v for q,v in observed.items()if q not in source_keys)
 assert native==collections.Counter(key(s)for s in expected),r['part']
 if supplemental:assert any('test_check_harness.sh' in s['command']for s in expected),r['part']
 text=re.sub(r'\x1b\[[0-9;]*m','',Path(r['log']).read_text())
 assert f'CHECK PASS — part {k}/{n}: {len(expected)} steps, none red.' in text
 for s in expected:coverage[s['ordinal']]+=1
 parts.append({'scope':r['part'],'steps':len(expected),'supplemental_harness_fixture_timings':supplemental,'seconds':r['seconds'],'receipt':path.name,'log_sha256':r['log_sha256'],'timings_sha256':r['timings_sha256']})
missing=[s for s in catalog['steps']if s['ordinal']not in coverage]
summary={'source_tree':tree,'check_sh_sha256':catalog['check_sh_sha256'],'source_declarations':len(catalog['steps']),
 'covered_unique_declarations':len(coverage),'missing_count':len(missing),'all_original_checks_passed':not missing,
 'parts':parts,'method':'Unchanged original native harness; passing parts retain the original 600 second cap, required readers/base, exact command/kind/label counts and timing records. Nested harness-fixture timings remain supplemental and never count toward source coverage. Refined parts cover identical native ordinal sets.'}
(w/'complete-native-gate.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
assert not missing,'Full gate remains incomplete'
