"""Retain a connected-tool artifact ZIP and its original source/job binding."""
import datetime, hashlib, io, json, re, sys, urllib.request, zipfile
from pathlib import Path
from living_flora_source import load, W

def retain(request):
    p = load()
    artifact = request['artifact']
    name = artifact['name']
    assert re.fullmatch(r'(?:still-frame-(?:desktop|mobile)|memory-(?:1812|1835|1904)-(?:desktop|mobile|shared|chromebook)|memory-1835-self-test)', name), name
    run = artifact['workflow_run']
    dispatch=json.loads((W/'living-flora-push-dispatch.json').read_text())
    assert dispatch['head']==p['head'] and dispatch['pr']==p['pr'] and dispatch['branch']==p['branch']
    assert run['id'] == dispatch['ci_runs']['standard_grid'] and run['head_sha'] == p['head'] and run['head_branch']==p['branch'] and not artifact['expired']
    folder = W/'living-flora-final-ci/grid'/name
    folder.mkdir(parents=True, exist_ok=True)
    archive = folder/'artifact.zip'
    if archive.exists():
        data = archive.read_bytes()
    else:
        url = request['download_url']
        assert url.startswith('https://') and '.oaiusercontent.com/' in url.split('?',1)[0]
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read(1024*1024+1)
        assert len(data) <= 1024*1024
    digest = hashlib.sha256(data).hexdigest()
    assert artifact['digest'] == 'sha256:'+digest, (name,digest,artifact['digest'])
    with zipfile.ZipFile(io.BytesIO(data)) as zipped:
        assert zipped.namelist() == [name+'.json']
        report = zipped.read(name+'.json')
        json.loads(report)
    archive.write_bytes(data)
    (folder/(name+'.json')).write_bytes(report)
    (folder/'artifact.json').write_text(json.dumps(artifact,indent=2)+'\n')
    jobs = []
    for f in (W/'living-flora-final-ci/jobs/standard_grid').glob('*/job.json'):
        job = json.loads(f.read_text())
        job_name = job['name']
        if job_name.startswith('still-frame ('):
            mapped = 'still-frame-'+job_name.removeprefix('still-frame (').removesuffix(')')
        elif job_name.startswith('memory ('):
            mapped = 'memory-'+job_name.removeprefix('memory (').removesuffix(')').replace(', ','-')
        else:
            continue
        if mapped == name:
            assert job['run_id'] == run['id'] and job['head_sha'] == p['head'] and job['head_branch'] == run['head_branch']
            if job['status'] == 'completed' and job['conclusion'] == 'success':
                jobs.append((f,job))
    assert len(jobs) <= 1, name
    if jobs:
        (folder/'job.json').write_bytes(jobs[0][0].read_bytes())
    receipt = {'name':name,'head':p['head'],'source_tree':p['tree'],'pr':p['pr'],'run_id':run['id'],'artifact_id':artifact['id'],
               'artifact_sha256':digest,'zip_bytes':len(data),'report_sha256':hashlib.sha256(report).hexdigest(),
               'job_bound':bool(jobs),'download_method':'GitHub connector download_workflow_artifact; returned file download URL read directly',
               'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    (folder/'retention.json').write_text(json.dumps(receipt,indent=2)+'\n')
    return receipt

if __name__ == '__main__':
    print(json.dumps(retain(json.load(sys.stdin))))
