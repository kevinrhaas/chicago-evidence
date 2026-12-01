"""Prepare/post-verify ONLY the approved new disposable R7 root, without recopying it.

All full source inventories stream into gzip with 1 MiB file buffers. No original
tool, assertion, cap, job count, source byte, primary index/ref or old root changes.
"""
from __future__ import annotations
import argparse, gzip, hashlib, json, os, shutil, stat, subprocess, time
from pathlib import Path
import living_flora_native_execution_layout_r8 as m
import prepare_living_flora_native_source_r7 as old

W, R, S = m.W, m.EXECUTION, m.MANUAL
OUT=W/'living-flora-native-source-r8-preparation'
NEGATIVE=W/'living-flora-native-r7-incomplete-memory-receipt.json'
NEGATIVE_SHA='0ff0c0bdc0376060378ba5179b2639c2f5f3f15a4f2ede8f94ed5e085cbcb1dd'
PRIOR=W/'living-flora-native-source-r7-layout.json'
PRIOR_SHA='647964446ceca6d206f10fdc5f7f7dbb3122d41d1dc5f108ef8477e03373b033'

def memory():
    c=Path('/sys/fs/cgroup')
    return {n:(c/n).read_text().strip() for n in ('memory.current','memory.max','memory.events','memory.stat')}

def records(root):
    child=subprocess.Popen(['git','ls-tree','-rzl',m.TREE],cwd=root,env=m.git_env(),stdout=subprocess.PIPE)
    buf=b''
    try:
        for block in iter(lambda:child.stdout.read(65536),b''):
            buf+=block
            while b'\0' in buf:
                raw,buf=buf.split(b'\0',1);meta,name=raw.split(b'\t',1)
                mode,kind,oid,size=meta.decode().split();m.require(kind=='blob','unexpected Git object')
                yield os.fsdecode(name),{'mode':mode,'oid':oid,'bytes':int(size)}
        m.require(not buf and child.wait()==0,'incomplete Git tree listing')
    finally:
        child.stdout.close()
        if child.poll() is None:child.terminate();child.wait()

def guard(root):
    m.require(m.git(root,'rev-parse','HEAD')==m.HEAD and m.git(root,'symbolic-ref','--short','HEAD')==m.BRANCH,'source HEAD/branch changed')
    subprocess.run(['git','diff','--cached','--quiet',m.TREE,'--'],cwd=root,env=m.git_env(),check=True)

def paired_inventory(label):
    """Write original v1 inventory shape without constructing its large dictionaries."""
    guard(S);guard(R);paths={k:OUT/(label+'-'+k+'.json.gz') for k in ('manual','execution')}
    streams={};handles={};count=total=0
    try:
        for k,root in [('manual',S),('execution',R)]:
            handles[k]=paths[k].open('xb');streams[k]=gzip.GzipFile(fileobj=handles[k],mode='wb',mtime=0)
            header={'schema':'living-flora-source-inventory/v1','root':str(root),'head':m.HEAD,
                'index_tree':m.TREE,'branch':m.BRANCH,'utc':old.utc()}
            streams[k].write((json.dumps(header)[:-1]+',"git_entries":{').encode())
        first=True
        for name,row in records(S):
            encoded=(('' if first else ',')+json.dumps(name)+':'+json.dumps(row)).encode()
            for stream in streams.values():stream.write(encoded)
            first=False;count+=1;total+=row['bytes']
        m.require(count==28262 and total==6814353392,'unexpected complete GitT inventory size')
        for stream in streams.values():stream.write(b'},"files":{')
        first=True
        for name,want in records(S):
            a,b=old.file_row(S/name,want),old.file_row(R/name,want)
            m.require(all(a[k]==b[k] for k in ('mode','oid','sha256','bytes')),'primary/execution source differs: '+name)
            for k,row in [('manual',a),('execution',b)]:
                streams[k].write((('' if first else ',')+json.dumps(name)+':'+json.dumps(row)).encode())
            first=False
        for stream in streams.values():stream.write(b'}}\n')
    finally:
        for stream in streams.values():stream.close()
        for handle in handles.values():handle.close()
    guard(S);guard(R)
    return old.write(OUT/(label+'.json'),{k:m.ref(p) for k,p in paths.items()})

def retirement_inventory():
    target=OUT/'retired-private-files.jsonl.gz';device=R.stat().st_dev;count=total=0
    with target.open('xb') as handle,gzip.GzipFile(fileobj=handle,mode='wb',mtime=0) as stream:
        for prefix in m.NEW_READONLY_PREFIXES:
            root=R/prefix;m.require(root.is_dir() and not root.is_symlink() and not os.path.ismount(root),'new private prefix is not a disposable real directory')
            for directory,dirs,files in os.walk(root,followlinks=False):
                for name in dirs:
                    p=Path(directory)/name;m.require(not p.is_symlink() and not os.path.ismount(p),'nested link/mount in retirement scope')
                for name in files:
                    p=Path(directory)/name;s=p.lstat()
                    m.require(stat.S_ISREG(s.st_mode) and s.st_dev==device and s.st_nlink==1,'retirement input is not a private regular file')
                    row={'path':str(p.relative_to(R)),**old.file_row(p),'permissions':stat.S_IMODE(s.st_mode)}
                    stream.write((json.dumps(row)+'\n').encode());count+=1;total+=s.st_size
    return {'inventory':m.ref(target),'files':count,'bytes':total}

def prepare(pin):
    m.require(not OUT.exists() and not m.LAYOUT.exists() and not m.POST.exists(),'R8 outputs exist; preserve partial state')
    m.require(m.digest(PRIOR)==PRIOR_SHA and m.digest(NEGATIVE)==NEGATIVE_SHA,'R7 READY/negative proof changed')
    p=json.loads(Path(pin).read_text());m.require(p['candidate_tree']==m.TREE and p['head_before_commit']==p['base']==m.HEAD and p['branch']==m.BRANCH,'wrong source input')
    m.require(shutil.disk_usage(W).free>20_000_000,'insufficient metadata space for retained full source proofs')
    prior=m.document(m.ref(PRIOR));m.prior.verify_ready(p,m.ref(PRIOR));initial_memory=memory()
    OUT.mkdir();before=paired_inventory('before-transition');retired=retirement_inventory()
    plan={'candidate_tree':m.TREE,'execution_root':str(R),'retired_only_prefixes':list(m.NEW_READONLY_PREFIXES),
        'before':before,'retired_private_files':retired['inventory'],'retired_private_file_count':retired['files'],
        'retired_private_bytes':retired['bytes'],'negative_native':m.ref(NEGATIVE),'prior_layout':m.ref(PRIOR),
        'memory_before':initial_memory,'helper':m.ref(__file__),'created_utc':old.utc(),'complete':False}
    intent=old.write(OUT/'transition-intent.json',plan);mounts={m.ASSETS:prior['assets_mount']};daemons=[]
    for prefix in m.NEW_READONLY_PREFIXES:
        target=R/prefix;m.require(not os.path.ismount(target) and target.is_dir() and not target.is_symlink(),'retirement target changed')
        shutil.rmtree(target);target.mkdir()
        argv=[str(old.BINDFS),'-f','--no-allow-other','-r','-o','attr_timeout=600,entry_timeout=600',str(S/prefix),str(target)]
        log=OUT/('mount-'+prefix.replace('/','_')+'.log')
        with log.open('xb') as stream:child=subprocess.Popen(argv,env=m.git_env(),stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
        for _ in range(100):
            try:row=m.mount_row(target);break
            except ValueError:m.require(child.poll() is None,'new RO mount failed; preserve partial state');time.sleep(.1)
        else:raise ValueError('new RO mount did not appear; preserve partial state')
        mounts[prefix]=row;daemons.append({'prefix':prefix,'pid':child.pid,'argv':argv,'log':str(log)})
        print(json.dumps({'mounted_readonly':prefix,'pid':child.pid,'utc':old.utc()}),flush=True)
    m.check_mounts(mounts,live=True);after=paired_inventory('ready')
    transition={**plan,'complete':True,'intent':intent,'after':after,'readonly_mounts':mounts,
        'new_daemons':daemons,'original_asset_mount_untouched':True,'memory_after':memory(),'completed_utc':old.utc()}
    transition_row=old.write(OUT/'transition.json',transition)
    tickets=old.ticket_snapshot(R/'chicago/4d/tickets',OUT/'tickets-before.json.gz');t=m.document(tickets)
    runtime=old.write(OUT/'runtime-inventory.json.gz',old.runtime_scan(m.SUPPORT/'node_modules'))
    m.require(runtime['sha256']==prior['runtime_inventory']['sha256'],'actual runtime changed since R7')
    q={**prior,'execution_layout_revision':'r8-thin-in-place','prior_layout':m.ref(PRIOR),
        'prior_reader':m.ref(m.prior.__file__),'verifier':m.ref(m.__file__),'helper':m.ref(__file__),
        'created_utc':old.utc(),'prepared_from_source_pin':m.ref(pin),'before':after,
        'pre_transition_before':before,'transition':transition_row,'readonly_mounts':mounts,
        'shared_readonly_prefixes':list(m.READONLY_PREFIXES),'execution_environment':m.ENVIRONMENT,
        'private_tracked_bytes':882284541,'tickets_before':tickets,'tickets_before_root':str(R/'chicago/4d/tickets'),
        'canonical_ticket_head':t['head'],'canonical_ticket_count':t['canonical_ticket_count'],
        'runtime_inventory':runtime,'memory_before':initial_memory,'memory_ready':memory(),
        'prior_native_positive_parts_inherited':False,'publication_built_here_yet':True,
        'publication_qualification_claimed':False,'new_daemons':daemons}
    old.write(m.LAYOUT,q)
    print(json.dumps({'complete':True,'layout':m.ref(m.LAYOUT),'transition':transition_row,
        'execution_root':str(R),'private_tracked_bytes':882284541,'tickets_initial_head':t['head'],
        'tickets_initial_count':t['canonical_ticket_count'],'memory_ready':q['memory_ready']}),flush=True)

def post(native):
    m.require(not m.POST.exists(),'R8 post exists; preserve it')
    q=json.loads(Path(native).read_text());p=q['source'];layout=m.document(p['execution_layout'])
    m.require(q.get('complete') is True and q.get('execution_root')==str(R),'need actual complete R8 Native')
    m.check_mounts(layout['readonly_mounts'],live=True);after=paired_inventory('post-native')
    runtime=old.runtime_scan(m.SUPPORT/'node_modules');m.require(runtime==m.document(layout['runtime_inventory']),'runtime changed during Native')
    tickets=old.ticket_snapshot(R/'chicago/4d/tickets',OUT/'tickets-after.json.gz');m.prior.check_ticket(R)
    result={'schema':'living-flora-native-execution-post/v1','complete':True,'manual_root':str(S),
        'execution_root':str(R),'publication_root':str(R/'site/4d'),'head_before_commit':m.HEAD,
        'candidate_tree':m.TREE,'layout':p['execution_layout'],'native_qualification':m.ref(native),
        'native_completed_utc':q['utc'],'created_utc':old.utc(),'before':layout['before'],'after':after,
        'assets_mount':m.mount_row(R/m.ASSETS),'readonly_mounts':layout['readonly_mounts'],
        'runtime_inventory':layout['runtime_inventory'],'tickets_after':tickets,'helper':m.ref(__file__),
        'primary_layout_scope':'manual-checkout-only','no_local_primary_native_claim':True,'memory_post':memory()}
    old.write(m.POST,result);print(json.dumps(m.verify(p,native,m.ref(m.POST))),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=('prepare','post'))
    parser.add_argument('--source-pin');parser.add_argument('--native-qualification');args=parser.parse_args()
    if args.phase=='prepare':m.require(args.source_pin and not args.native_qualification,'explicit prior source pin required');prepare(args.source_pin)
    else:m.require(args.native_qualification and not args.source_pin,'actual qualification required');post(args.native_qualification)
