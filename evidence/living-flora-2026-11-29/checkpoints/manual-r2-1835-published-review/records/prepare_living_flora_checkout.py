"""Prepare a private-code checkout without changing any prior qualified source."""
import datetime, json, os, shutil, subprocess
from pathlib import Path
W=Path('/workspace/work')
S=W/'tree-refinement-latest-release'
R=W/'living-flora'
BASE='465e548de4b47658b88e563a9ebed78e27b690a9'
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'): env.pop(k,None)
def git(root,*args): return subprocess.check_output(['git',*args],cwd=root,env=env)
def entries(root,ref):
    result={}
    for raw in git(root,'ls-tree','-r','-z',ref).split(b'\0'):
        if not raw: continue
        meta,name=raw.split(b'\t',1)
        mode,kind,oid=meta.decode().split()
        assert kind=='blob'
        result[os.fsdecode(name)]=(mode,oid)
    return result
assert not R.exists() or not (R/'chicago').exists()
oldhead=git(S,'rev-parse','HEAD').decode().strip()
oldindex=git(S,'write-tree').decode().strip()
before=entries(S,oldhead)
if not R.exists():
    subprocess.run(['git','clone','--quiet','--shared','--no-checkout',str(S),str(R)],env=env,check=True)
# Flatten only this new clone's borrowed-object list; old qualification clones stay frozen.
objectdirs=[];seen=set()
def objects(path):
    path=path.resolve()
    if path in seen:return
    seen.add(path)
    alt=path/'info/alternates'
    if alt.exists():
        for line in alt.read_text().splitlines():
            other=Path(line)
            objects(other if other.is_absolute() else path/other)
    objectdirs.append(path)
objects(S/'.git/objects')
(R/'.git/objects/info/alternates').write_text(''.join(str(p)+'\n' for p in objectdirs))
subprocess.run(['git','remote','set-url','origin','https://github.com/kevinrhaas/chicago.git'],cwd=R,env=env,check=True)
subprocess.run(['git','fetch','--quiet','--no-write-fetch-head','--refmap=','origin',BASE],cwd=R,env=env,check=True)
subprocess.run(['git','update-ref','refs/remotes/origin/dev',BASE],cwd=R,env=env,check=True)
subprocess.run(['git','symbolic-ref','HEAD','refs/heads/steward/living-flora'],cwd=R,env=env,check=True)
subprocess.run(['git','update-ref','HEAD',BASE],cwd=R,env=env,check=True)
subprocess.run(['git','read-tree',BASE],cwd=R,env=env,check=True)
wanted=entries(R,BASE)
code={'.js','.mjs','.cjs','.py','.sh','.html','.css','.ts','.tsx','.jsx','.md'}
def private(n): return n.startswith(('.github/','chicago/4d/tools/')) or Path(n).suffix in code or n in ('.gitignore','.gitattributes')
reader=subprocess.Popen(['git','cat-file','--batch'],cwd=R,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
copied=shared=fresh=0
try:
    for name,(mode,oid) in wanted.items():
        dst=R/name;src=S/name
        dst.parent.mkdir(parents=True,exist_ok=True)
        same=before.get(name)==(mode,oid) and (src.exists() or src.is_symlink())
        if mode=='120000' and same: dst.symlink_to(os.readlink(src))
        elif same and private(name): shutil.copy2(src,dst);copied+=src.stat().st_size
        elif same: os.link(src,dst);shared+=src.stat().st_size
        else:
            reader.stdin.write((oid+'\n').encode());reader.stdin.flush()
            hdr=reader.stdout.readline().decode().split();assert hdr[:2]==[oid,'blob']
            data=reader.stdout.read(int(hdr[2]));assert reader.stdout.read(1)==b'\n'
            if mode=='120000':dst.symlink_to(os.fsdecode(data))
            else:dst.write_bytes(data);dst.chmod(0o755 if mode=='100755' else 0o644)
            fresh+=len(data)
finally:reader.stdin.close();assert reader.wait()==0
# Restore the committed recovery package's ignored inputs, without modifying them.
package=json.loads((S/'chicago/4d/docs/RESEARCH/glessner-v4-recovery/manifest.json').read_text())
for name,row in package['files'].items():
    src=S/'chicago/4d'/name;dst=R/'chicago/4d'/name
    if not dst.exists():
        assert src.is_file() and src.stat().st_size==row['bytes']
        dst.parent.mkdir(parents=True,exist_ok=True);os.link(src,dst)
subprocess.run(['bash','chicago/4d/tools/setup-merge-drivers.sh'],cwd=R,env=env,check=True)
subprocess.run(['git','update-index','--refresh'],cwd=R,env=env,stdout=subprocess.DEVNULL,check=True)
assert not git(R,'status','--porcelain').strip()
assert git(S,'rev-parse','HEAD').decode().strip()==oldhead
assert git(S,'write-tree').decode().strip()==oldindex
assert not git(S,'status','--porcelain').strip()
q={'complete':True,'root':str(R),'base':BASE,'base_tree':git(R,'write-tree').decode().strip(),'private_code_bytes':copied,'fixed_input_shared_bytes':shared,'new_blob_bytes':fresh,'prior_qualified_source_preserved':True,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'living-flora-checkout.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps(q),flush=True)
