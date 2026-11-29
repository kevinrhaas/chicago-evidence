"""Verify actual Dev ancestry, the qualified runtime bytes and the two planting records."""
import datetime,hashlib,json,re,subprocess,urllib.request
from pathlib import Path
from tree_refinement_h5_source import load,W,R
p=load();m=json.loads((W/'tree-refinement-h5-final-merge-receipt.json').read_text())
assert m['complete'] and m['merged'] and m['pr']==2443 and m['head']==p['head']
base='https://dev.chicago.polecat.live/4d/dev/';now=datetime.datetime.now(datetime.timezone.utc);nonce=now.strftime('%Y%m%dT%H%M%S%f')
def fetch(path):
 request=urllib.request.Request(base+path+('&' if '?' in path else '?')+'tree-refinement='+m['merge_sha'][:12]+'&verify='+nonce,headers={'Cache-Control':'no-cache'})
 with urllib.request.urlopen(request,timeout=20) as response:return response.read()
def git(*a):return subprocess.check_output(['git',*a],cwd=R,text=True).strip()
out={'complete':False,'pr':2443,'head':p['head'],'source_tree':p['tree'],'merge_sha':m['merge_sha'],'url':base,'time_utc':now.isoformat()}
try:
 build=json.loads(fetch('build.json'));out['build']=build
 assert build['tier']=='dev' and build['ref']=='refs/heads/dev'
 short=build['sha'];assert re.fullmatch('[0-9a-f]{7,40}',short)
 if subprocess.run(['git','rev-parse','--verify',short+'^{commit}'],cwd=R,capture_output=True).returncode:
  subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin','refs/heads/dev'],cwd=R,check=True)
 served=git('rev-parse','--verify',short+'^{commit}')
 contains=subprocess.run(['git','merge-base','--is-ancestor',m['merge_sha'],served],cwd=R).returncode==0
 out.update(served_commit=served,served_commit_contains_actual_merge=contains)
 if contains:
  own=set(git('diff','--name-only',p['base'],p['head']).splitlines())
  paths=[f for f in p['source_sha256'] if f.startswith('chicago/4d/renderers/web/js/') and f in own];assert len(paths)==11,paths
  rows=[]
  for source in sorted(paths):
   urlpath='walk/js/'+Path(source).name;body=fetch(urlpath);h=hashlib.sha256(body).hexdigest();assert h==p['source_sha256'][source],urlpath
   rows.append({'path':urlpath,'sha256':h,'matches_qualified_source':True})
  for rel in ('data/street_trees/1871.json','data/liberties.json'):
   body=fetch(rel);assert json.loads(body)==json.loads((R/'chicago/4d'/rel).read_bytes()),rel
   rows.append({'path':rel,'sha256':hashlib.sha256(body).hexdigest(),'json_matches_qualified_source':True})
  html=fetch('walk/?year=1871').decode();assert 'noindex' in html.lower() and '__devpill' in html
  out.update(complete=True,served_feature_files=rows,dev_noindex=True,dev_banner=True)
 else:out['pending']='Dev still serves a build from before the actual merge.'
except Exception as error:out['pending']=repr(error)
(W/'tree-refinement-h5-final-dev-preview-latest.json').write_text(json.dumps(out,indent=2)+'\n')
if out['complete']:(W/'tree-refinement-h5-final-dev-preview-verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
