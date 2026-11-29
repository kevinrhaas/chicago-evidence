"""Fresh dated seasonal review on the exact new head's canonical published bytes."""
import concurrent.futures,datetime,hashlib,json,os,signal,subprocess,time
from pathlib import Path
from tree_refinement_h7_source import load,W,R,A
p=load();binding=json.loads((W/'tree-refinement-h7-current-published-source.json').read_text())
assert binding['complete'] and binding['head']==p['head'] and binding['source_tree']==p['tree']
site=Path(binding['path']);assert site.is_dir() and not site.is_symlink()
def digest(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def source_ok():
 load()
 for rel,h in binding['published_sha256'].items():assert digest(site/rel)==h,rel
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR','QA_BEFORE','QA_PAIRS','QA_MODES'):env.pop(k,None)
env.update(PATH='/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+env['PATH'],NPM_CONFIG_PREFIX='/workspace/work/node22',NODE_PATH='/workspace/work/node22/lib/node_modules',PW_EXECUTABLE='/workspace/work/pw-browsers/chromium-1194/chrome-linux/chrome')
def visual(viewport):
 source_ok();folder=W/'tree-refinement-h7-current-visuals'/('1871-'+viewport+'-full');folder.mkdir(parents=True,exist_ok=False)
 runenv={**env,'QA_YEAR':'1871','QA_VIEWPORT':viewport,'QA_TIERS':'full','QA_SEASONS':'summer,spring,fall,winter','QA_FRAMES':'3','QA_SITE':str(site),'QA_TAG':'after','QA_OUT':str(folder),'QA_STAND':'water_tower'}
 log=folder/'run.log';started=time.monotonic();timed_out=False
 print(json.dumps({'start':viewport,'head':p['head']}),flush=True)
 with log.open('wb') as out:
  child=subprocess.Popen(['node',str(A/'tools/qa_vegetation_t3747.mjs')],cwd=A,env=runenv,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
  try:code=child.wait(timeout=590)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(child.pid,signal.SIGTERM)
   try:code=child.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
 source_ok();report=folder/f'after-1871-{viewport}.json';rows=json.loads(report.read_text()) if report.exists() else []
 dates={'summer':'1871-07-15','spring':'1871-04-15','fall':'1871-10-08','winter':'1871-02-15'}
 passed=code==0 and not timed_out and len(rows)==4 and {r['season'] for r in rows}==set(dates)
 for r in rows:
  audit=r['contextAudit'];passed=passed and r['sunDate']==dates[r['season']] and r['errors']==[]
  passed=passed and audit['recordedContext']==audit['grownContext']==audit['handedOff']==3543 and audit['currentStreetRecords']==p.get('street_tree_records',6693) and audit['portableContextMeshes']==0 and not audit['oldPumpingTreeStillPresent']
 images={f.name:digest(f) for f in folder.glob('*.jpg')};passed=passed and len(images)==4
 q={'complete':passed,'head':p['head'],'source_tree':p['tree'],'viewport':viewport,'exit_code':code,'timed_out':timed_out,'seconds':round(time.monotonic()-started,2),'actual_dates_verified':bool(passed),'images':images,'log':str(log),'log_sha256':digest(log),'report':str(report),'report_sha256':digest(report) if report.exists() else None,'diagnostic_frames':3,'performance_budget_claim':False,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 (folder/'receipt.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k!='images'}),flush=True);assert passed,folder
 return q
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(visual,['desktop','mobile']))
baseline=W/'tree-refinement-h4-final-visual-qualification.json'
q={'complete':True,'head':p['head'],'source_tree':p['tree'],'completed_views':8,'years':[1871],'all4seasons_both_viewports':True,'actual_dates_verified':True,'reports':results,'earlier_feature_baseline':baseline.name,'earlier_feature_baseline_sha256':digest(baseline),'scope':'Eight fresh Full 1871 views on the final head, all four seasons at desktop and phone. The 40-view H4 review remains explicitly historical; exact tree modules and planting preservation are separately proved. All original performance profiles are measured separately by the complete fresh stock matrix.','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'tree-refinement-h7-final-visual-qualification.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k!='reports'}),flush=True)
