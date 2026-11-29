"""One bounded, source-bound four-season published visual diagnostic."""
import datetime,hashlib,json,os,signal,subprocess,sys,time
from pathlib import Path

W=Path('/workspace/work');R=W/'better-trees-refinement';A=R/'chicago/4d'
assert len(sys.argv) in (4,5)
year,viewport,tier=sys.argv[1:4]
stand=sys.argv[4] if len(sys.argv)==5 else None
assert stand in (None,'water_tower','street_entrance') and (stand is None or year=='1871')
assert year in ('1812','1835','1871','1904') and viewport in ('desktop','mobile') and tier in ('light','balanced','full')
binding=json.loads((W/'tree-refinement-h3-current-published-source.json').read_text())
authored=json.loads((W/'tree-refinement-h3-source.json').read_text())
assert binding['head']==authored['head'] and binding['source_tree']==authored['tree']
site=Path(binding['path'])
def digest(p):return hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
for p,h in binding['published_sha256'].items():assert digest(site/p)==h,p
suffix='-street-entrance' if stand=='street_entrance' else ''
seasons=os.environ.get('TREE_REFINEMENT_QA_SEASONS','summer,spring,fall,winter').split(',')
assert seasons in (['summer','spring','fall','winter'],['summer','spring'],['fall','winter'])
case=f'{year}-{viewport}-{tier}{suffix}'
if len(seasons)==4:
 out=W/'tree-refinement-h3-current-visuals'/case
else:
 out=W/'tree-refinement-h3-visual-parts'/case/('-'.join(seasons))
out.mkdir(parents=True,exist_ok=False)
env=dict(os.environ)
for k in ('CHICAGO_TICKETS_DIR','GH_TOKEN','GITHUB_TOKEN','QA_BEFORE','QA_PAIRS','QA_MODES'):env.pop(k,None)
env.update(PATH='/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+env['PATH'],NODE_PATH='/workspace/work/node22/lib/node_modules',PW_EXECUTABLE='/workspace/work/pw-browsers/chromium-1194/chrome-linux/chrome',QA_YEAR=year,QA_VIEWPORT=viewport,QA_TIERS=tier,QA_SEASONS=','.join(seasons),QA_FRAMES='3',QA_SITE=str(site),QA_TAG='after',QA_OUT=str(out))
if year=='1871':env['QA_STAND']=stand or 'water_tower'
elif year=='1812':env['QA_STAND']='garden'
elif year=='1904':env['QA_STAND']='back_yard'
else:env.pop('QA_STAND',None)
fixture=W/'tree-refinement-h3-street-visual.mjs' if stand=='street_entrance' else A/'tools/qa_vegetation_t3747.mjs'
log=out/'run.log';start=time.monotonic();timed_out=False
with log.open('w') as f:
 child=subprocess.Popen(['node',str(fixture)],cwd=A,env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
 try:code=child.wait(timeout=590)
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(child.pid,signal.SIGTERM)
  try:code=child.wait(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
result=out/f'after-{year}-{viewport}.json'
rows=json.loads(result.read_text()) if result.exists() else []
complete=code==0 and not timed_out and len(rows)==len(seasons) and {r['season'] for r in rows}==set(seasons) and all(str(r['year'])==year and r['viewport']==viewport and r['detail']==tier and r['errors']==[] for r in rows)
images=list(out.glob('*.jpg'));complete=complete and len(images)==len(seasons)
if year=='1871':
 complete=complete and all(r['contextAudit']['recordedContext']==3543 and r['contextAudit']['currentStreetRecords']==6693 and r['contextAudit']['handedOff']==3543 and r['contextAudit']['grownContext']==3543 and r['contextAudit']['portableContextMeshes']==0 and not r['contextAudit']['oldPumpingTreeStillPresent'] for r in rows)
for p,h in binding['published_sha256'].items():assert digest(site/p)==h,p
receipt={'complete':complete,'exit_code':code,'timed_out':timed_out,'year':year,'viewport':viewport,'tier':tier,'head':binding['head'],'source_tree':binding['source_tree'],'published_binding':'tree-refinement-h3-current-published-source.json','rows':len(rows),'images':{p.name:digest(p) for p in images},'elapsed_s':round(time.monotonic()-start,2),'log':str(log),'log_sha256':digest(log),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Four-season published still-frame/shader diagnostic only; stock timing and memory gates qualify performance separately.'}
receipt.update(stand=env.get('QA_STAND'),qa_fixture=str(fixture),qa_fixture_sha256=digest(fixture),official_qa_sha256=digest(A/'tools/qa_vegetation_t3747.mjs'))
receipt.update(seasons=seasons,foreground_cap_s=590)
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k!='images'}),flush=True)
raise SystemExit(0 if complete else 1)
