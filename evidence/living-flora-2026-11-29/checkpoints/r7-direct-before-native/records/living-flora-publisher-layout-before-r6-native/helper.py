#!/usr/bin/env python3
"""Stable, inert publisher epoch reader and pre-Native recorder; no payload reads.

Execute only after writers/browsers stop and before the first original R6 Native
part. The historical R5 repair and epoch observation are never rewritten.
"""
import argparse, datetime as dt, hashlib, json, os, re, stat, subprocess
from pathlib import Path

W=Path('/workspace/work'); R=W/'living-flora'; SITE=R/'site/4d'
BACK=Path('/dev/shm/living-flora-published'); ALIAS=Path('/tmp/living-flora-published')
SAVED=W/'living-flora-site-alias-before-bindfs'; REPAIR=W/'living-flora-native-layout-repair.json'
ANCHOR=W/'living-flora-release-helper-review/20261129T171702218901Z/snapshot-bindfs-review.json'
REPAIR_SHA='aae2eafcddce79a73eabd9ca97a2b0a60f01dbed282396a1e7a6b53a16d084f5'
ANCHOR_SHA='4749007ccd2ad3a68587bf1f0d11d4cdfd73bc724d2419129d0487aca2da4d72'
R5_TREE='277a9e0d96d3338a59a98e2e4fe1a7df8de58070'
D='79c238dca750617a1d262f6354346f6c4f2f165d'; BRANCH='steward/t3866-living-flora'
EXE=Path('/tmp/living-flora-bindfs-package/root/usr/bin/bindfs')
EXE_SHA='448177651f8fe35b1a42fd5e7f127103f14bfd40789f49ad837cc57527de5dbf'
ARGV=[str(EXE),'-f','--no-allow-other',str(BACK),str(SITE)]
ENV={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_OPTIONAL_LOCKS':'0','GIT_TERMINAL_PROMPT':'0'}
def sha(b): return hashlib.sha256(b).hexdigest()
def encoded(q): return (json.dumps(q,indent=2,sort_keys=True)+'\n').encode()
def binding(p): return {'path':str(p),'sha256':sha(Path(p).read_bytes())}
def git(*a): return subprocess.check_output(['git','--no-optional-locks',*a],cwd=R,env=ENV)
def write(p,b):
    with p.open('xb') as f: f.write(b); f.flush(); os.fsync(f.fileno())
    return binding(p)
def work_file(row):
    p=Path(row['path']).resolve(strict=True)
    assert p.is_relative_to(W) and not p.is_relative_to(R) and p.is_file()
    assert re.fullmatch('[0-9a-f]{64}',row['sha256']) and binding(p)['sha256']==row['sha256']
    return p
def stage(tree):
    assert re.fullmatch('[0-9a-f]{40}',tree) and git('cat-file','-t',tree).strip()==b'tree'
    assert git('rev-parse','HEAD').decode().strip()==D
    assert git('rev-parse','--abbrev-ref','HEAD').decode().strip()==BRANCH
    assert not git('diff','--name-only') and not git('ls-files','--unmerged','-z')
    assert not git('ls-files','--others','--exclude-standard','-z')
    subprocess.run(['git','--no-optional-locks','diff','--cached','--quiet',tree],cwd=R,env=ENV,check=True)
    p=Path(git('rev-parse','--git-path','index').decode().strip()); p=p if p.is_absolute() else R/p
    return {'head_before_commit':D,'candidate_tree':tree,'branch':BRANCH,'index_sha256':sha(p.read_bytes())}
def read_epoch():
    assert binding(REPAIR)['sha256']==REPAIR_SHA and binding(ANCHOR)['sha256']==ANCHOR_SHA
    repair=json.loads(REPAIR.read_bytes()); anchor=json.loads(ANCHOR.read_bytes())
    assert repair['source_tree']==R5_TREE and repair['source_changed'] is False
    for k in ('complete','published_payload_bytes_unchanged','real_directory_mount','git_check_ignore_passed','app_source_and_index_unchanged'):
        assert repair[k] is True
    assert repair['backing']==str(BACK) and repair['live_published_logical']==str(SITE)
    assert repair['saved_original_symlink']==str(SAVED) and repair['old_link_text']==str(ALIAS)
    observed=anchor['actual_metadata_observations']; identities={}
    for old in observed['root_and_alias_lstat']:
        p=Path(old['path']); s=p.lstat(); link=stat.S_ISLNK(s.st_mode)
        assert link==old['symlink'] and [s.st_dev,s.st_ino,s.st_uid,s.st_gid]==[old[k] for k in ('device','inode','uid','gid')]
        if link: assert os.readlink(p)==old['link']
        else: assert stat.S_ISDIR(s.st_mode) and p.resolve()==p
        identities[str(p)]={'device':s.st_dev,'inode':s.st_ino,'mode':stat.S_IMODE(s.st_mode),
                            'uid':s.st_uid,'gid':s.st_gid,'link':os.readlink(p) if link else None}
    assert ALIAS.resolve()==BACK and os.path.ismount(SITE)
    lines=[line for line in Path('/proc/self/mountinfo').read_text().splitlines() if line.split(' - ',1)[0].split()[4]==str(SITE)]
    assert lines==[observed['mountinfo_line']], 'Original publication mount epoch changed'
    left,right=lines[0].split(' - ',1); a,b=left.split(),right.split()
    assert b[0]=='fuse.bindfs' and b[1]==str(BACK) and a[3]=='/'
    assert {'rw','nosuid','nodev'}<=set(a[5].split(','))
    assert {'user_id='+str(os.geteuid()),'group_id='+str(os.getegid()),'default_permissions'}<=set(b[2].split(','))
    assert os.geteuid()!=0 and identities[str(SITE)]['uid']==os.geteuid()
    pid=observed['bindfs_process']['pid']; proc=Path('/proc')/str(pid)
    argv=proc.joinpath('cmdline').read_bytes().rstrip(b'\0').decode().split('\0')
    assert argv==ARGV==observed['bindfs_process']['command']
    assert proc.joinpath('exe').resolve()==EXE.resolve() and sha(proc.joinpath('exe').read_bytes())==EXE_SHA
    assert binding(EXE)['sha256']==observed['bindfs_process']['executable_sha256']==EXE_SHA
    ticks=int(proc.joinpath('stat').read_text().rsplit(')',1)[1].split()[19])
    boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    assert re.fullmatch('[0-9a-f-]{36}',boot)
    return {'mountinfo':lines[0],'mount_id':int(a[0]),'mount_device':a[2],
            'identities':identities,'daemon':{'pid':pid,'start_ticks':ticks,'boot_id':boot,
            'argv':argv,'executable':binding(EXE)},'prior_repair':binding(REPAIR),'historical_epoch_anchor':binding(ANCHOR)}
def verify_before(row):
    p=work_file(row); q=json.loads(p.read_bytes())
    assert q['schema']=='living-flora-publisher-layout-before-native/v1' and q['complete'] is True
    assert q['pr']==2500 and q['branch']==BRANCH and q['head_before_commit']==D
    assert re.fullmatch('[0-9a-f]{40}',q['source_tree']) and q['Native_or_release_pass_claimed'] is False
    assert q['executed_helper']==binding(Path(__file__).resolve())
    for source in q['retained_inputs'].values(): work_file(source)
    assert q['retained_inputs']['helper']['sha256']==q['executed_helper']['sha256']
    assert q['retained_inputs']['repair']['sha256']==REPAIR_SHA and q['retained_inputs']['anchor']['sha256']==ANCHOR_SHA
    assert q['prior_repair']==binding(REPAIR) and q['historical_epoch_anchor']==binding(ANCHOR)
    assert dt.datetime.fromisoformat(q['created_utc']).tzinfo is not None
    return q
def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--tree',required=True); parser.add_argument('--out-dir',required=True)
    args=parser.parse_args(); out=Path(args.out_dir).resolve()
    assert out.parent==W and re.fullmatch('living-flora-publisher-layout-before-[A-Za-z0-9_-]+',out.name)
    assert not out.exists(); guard=stage(args.tree); epoch=read_epoch(); own=Path(__file__).resolve(); own_bytes=own.read_bytes()
    out.mkdir(); retained={}
    for key,p in [('helper',own),('repair',REPAIR),('anchor',ANCHOR)]: retained[key]=write(out/(key+p.suffix),p.read_bytes())
    assert stage(args.tree)==guard and read_epoch()==epoch and own.read_bytes()==own_bytes
    result={'schema':'living-flora-publisher-layout-before-native/v1','complete':True,'pr':2500,'branch':BRANCH,
        'head_before_commit':D,'source_tree':args.tree,'stage_guard':guard,'epoch':epoch,
        'prior_repair':binding(REPAIR),'historical_epoch_anchor':binding(ANCHOR),'executed_helper':binding(own),
        'retained_inputs':retained,'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),
        'payload_content_identity_claimed':False,'historical_R5_repair_source_tree':R5_TREE,
        'Native_or_release_pass_claimed':False}
    print(json.dumps(write(out/'record.json',encoded(result)),sort_keys=True))
if __name__=='__main__': main()
