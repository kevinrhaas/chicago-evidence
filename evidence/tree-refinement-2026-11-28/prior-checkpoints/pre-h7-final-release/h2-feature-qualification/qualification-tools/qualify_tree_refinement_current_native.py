"""Qualify the exact current source and complete supported partition coverage."""
import datetime,hashlib,json,re,subprocess
from pathlib import Path
W=Path('/workspace/work');R=W/'better-trees-refinement'
def digest(p):return hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def qualify():
 proof=json.load((W/'tree-refinement-current-native-source.json').open());parts=[];totals=set();coverage=[0]*32
 for part in proof['native_parts']:
  k,n=map(int,part.split('/'));assert n in (4,8,16,32) and 1<=k<=n
  r=json.load((W/f"{proof['native_prefix']}-part{k}of{n}.json").open())
  assert r['part']==part and r['kind']=='native' and r['passed'] and r['exit_code']==0 and not r['timed_out']
  assert r['source_tree']==proof['candidate_tree'] and r['source_sha256']==proof['source_sha256']
  assert all(r['execution_env'][k]==v for k,v in proof['native_execution_env'].items())
  assert digest(r['log'])==r['log_sha256']
  raw=re.sub(r'\x1b\[[0-9;]*m','',Path(r['log']).read_text(errors='replace'))
  m=re.search(rf'^CHECK PASS — part {part}: (\d+) steps, none red\.$',raw,re.M);assert m,(part,'missing full footer')
  other=re.search(rf'This is part {k} of {n}; the other (\d+) steps',raw);assert other
  totals.add(int(m[1])+int(other[1]));parts.append({**{p:r[p] for p in ['part','elapsed_s','log','log_sha256','time_utc']},'steps':int(m[1])})
  for i in range(32):
   if i%n==k-1:coverage[i]+=1
 expected=proof['runtime_steps'];prerequisites=proof['every_part_steps']
 assert expected==proof['declared_steps']+prerequisites
 assert totals=={expected},totals
 assert sum(p['steps'] for p in parts)-prerequisites*(len(parts)-1)==expected
 assert coverage==[1]*32,coverage
 for path,h in proof['source_sha256'].items():assert digest(R/path)==h,path
 for path in proof.get('source_absent',[]):assert not (R/path).exists(),path
 assert not subprocess.check_output(['git','diff','--name-only'],cwd=R).strip()
 assert not subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=R).strip()
 assert subprocess.check_output(['git','write-tree'],cwd=R,text=True).strip()==proof['candidate_tree']
 return {'complete':True,'declared_steps':proof['declared_steps'],'every_part_steps':prerequisites,'unique_runtime_steps':expected,'all_planned_parts_passed':True,'all32_residues_exactly_once':True,'coverage32':coverage,'source_tree':proof['candidate_tree'],'base':proof['base'],'source_sha256':proof['source_sha256'],'parts':parts,'scope':'Complete Native on the exact frozen working source. All prior-source and incomplete attempts are excluded. Shared prerequisites are repeated in every partition. No browser smoke or hardware timing pass is claimed here.','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
if __name__=='__main__':
 out=qualify();(W/'tree-refinement-current-native-qualification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('source_sha256','parts','coverage32')}))
