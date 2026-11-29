"""Run the documented hand-lap sequence on private working inputs, without a commit."""
import datetime,hashlib,json,os,shutil,signal,stat,subprocess,time
from pathlib import Path
from tree_refinement_h6_source import load,W
p=load();recfile=W/'tree-refinement-h7-manual-working-preparation.json';rec=json.loads(recfile.read_text());root=Path(rec['workspace']);app=root/'chicago/4d'
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
env.update(NPM_CONFIG_PREFIX='/workspace/work/node22',NODE_PATH='/workspace/work/node22/lib/node_modules',PATH='/tmp/tree-refinement-packages/usr/bin:/workspace/work/node22/bin:/workspace/work/vegetation-venv/bin:'+env['PATH'],OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
def git(*a):return subprocess.check_output(['git',*a],cwd=root,env=env,text=True).strip()
assert git('rev-parse','HEAD')==rec['from_head'] and git('rev-parse','MERGE_HEAD')==rec['dev']
binary={'.glb','.png','.jpg','.jpeg','.webp','.avif','.gif','.tif','.tiff','.pdf','.zip','.mp4','.webm','.woff','.woff2','.ttf','.otf','.ico','.bin','.wav','.mp3','.ogg'}
paths=[root/n for n in git('ls-files').splitlines()]
shared=[f for f in paths if f.is_file() and not f.is_symlink() and f.suffix.lower() not in binary and f.stat().st_nlink>1]
amount=sum(f.stat().st_size for f in shared)
assert shutil.disk_usage(root).free>amount+200_000_000,(amount,shutil.disk_usage(root).free)
for f in shared:
 private=f.with_name(f.name+'.h5-private');assert not private.exists();shutil.copy2(f,private);private.chmod(stat.S_IMODE(f.stat().st_mode)|stat.S_IWUSR);private.replace(f)
print(json.dumps({'privatized_files':len(shared),'bytes':amount,'remaining_disk':shutil.disk_usage(root).free}),flush=True)
commands=[['node','tools/rederive.mjs','--run'],['node','tools/ticket.mjs','reconcile','--base','origin/dev'],['node','tools/rederive.mjs','--tail','tools/compile_scene.py'],['bash','tools/publish.sh']]
rows=[]
for i,command in enumerate(commands,1):
 log=W/f'tree-refinement-h7-manual-canonical-prepare-{i}.log';assert not log.exists();started=time.monotonic();timed_out=False
 print(json.dumps({'start':i,'command':command}),flush=True)
 with log.open('wb') as out:
  child=subprocess.Popen(command,cwd=app,env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
  try:code=child.wait(timeout=590)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(child.pid,signal.SIGTERM)
   try:code=child.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
 row={'command':command,'exit_code':code,'timed_out':timed_out,'seconds':round(time.monotonic()-started,2),'log':str(log),'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest()};rows.append(row)
 (W/'tree-refinement-h7-manual-canonical-prepare-progress.json').write_text(json.dumps({'complete':False,'rows':rows,'private_input_bytes':amount},indent=2)+'\n')
 print(json.dumps(row),flush=True)
 assert code==0 and not timed_out,log
subprocess.run(['git','add','-u'],cwd=root,check=True)
rec.update(canonical_prepare_complete=True,generated_liberties_pending_canonical_rederive=False,candidate_tree=git('write-tree'),canonical_preparation=rows,privatized_text_bytes=amount,time_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
recfile.write_text(json.dumps(rec,indent=2)+'\n');load();print(json.dumps({'complete':True,'candidate_tree':rec['candidate_tree'],'no_commit_authored':True}),flush=True)
