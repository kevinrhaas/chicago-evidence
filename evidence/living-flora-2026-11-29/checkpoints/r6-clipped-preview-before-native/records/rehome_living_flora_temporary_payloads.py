"""Move only this task's new mutable payload/object copies to spare shared memory.

Logical paths remain symlinks. All bytes/modes/paths are verified before the
old copies are removed. No historical snapshot, source file or Git ref changes.
"""
from pathlib import Path
import datetime, hashlib, json, os, shutil, stat, subprocess
W=Path('/workspace/work');R=W/'living-flora'
env=dict(os.environ)
for k in ('GH_TOKEN','GITHUB_TOKEN','CHICAGO_TICKETS_DIR'):env.pop(k,None)
def git(*a):return subprocess.check_output(['git',*a],cwd=R,env=env,text=True).strip()
before=(git('rev-parse','HEAD'),git('write-tree'))
assert before[1]=='8631fe73ffb19fe7728b39a942de7068ed278932'
assert not git('diff','--name-only')
def inventory(root):
    result={}
    for p in [root,*sorted(root.rglob('*'))]:
        s=p.lstat();name=str(p.relative_to(root));mode=stat.S_IMODE(s.st_mode)
        if p.is_symlink():result[name]=('link',mode,os.readlink(p))
        elif p.is_dir():result[name]=('dir',mode)
        elif p.is_file():
            with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
            result[name]=('file',mode,s.st_size,h)
        else:raise AssertionError(p)
    return result
rows=[]
for name in ('living-flora-published','living-flora-app-objects'):
    src=Path('/tmp')/name;dst=Path('/dev/shm')/name;backup=src.with_name(name+'.verified-old-copy')
    assert src.is_dir() and not src.is_symlink() and not dst.exists() and not backup.exists()
    old=inventory(src);size=sum(v[2] for v in old.values() if v[0]=='file')
    assert shutil.disk_usage(dst.parent).free>size+100_000_000
    shutil.copytree(src,dst,symlinks=True)
    assert inventory(dst)==old and inventory(src)==old
    src.rename(backup);src.symlink_to(dst,target_is_directory=True)
    assert inventory(src.resolve())==old and inventory(backup)==old
    shutil.rmtree(backup)
    row={'logical_path':str(src),'physical_path':str(dst),'verified_entries':len(old),'bytes':size,'old_copy_removed_only_after_exact_verification':True}
    rows.append(row);print(json.dumps(row),flush=True)
assert (git('rev-parse','HEAD'),git('write-tree'))==before and not git('diff','--name-only')
subprocess.run(['git','cat-file','-e',before[1]+'^{tree}'],cwd=R,env=env,check=True)
p={'complete':True,'source_head':before[0],'source_tree':before[1],'source_and_refs_unchanged':True,'historical_publications_untouched':True,'rows':rows,'tmp_free_bytes_after':shutil.disk_usage('/tmp').free,'shared_memory_free_bytes_after':shutil.disk_usage('/dev/shm').free,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(W/'living-flora-native-storage-repair.json').write_text(json.dumps(p,indent=2)+'\n')
print(json.dumps({'complete':True,'tmp_free_bytes':p['tmp_free_bytes_after'],'bytes_relocated':sum(r['bytes'] for r in rows)}),flush=True)
