"""Plan the eight final supplemental reviews, or run exactly one with original590s cap.

No browser launches without --execute. Final immutable publication and actual
post-commit source pins must be supplied by the parent; no stale b05a default.
"""
import argparse,datetime,hashlib,json,os,re,signal,subprocess,time
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--head',required=True);p.add_argument('--tree',required=True)
p.add_argument('--site',required=True);p.add_argument('--out-root',required=True)
p.add_argument('--snapshot-receipt',default='/workspace/work/living-flora-current-published-source.json')
p.add_argument('--k13-camera-proof',required=True,help='Actual final-source v3 revalidation receipt, never relabelled v2')
p.add_argument('--case',choices=[f'{y}-{v}' for y in ('1812','1835','1871','1904') for v in ('desktop','mobile')])
p.add_argument('--execute',action='store_true')
p.add_argument('--tiers',default='full,balanced,light');p.add_argument('--seasons',default='summer,spring,fall,winter')
p.add_argument('--capture',default='full:summer,full:spring,full:fall,full:winter,balanced:summer,light:summer')
p.add_argument('--motion',choices=['on','off'],default='on');p.add_argument('--fire',choices=['on','off'],default='on')
p.add_argument('--stands');p.add_argument('--case-suffix',default='')
a=p.parse_args();assert re.fullmatch('[0-9a-f]{40}',a.head) and re.fullmatch('[0-9a-f]{40}',a.tree)
assert not a.execute or a.case,'--execute needs exactly one --case'
assert re.fullmatch('[a-z0-9_-]*',a.case_suffix),'safe suffix only'
W=Path('/workspace/work');helper=W/'living-flora-review.mjs';repo=W/'living-flora';site=Path(a.site).resolve();root=Path(a.out_root).resolve();camera_proof=Path(a.k13_camera_proof).resolve()
assert root.parent==Path('/tmp') and re.fullmatch(r'living-flora-final-visual-[A-Za-z0-9_-]+',root.name),'Use explicit task-scoped /tmp/living-flora-final-visual-<revision> output root'
stands={'1812':'fort-garden,wild-vine','1835':'doctor-garden,wild-vine','1904':'backyard-crops,front-evergreen','1871':'water-tower,court-trees'}
cases=[a.case] if a.case else [f'{y}-{v}' for y in ('1812','1835','1904','1871') for v in ('desktop','mobile')]
helperhash=hashlib.sha256(helper.read_bytes()).hexdigest()
plan=[]
for case in cases:
 y,v=case.split('-');out=root/(case+('-'+a.case_suffix if a.case_suffix else ''))
 cmd=['node',str(helper),'--repo',str(repo),'--site',str(site),'--head',a.head,'--tree',a.tree,'--year',y,'--viewport',v,
      '--tiers',a.tiers,'--seasons',a.seasons,'--stands',a.stands or stands[y],'--capture',a.capture,'--motion',a.motion,
      '--fire',a.fire if y=='1871' else 'off','--snapshot-receipt',str(Path(a.snapshot_receipt).resolve()),'--k13-camera-proof',str(camera_proof),'--label','Final-source supplemental visual/state review; original release checks qualified separately','--out',str(out)]
 plan.append({'case':case,'out':str(out),'command':cmd,'helper_sha256':helperhash,'child_cap_seconds':590})
if not a.execute:
 print(json.dumps({'browser_launched':False,'source_head':a.head,'source_tree':a.tree,'immutable_published_root':str(site),'cases':plan},indent=2));raise SystemExit(0)
job=plan[0];out=Path(job['out']);assert not out.exists(),'Use a new output root or suffix; prior outputs are immutable'
assert (site/'data/prebuilt/index.json').is_file(),'Complete immutable publication required before browser'
assert camera_proof.is_file(),'Actual final-source camera revalidation must exist before browser'
camera_proof_sha=hashlib.sha256(camera_proof.read_bytes()).hexdigest()
out.mkdir(parents=True);log=out/'run.log';receipt=out/'invocation.json'
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env.update(PATH='/workspace/work/node22/bin:'+env['PATH'],NODE_PATH='/workspace/work/node22/lib/node_modules',PW_EXECUTABLE='/workspace/work/pw-browsers/chromium-1194/chrome-linux/chrome')
q={**job,'head':a.head,'tree':a.tree,'site':str(site),'camera_proof_input':{'path':str(camera_proof),'sha256':camera_proof_sha},'helper_path':str(helper),'driver_path':str(Path(__file__).resolve()),'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'complete':False,'supplemental_visual_review':True,'original_release_qualification':False,'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
receipt.write_text(json.dumps(q,indent=2)+'\n');started=time.monotonic();timed=False
with log.open('wb') as f:
 child=subprocess.Popen(job['command'],cwd=repo/'chicago/4d',env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
 try:code=child.wait(timeout=590)
 except subprocess.TimeoutExpired:
  timed=True;os.killpg(child.pid,signal.SIGTERM)
  try:code=child.wait(timeout=5)
  except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
report=out/'report.json';row=json.loads(report.read_text()) if report.exists() else {}
passed=code==0 and not timed and row.get('complete') is True
q.update(complete=True,passed=passed,exit_code=code,timed_out=timed,seconds=round(time.monotonic()-started,2),completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),report_sha256=hashlib.sha256(report.read_bytes()).hexdigest() if report.exists() else None,helper_unchanged=hashlib.sha256(helper.read_bytes()).hexdigest()==helperhash,camera_proof_unchanged=hashlib.sha256(camera_proof.read_bytes()).hexdigest()==camera_proof_sha)
assert q['helper_unchanged'],'External helper changed during invocation'
assert q['camera_proof_unchanged'],'Final-source camera revalidation changed during invocation'
receipt.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);print(log.read_text()[-8000:],flush=True)
raise SystemExit(0 if passed else 1)
