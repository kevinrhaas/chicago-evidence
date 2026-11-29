"""Qualify the actual eight CI Native checkouts, never an earlier local source."""
import datetime,hashlib,json,re,subprocess
from pathlib import Path
from living_flora_source import load,W,R,git_env
from vegetation_exact_note_folds import verify_folds

def plain(raw):
 raw=re.sub(r'\x1b\[[0-9;]*m','',raw)
 return '\n'.join(re.sub(r'^.*?\d{4}-\d\d-\d\dT[\d:.]+Z\s','',x) for x in raw.splitlines())
def qualify():
 p=load();push=json.loads((W/'living-flora-push-dispatch.json').read_text())
 assert push['head']==p['head'] and push['pr']==p['pr'] and push['branch']==p['branch'] and push['complete_dispatches']
 run_id=push['ci_runs']['native'];folder=W/'living-flora-final-ci/native-merge';rows=[];checkouts=set();total=set()
 def git(*args):return subprocess.check_output(['git','--no-optional-locks',*args],cwd=R,env=git_env,text=True).strip()
 for k in range(1,9):
  d=folder/str(k);job=json.loads((d/'job.json').read_text());raw=(d/'job.log').read_text(errors='replace');text=plain(raw)
  assert job['run_id']==run_id and job['head_sha']==p['head'] and job['head_branch']==p['branch'] and job['name']==f'gate part {k}/8'
  assert job['status']=='completed' and job['conclusion']=='success'
  found=re.findall(r'\[command\].*git log -1 --format=%H\n([0-9a-f]{40})\s*\n',text);assert len(found)==1,('checkout',k);checkouts.add(found[0])
  footer=re.findall(r'^CHECK PASS — part (\d+)/8: (\d+) steps, none red\.$',text,re.M);assert len(footer)==1 and int(footer[0][0])==k
  elsewhere=re.findall(r'This is part '+str(k)+r' of 8; the other (\d+) steps',text);assert len(elsewhere)==1
  steps=int(footer[0][1]);total.add(steps+int(elsewhere[0]));assert 'CHECK FAIL —' not in text
  step=next(x for x in job['steps'] if x['name']=='Run the gate');assert step['conclusion']=='success'
  duration=(datetime.datetime.fromisoformat(step['completed_at'].replace('Z','+00:00'))-datetime.datetime.fromisoformat(step['started_at'].replace('Z','+00:00'))).total_seconds();assert 0<duration<930
  rows.append({'part':f'{k}/8','steps':steps,'job_id':job['id'],'seconds':duration,'log':str(d/'job.log'),'log_sha256':hashlib.sha256((d/'job.log').read_bytes()).hexdigest()})
 assert len(checkouts)==1;checkout=checkouts.pop()
 if subprocess.run(['git','--no-optional-locks','cat-file','-e',checkout+'^{commit}'],cwd=R,env=git_env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:
  subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin',checkout],cwd=R,env=git_env,check=True)
 tree=git('rev-parse',checkout+'^{tree}');parents=git('show','-s','--format=%P',checkout).split()
 assert len(parents)==2 and parents[1]==p['head']
 # Official pending-entry folds may land while the PR is gated. Require exact
 # literal preservation and exact folded entries; any functional delta refuses.
 fold=verify_folds(R,p['tree'],tree)
 declared=[]
 for line in git('show',checkout+':chicago/4d/tools/check.sh').splitlines():
  m=re.match(r'^\s*(every_part\s+)?(step|selftest) ',line)
  if m:declared.append(bool(m[1]))
 assert len(declared)==p['runtime_steps'] and sum(declared)==p['every_part_steps'] and len(declared)-sum(declared)==p['declared_steps']
 for k,row in enumerate(rows,1):assert row['steps']==sum(every or i%8==k-1 for i,every in enumerate(declared))
 assert total=={p['runtime_steps']} and sum(x['steps'] for x in rows)-7*p['every_part_steps']==p['runtime_steps']
 assert len({row['job_id'] for row in rows})==8
 gate_dir=folder/'gate';gate=json.loads((gate_dir/'job.json').read_text())
 assert gate['run_id']==run_id and gate['head_sha']==p['head'] and gate['head_branch']==p['branch'] and gate['name']=='gate'
 assert gate['status']=='completed' and gate['conclusion']=='success'
 assert gate['id'] not in {row['job_id'] for row in rows}
 summary=next(x for x in gate['steps'] if x['name']=='Require every native part to pass');assert summary['conclusion']=='success'
 gate_log=gate_dir/'job.log';assert gate_log.is_file()
 required_summary={'job_id':gate['id'],'conclusion':gate['conclusion'],'job_metadata_sha256':hashlib.sha256((gate_dir/'job.json').read_bytes()).hexdigest(),'log_sha256':hashlib.sha256(gate_log.read_bytes()).hexdigest()}
 return {'complete':True,'head':p['head'],'source_tree':p['tree'],'pr':p['pr'],'run_id':run_id,'actual_checkout':checkout,'actual_checkout_parents':parents,'actual_checkout_tree':tree,'only_exact_official_folds_between_head_and_tested_merge':fold,'all8_stock_native_parts_complete':True,'required_summary':required_summary,'unique_runtime_steps':p['runtime_steps'],'declared_steps':p['declared_steps'],'every_part_steps':p['every_part_steps'],'parts':rows,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
if __name__=='__main__':
 q=qualify();(W/'living-flora-final-native-qualification.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k!='parts'}))
