"""Verify the served Dev ancestry and exact qualified runtime bytes."""
import datetime, hashlib, json, re, subprocess, urllib.request
from pathlib import Path
from tree_refinement_h3_source import load, W, R

p = load()
m = json.loads((W/'tree-refinement-h3-final-merge-receipt.json').read_text())
assert m['complete'] and m['merged'] and m['pr']==2443 and m['head']==p['head']
base = 'https://dev.chicago.polecat.live/4d/dev/'
now = datetime.datetime.now(datetime.timezone.utc)
nonce = now.strftime('%Y%m%dT%H%M%S%f')
def fetch(path):
    request = urllib.request.Request(base+path+('&' if '?' in path else '?')+'tree-refinement='+m['merge_sha'][:12]+'&verify='+nonce,headers={'Cache-Control':'no-cache'})
    with urllib.request.urlopen(request,timeout=20) as response:
        return response.read()
def git(*args):
    return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
out = {'complete':False,'pr':2443,'head':p['head'],'merge_sha':m['merge_sha'],'url':base,'time_utc':now.isoformat()}
try:
    build = json.loads(fetch('build.json'))
    out['build'] = build
    assert build['tier']=='dev' and build['ref']=='refs/heads/dev'
    short = build['sha']
    assert re.fullmatch('[0-9a-f]{7,40}',short)
    exists = subprocess.run(['git','rev-parse','--verify',short+'^{commit}'],cwd=R,capture_output=True,text=True)
    if exists.returncode:
        subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin','refs/heads/dev'],cwd=R,check=True)
    served = git('rev-parse','--verify',short+'^{commit}')
    contains = subprocess.run(['git','merge-base','--is-ancestor',m['merge_sha'],served],cwd=R).returncode==0
    out.update(served_commit=served,served_commit_contains_actual_merge=contains)
    if contains:
        paths = [path for path in p['source_sha256'] if path.startswith('chicago/4d/renderers/web/js/')]
        own = set(git('diff','--name-only',p['base'],p['head']).splitlines())
        paths = [path for path in paths if path in own]
        assert len(paths)==11,paths
        rows = []
        for source in sorted(paths):
            urlpath = 'walk/js/'+Path(source).name
            body = fetch(urlpath)
            digest = hashlib.sha256(body).hexdigest()
            assert digest==p['source_sha256'][source],urlpath
            rows.append({'path':urlpath,'sha256':digest,'matches_qualified_source':True})
        for source,urlpath in [('chicago/4d/data/street_trees/1871.json','data/street_trees/1871.json'),('chicago/4d/data/liberties.json','data/liberties.json')]:
            body = fetch(urlpath)
            native = (R/source).read_bytes()
            assert json.loads(body)==json.loads(native),urlpath
            rows.append({'path':urlpath,'sha256':hashlib.sha256(body).hexdigest(),'json_matches_qualified_source':True})
        html = fetch('walk/?year=1871').decode('utf-8')
        assert 'noindex' in html.lower() and '__devpill' in html
        out.update(complete=True,served_feature_files=rows,dev_noindex=True,dev_banner=True)
    else:
        out['pending'] = 'Dev is still serving a build from before the merge.'
except Exception as error:
    out['pending'] = str(error)
(W/'tree-refinement-h3-final-dev-preview-latest.json').write_text(json.dumps(out,indent=2)+'\n')
if out['complete']:
    (W/'tree-refinement-h3-final-dev-preview-verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
