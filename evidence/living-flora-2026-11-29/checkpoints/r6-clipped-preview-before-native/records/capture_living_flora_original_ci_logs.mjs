// @exec: {"yield_time_ms": 1000, "max_output_tokens": 1800}
// Paste this whole module into functions.exec. Prepared only; NOT a Node program.
// Reads the later actual retention plan; fetches logs only, never runs CI/qualifiers.
const base = '/workspace/work/';
const quote = s => "'" + String(s).replace(/'/g, "'\\''") + "'";
const local = String.raw`
import contextlib,datetime,hashlib,io,json,os,re,runpy,shutil,sys
from pathlib import Path
W=Path('/workspace/work');ROOT=W/'living-flora-final-ci'
PLAN=W/'living-flora-ci-retention-plan.json';SOURCE=W/'living-flora-final-source.json';INDEX=W/'living-flora-final-ci-index.json'
MIRROR=W/'mirror_living_flora_retained_logs.py'
MIRROR_SHA='e5492210a9d5b8f4e8b492eae1b529c074cc7a8182137687e9d462cd5a030ac7'
SMOKES={'desktop_13','phone_1to5','phone_6to10','phone_11to15','desktop_1to4','desktop_5','desktop_6to10','desktop_11to12_14to15'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def binding(p):return {'path':str(p),'sha256':sha(p)}
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def safe(p):
 p=Path(p);assert p.is_absolute() and p==p.resolve() and p.is_relative_to(ROOT) and p!=ROOT,str(p)
 return p
def exclusive(p,b):
 with safe(p).open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def guard(ctx):
 for b in ctx['inputs'].values():assert sha(b['path'])==b['sha256'],'Plan/source/index changed; regenerate and reconcile'
 assert sha(MIRROR)==MIRROR_SHA,'Mirror helper changed; review before transport'
assert ROOT.is_dir() and not ROOT.is_symlink() and os.path.ismount(ROOT),'Actual CI evidence mount required'
action=sys.argv[1]
if action=='inspect':
 from living_flora_source import load
 p=load();plan=json.loads(PLAN.read_bytes());index=json.loads(INDEX.read_bytes())
 assert all(plan[k]==index[k]==p[k] for k in ('head','tree','pr'))
 rows=[];ids=set()
 for r in plan['jobs']:
  assert type(r['job_id']) is int and r['job_id']>0 and r['job_id'] not in ids;ids.add(r['job_id'])
  assert type(r['run_id']) is int and r['run_id']>0 and type(r['need_log']) is bool
  assert r['head']==p['head'] and re.fullmatch('[a-z0-9_]+',r['name'])
  folder=safe(r['folder']);log=safe(r['log']);assert log==folder/'job.log' and folder.is_dir()
  jobpath=folder/'job.json';job=json.loads(jobpath.read_bytes())
  for k,v in {'id':r['job_id'],'run_id':r['run_id'],'head_sha':p['head'],'head_branch':p['branch'],'name':r['job_name'],'status':r['status'],'conclusion':r['conclusion']}.items():assert job[k]==v,k
  if r.get('retired_duplicate'):
   runs=[x for x in index.get('retired_dispatch_runs',[]) if x['id']==r['run_id']]
   assert len(runs)==1 and runs[0]['head_sha']==p['head'] and runs[0]['head_branch']==p['branch']
   assert folder==ROOT/'retired-dispatches'/str(r['run_id'])/str(r['job_id'])
  else:
   run=index['runs'][r['name']];assert run['id']==r['run_id'] and run['head_sha']==p['head'] and run['head_branch']==p['branch']
   assert folder==ROOT/'jobs'/r['name']/str(r['job_id'])
  if r['canonical_folder']:safe(r['canonical_folder'])
  if log.exists():assert log.is_file();continue
  needed=job['status']=='completed' and job['conclusion']!='skipped' and bool(job.get('steps'))
  assert r['need_log']==needed,'Refresh stale retention plan before capture'
  if needed:rows.append({**r,'job_metadata':binding(jobpath)})
 ctx={**{k:p[k] for k in ('head','tree','branch','pr')},'inputs':{n:binding(x) for n,x in [('plan',PLAN),('source',SOURCE),('index',INDEX)]},'jobs':rows}
 guard(ctx);print(json.dumps(ctx))
else:
 ctx=json.loads(sys.argv[2]);guard(ctx)
 if action in ('begin','append','finish'):
  jobid=int(sys.argv[3]);selected=[x for x in ctx['jobs'] if x['job_id']==jobid];assert len(selected)==1
  r=selected[0];assert sha(r['job_metadata']['path'])==r['job_metadata']['sha256'],'Job metadata changed'
  cap=safe(sys.argv[4]);assert cap.parent==Path(r['folder']) and re.fullmatch('log-capture-[a-zA-Z0-9-]+',cap.name)
  log=safe(r['log']);rawpath=cap/'mcp-result.json'
  if action=='begin':
   assert not log.exists(),'Never overwrite a retained original log'
   cap.mkdir()
   for n,b in {**ctx['inputs'],'job':r['job_metadata']}.items():exclusive(cap/(n+'.json'),Path(b['path']).read_bytes())
   exclusive(cap/'provenance.json',(json.dumps({'schema':'living-flora-original-ci-log-capture/v1','captured_at_utc':now(),'repository':'kevinrhaas/chicago',**{k:ctx[k] for k in ('head','tree','branch','pr')},'planned_job':r,'input_bindings':ctx['inputs'],'release_qualification_claimed':False},indent=2)+'\n').encode())
   print(json.dumps({'capture':str(cap)}))
  elif action=='append':
   text=json.loads(sys.argv[5]);assert isinstance(text,str);data=text.encode('utf-8');offset=int(sys.argv[6])
   assert rawpath.parent.is_dir() and not rawpath.is_symlink()
   if rawpath.exists():assert offset==rawpath.stat().st_size and offset>0;flags=os.O_WRONLY|os.O_APPEND|os.O_NOFOLLOW
   else:assert offset==0;flags=os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW
   with os.fdopen(os.open(rawpath,flags,0o600),'ab') as f:f.write(data);f.flush();os.fsync(f.fileno())
   print(json.dumps({'bytes':rawpath.stat().st_size}))
  else:
   raw=json.loads(rawpath.read_bytes());assert isinstance(raw,dict) and raw.get('isError') is not True,'Tool returned an error; raw wrapper retained'
   values=[]
   def supply(obj):
    if isinstance(obj,dict):
     assert not obj.get('error') and obj.get('isError') is not True,'Tool content reports an error'
     if isinstance(obj.get('content'),str):values.append(obj['content'])
     nested=obj.get('structuredContent')
     if isinstance(nested,dict) and isinstance(nested.get('content'),str):values.append(nested['content'])
   supply(raw.get('structuredContent'))
   for block in raw.get('content',[]):
    if block.get('type')!='text' or not isinstance(block.get('text'),str):continue
    text=block['text']
    try:supply(json.loads(text))
    except json.JSONDecodeError:
     if re.search(r'^\d{4}-\d\d-\d\dT[0-9:.]+Z ',text,re.M) and '##[group]' in text:values.append(text)
   unique=list(dict.fromkeys(values));assert len(unique)==1 and unique[0] and re.search(r'^\d{4}-\d\d-\d\dT[0-9:.]+Z ',unique[0],re.M),'Original decoded content unavailable/ambiguous'
   data=unique[0].encode('utf-8');staged=cap/'decoded.log';exclusive(staged,data)
   os.link(staged,log) # Atomic create; an existing original always refuses.
   receipt={'schema':'living-flora-original-ci-log-transport/v1',**{k:ctx[k] for k in ('head','tree','branch','pr')},'run_id':r['run_id'],'job_id':jobid,'job_name':r['job_name'],'job_metadata':r['job_metadata'],'raw_mcp_wrapper':binding(rawpath),'decoded_log':binding(log),'bytes':len(data),'untrimmed':True,'transported_at_utc':now(),'release_qualification_claimed':False}
   exclusive(cap/'transport.json',(json.dumps(receipt,indent=2)+'\n').encode());print(json.dumps(receipt))
 elif action=='mirror':
  # Keep the existing mirror logic. Identical aliases are skipped; changed
  # aliases refuse. Only its explicitly mutable progress index may be rewritten.
  copy2,write_text=shutil.copy2,Path.write_text
  progress=W/'living-flora-ci-retention-progress.json'
  def keep_copy(src,dst,*args,**kwargs):
   dst=safe(dst)
   if dst.exists():assert dst.is_file() and sha(src)==sha(dst),'Existing alias differs';return str(dst)
   with Path(src).open('rb') as source,dst.open('xb') as target:shutil.copyfileobj(source,target)
   return str(dst)
  def keep_text(path,text,*args,**kwargs):
   if path==progress:return write_text(path,text,*args,**kwargs)
   assert path.parent==ROOT and path.name in {n+'.json' for n in SMOKES}
   encoded=text.encode('utf-8')
   if path.exists():assert path.read_bytes()==encoded,'Existing smoke receipt differs';return len(text)
   exclusive(path,encoded);return len(text)
  try:
   shutil.copy2=keep_copy;Path.write_text=keep_text
   with contextlib.redirect_stdout(io.StringIO()) as output:runpy.run_path(str(MIRROR),run_name='__main__')
  finally:shutil.copy2=copy2;Path.write_text=write_text
  print(output.getvalue().strip())
 else:raise AssertionError('Unknown transport action')
`;
async function command(...args) {
  let r = await tools.exec_command({cmd: ['python3', '-c', local, ...args].map(quote).join(' '), workdir: base, yield_time_ms: 1000, max_output_tokens: args[0] === 'inspect' ? 14000 : 1800});
  let output = r.output;
  while (r.session_id) { r = await tools.write_stdin({session_id: r.session_id, chars: '', yield_time_ms: 1000, max_output_tokens: 14000}); output += r.output; }
  if (r.exit_code !== 0) throw Error(output.slice(-4000));
  return JSON.parse(output.trim());
}
const context = await command('inspect');
const frozen = JSON.stringify(context);
for (const row of context.jobs) {
  const cap = row.folder + '/log-capture-' + Date.now() + '-' + Math.random().toString(16).slice(2);
  await command('begin', frozen, String(row.job_id), cap);
  const raw = await tools.mcp__codex_apps__github_fetch_workflow_job_logs({repo_full_name: 'kevinrhaas/chicago', job_id: row.job_id});
  const chars = Array.from(JSON.stringify(raw)); // Unicode code points, no split surrogate pairs.
  let bytes = 0;
  for (let i = 0; i < chars.length; i += 12000) {
    const saved = await command('append', frozen, String(row.job_id), cap, JSON.stringify(chars.slice(i, i + 12000).join('')), String(bytes));
    bytes = saved.bytes;
  }
  const receipt = await command('finish', frozen, String(row.job_id), cap);
  notify({job_id: row.job_id, name: row.name, bytes: receipt.bytes, log_sha256: receipt.decoded_log.sha256, transport: cap + '/transport.json'});
}
text({transport_only: true, qualification_claimed: false, head: context.head, captured_jobs: context.jobs.length, mirror: await command('mirror', frozen)});
