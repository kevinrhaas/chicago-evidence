"""One-use metadata storage setup/capture, explicitly run only after Native.

No source/helper/ref/lease edits, gate calls, unmounts, or cleanup. Setup keeps
its foreground bindfs child alive after writing READY. Capture uses original FDs.
"""
from __future__ import annotations
import argparse, base64, datetime as dt, hashlib, json, os, re, shutil, stat, subprocess, time
from pathlib import Path

W=Path('/workspace/work');TARGET=W/'living-flora-native-source-r8-preparation'
BACK=Path('/dev/shm/living-flora-r8-post-proof-storage')
INTENT=W/'living-flora-r8-post-proof-storage-intent.json'
READY=W/'living-flora-r8-post-proof-storage-ready.json'
LOG=W/'living-flora-r8-post-proof-storage-mount.log'
PIN=W/'living-flora-candidate-r8-source.json'
PIN_SHA='619d6fa59726f3c7b4d2e9d06da3aa99de808bbc0f1e0aebbe85980fd8cf1ce9'
NATIVE=W/'living-flora-native-r8-qualification.json';STATE=W/'living-flora-state.json'
BIN=Path('/tmp/living-flora-bindfs-package/root/usr/bin/bindfs')
BIN_SHA='448177651f8fe35b1a42fd5e7f127103f14bfd40789f49ad837cc57527de5dbf'
ARGV=[str(BIN),'-f','--no-allow-other',str(BACK),str(TARGET)]
TREE='35c78d7230a5f4a8104a031c8c066ffefff879be'

def need(ok,why):
    if not ok:raise ValueError(why)
def now():return dt.datetime.now(dt.timezone.utc)
def utc():return now().isoformat()
def when(s):return dt.datetime.fromisoformat(s.replace('Z','+00:00'))
def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def ref(path):return {'path':str(Path(path).absolute()),'sha256':sha(path)}
def bound(row):
    p=Path(row['path']);need(p.is_absolute() and p.is_file() and not p.is_symlink() and sha(p)==row['sha256'],'retained binding changed: '+str(p));return p
def read(row):return json.loads(bound(row).read_text())
def save(path,q):
    with Path(path).open('x') as stream:json.dump(q,stream,indent=2);stream.write('\n');stream.flush();os.fsync(stream.fileno())
    return ref(path)
def ident(s):return {'device':s.st_dev,'inode':s.st_ino,'mode':stat.S_IMODE(s.st_mode),'uid':s.st_uid,'gid':s.st_gid,'nlink':s.st_nlink}
def file_info(path):
    s=Path(path).lstat();need(stat.S_ISREG(s.st_mode),'nonregular metadata file')
    return {**ident(s),'bytes':s.st_size,'sha256':sha(path)}
def public(row):return {k:row[k] for k in ('mode','uid','gid','bytes','sha256')}
def inventory(root):
    need(root.is_dir() and not root.is_symlink(),'metadata directory must be real')
    rows={}
    for p in sorted(root.iterdir()):
        need(p.is_file() and not p.is_symlink(),'metadata scope must contain only flat regular files')
        rows[p.name]=file_info(p)
    need(len(rows)==20,'metadata scope differs from the reviewed 20 files')
    return rows
def fd_info(fd):
    s=os.fstat(fd);need(stat.S_ISREG(s.st_mode),'daemon log must be a regular file')
    return {**ident(s),'bytes':s.st_size,'mtime_ns':s.st_mtime_ns,'ctime_ns':s.st_ctime_ns}
def process(pid):
    p=Path('/proc')/str(pid);raw=(p/'stat').read_text();argv=(p/'cmdline').read_bytes()
    return {'pid':pid,'boot_id':Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
        'start_ticks':raw[raw.rfind(')')+2:].split()[19],
        'argv_b64':base64.b64encode(argv).decode(),'argv':argv.rstrip(b'\0').decode().split('\0'),
        'exe':{'path':str((p/'exe').resolve()),'sha256':sha(p/'exe')}}
def process_same(saved):
    actual=process(saved['pid'])
    need(all(actual[k]==saved[k] for k in ('pid','boot_id','start_ticks','argv_b64','exe')),'daemon identity changed')
    return actual
def mount_row():
    for line in Path('/proc/self/mountinfo').read_text().splitlines():
        left,right=line.split(' - ',1);a,b=left.split(),right.split()
        if a[4]==str(TARGET):return {'raw':line,'id':a[0],'device':a[2],'target':a[4],
            'options':a[5],'filesystem':b[0],'source':b[1],'super_options':b[2]}
    raise ValueError('metadata storage mount absent')

def native_complete():
    need(sha(PIN)==PIN_SHA,'frozen p8 changed');p=json.loads(PIN.read_text());q=json.loads(NATIVE.read_text())
    need(q.get('complete') is True and q.get('complete_before_manual_commit') is True and q['source']==p and
        q['unique_runtime_steps']==1475 and q['jobs']==4 and q['outer_cap_seconds_per_original_part']==590 and
        q['coverage32']==[1]*32 and q['all32_residues_exactly_once'] is True and
        q['execution_root']=='/dev/shm/living-flora-native-source-r7' and q['no_prior_native_parts_inherited'] is True,
        'fresh original R8 Native is not complete')
    need(Path(q['controller_file'])==W/'run_living_flora_native_r8.py' and
        sha(q['controller_file'])==q['controller_sha256']=='4f441de723c16b5765c2ad95ad97b2ed5c14b95b448aff307a163ed6b9241987', 'Native controller changed')
    positive=[]
    for row in q['parts']:
        need(row['source_tree']==TREE and row['jobs']==4 and row['strict_real_readers'] is True and row['strict_base'] is True and
            row['no_prior_native_parts_inherited'] is True and sha(row['log'])==row['log_sha256'],'actual Native raw part changed')
        if row['passed']:
            raw=re.sub(r'\x1b\[[0-9;]*m','',Path(row['log']).read_text(errors='replace'))
            footer=re.findall(r'^CHECK PASS — part (\d+/\d+): (\d+) steps, none red\.$',raw,re.M)
            need(row['exit_code']==0 and row['timed_out'] is False and footer==[(row['part'],str(row['steps']))] and 'CHECK FAIL —' not in raw,'Native positive footer invalid')
            positive.append(row)
    need([sum(i%int(r['part'].split('/')[1])==int(r['part'].split('/')[0])-1 for r in positive) for i in range(32)]==[1]*32 and
         sum(r['steps'] for r in positive)-(len(positive)-1)*3==1475,'actual positive Native coverage incomplete')
    return p,q

def current_lap(path,expected_sha,q):
    row={'path':str(Path(path).absolute()),'sha256':expected_sha};lap=read(row)
    need(lap.get('schema')=='living-flora-owned-lap-renewal/v1' and lap.get('complete') is True and
        lap['pr']==2500 and lap['branch']=='steward/t3866-living-flora' and lap['owner']=='Living flora session' and
        lap['app_HEAD_index_unchanged'] is True and lap['only_metadata_marker_pushed'] is True,'completed own-lap renewal required')
    for item in lap['records'].values():bound(item)
    state=read(lap['state_after']);need(STATE.is_file() and not STATE.is_symlink() and
        sha(STATE)==lap['state_after']['sha256'],'renewed own-lap is not current local state')
    marker=lap['new_marker'];need(state['lap_owned'] is True and state['pr']==2500 and
        state['lap_marker_ref']=='refs/heads/lap/pr-2500' and state['lap_marker_oid']==marker['oid'] and
        state['owner']==lap['owner'] and lap['observed_remote_refs']['refs/heads/lap/pr-2500']==marker['oid'],'renewed marker/state mismatch')
    completed=dt.datetime.strptime(lap['reconciled_at_utc'],'%Y%m%dT%H%M%S%fZ').replace(tzinfo=dt.timezone.utc)
    need(when(q['utc'])<=completed<=now() and 0<=now().timestamp()-marker['timestamp']<3*3600 and
         when(state['lap_expire_utc_conservative'])>now(),'own-lap must be completed after Native and currently live')
    return row

def setup(args):
    p,q=native_complete();lap=current_lap(args.lap_receipt,args.lap_sha256,q)
    need(not any(x.exists() or x.is_symlink() for x in (BACK,INTENT,READY,LOG)),'one-use storage output exists; preserve it')
    need(not os.path.ismount(TARGET) and sha(BIN)==BIN_SHA,'storage target or binary changed')
    need(not (W/'living-flora-data-cache-post-native-r8').exists(),'cachePOST fresh output already exists')
    import living_flora_native_execution_layout_r8 as guard
    before_ready=guard.verify_ready(p,p['execution_layout']);layout=read(p['execution_layout'])
    original_fd=os.open(TARGET,os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
    try:
        original_dir=ident(os.fstat(original_fd));initial=inventory(TARGET);daemons=[]
        for row in layout['new_daemons']:
            saved=process(row['pid']);need(saved['argv']==row['argv'] and saved['exe']['sha256']==BIN_SHA,'actual source daemon differs')
            saved['prefix']=row['prefix'];saved['log']=row['log'];saved['fds']={}
            for number in (1,2):
                fd=os.open(Path('/proc')/str(row['pid'])/'fd'/str(number),os.O_RDONLY|os.O_CLOEXEC)
                try:
                    info=fd_info(fd);want=initial[Path(row['log']).name]
                    need((info['device'],info['inode'])==(want['device'],want['inode']),'daemon FD is not original metadata log')
                    saved['fds'][str(number)]={**info,'readlink':os.readlink(Path('/proc')/str(row['pid'])/'fd'/str(number))}
                finally:os.close(fd)
            daemons.append(saved)
        need(len(daemons)==8,'exact eight covered source daemons required')
        intent={'schema':'living-flora-r8-post-proof-storage-intent/v1','complete':False,'helper':ref(__file__),
            'source_pin':ref(PIN),'native_qualification':ref(NATIVE),'lap_renewal':lap,'before_ready':before_ready,
            'target':str(TARGET),'backing':str(BACK),'original_directory':original_dir,'initial_files':initial,
            'source_daemons':daemons,'argv':ARGV,'binary':ref(BIN),'created_utc':utc()}
        intent_row=save(INTENT,intent)
        BACK.mkdir(mode=original_dir['mode'])
        for name in initial:shutil.copy2(TARGET/name,BACK/name)
        shutil.copystat(TARGET,BACK);copied=inventory(BACK)
        need(all(public(copied[n])==public(initial[n]) and copied[n]['nlink']==1 and
            (copied[n]['device'],copied[n]['inode'])!=(initial[n]['device'],initial[n]['inode']) for n in initial),'metadata copy differs/is shared')
        need(inventory(TARGET)==initial,'original metadata changed during copy')
        with LOG.open('xb') as log:child=subprocess.Popen(ARGV,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        for _ in range(100):
            try:mount=mount_row();break
            except ValueError:need(child.poll() is None,'storage mount failed; preserve originals/copy/log');time.sleep(.1)
        else:raise ValueError('storage mount did not appear; preserve partial evidence')
        need(mount['filesystem']=='fuse.bindfs' and mount['source']==str(BACK) and 'rw' in mount['options'].split(','),'storage mount not actual RW backing')
        visible=inventory(TARGET);need(all(public(visible[n])==public(initial[n]) for n in initial),'visible initial copy differs')
        for name,want in initial.items():
            fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=original_fd)
            with os.fdopen(fd,'rb') as source:
                actual=ident(os.fstat(source.fileno()));actual['bytes']=os.fstat(source.fileno()).st_size
                actual['sha256']=hashlib.file_digest(source,'sha256').hexdigest()
            need(actual==want,'hidden original metadata changed')
        after_ready=guard.verify_ready(p,p['execution_layout']);need(after_ready==before_ready,'source epochs/ready changed')
        result={**intent,'schema':'living-flora-r8-post-proof-storage-ready/v1','complete':True,'intent':intent_row,
            'copied_files':copied,'visible_initial_files':visible,'hidden_originals_rehashed':True,
            'mount':mount,'mount_process':process(child.pid),'mount_log':str(LOG),'after_ready':after_ready,
            'Native_or_source_qualification_claimed':False,'created_utc':utc()}
        row=save(READY,result);print(json.dumps({'storage_ready':row,'mount_pid':child.pid,'foreground_session_held':True}),flush=True)
    finally:os.close(original_fd)
    # Root's exec session remains running; it may execute post in other sessions.
    code=child.wait();raise SystemExit(code)

def capture(args):
    ready=read({'path':str(READY),'sha256':args.ready_sha256});need(ready['complete'] is True and ready['helper']==ref(__file__),'wrong storage setup bytes')
    need(mount_row()==ready['mount'],'storage epoch changed');bound(ready['native_qualification'])
    envelope_path=W/'living-flora-native-source-r8-post-envelope.json';envelope=json.loads(envelope_path.read_text())
    need(envelope.get('complete') is True and envelope['native_qualification']==ready['native_qualification'] and
        envelope['layout']==read(ready['source_pin'])['execution_layout'] and when(envelope['created_utc'])>=when(ready['created_utc']),'post must finish after storage setup')
    bound(envelope['underlying_post'])
    out=TARGET/'original-daemon-fd-observations';need(not out.exists() and not out.is_symlink(),'capture already exists; preserve it');out.mkdir()
    captures=[]
    for saved in ready['source_daemons']:
        process_same(saved);pid=saved['pid']
        for number,label in ((1,'stdout'),(2,'stderr')):
            fd=os.open(Path('/proc')/str(pid)/'fd'/str(number),os.O_RDONLY|os.O_CLOEXEC)
            try:
                before=fd_info(fd);want=saved['fds'][str(number)]
                need((before['device'],before['inode'])==(want['device'],want['inode']),'original daemon FD changed')
                path=out/f'{pid}-{label}-original-fd.log';h=hashlib.sha256();offset=0
                with path.open('xb') as stream:
                    while True:
                        block=os.pread(fd,65536,offset)
                        if not block:break
                        stream.write(block);h.update(block);offset+=len(block)
                need(fd_info(fd)==before and offset==before['bytes'],'original log changed while captured; retain partial output')
                captures.append({'pid':pid,'start_ticks':saved['start_ticks'],'stream':label,'source':f'/proc/{pid}/fd/{number}',
                    'original_fd':before,'path':str(path),'sha256':h.hexdigest(),'bytes':offset,'method':'os.pread; original daemon offset unchanged'})
            finally:os.close(fd)
        process_same(saved)
    receipt={'schema':'living-flora-r8-original-daemon-fd-captures/v1','complete':True,'storage_ready':ref(READY),
        'post_envelope':ref(envelope_path),'helper':ref(__file__),'captures':captures,
        'visible_initial_log_copies_are_not_final_transcripts':True,'created_utc':utc()}
    need(len(captures)==16,'exact sixteen original FD transcripts required')
    row=save(out/'receipt.json',receipt);print(json.dumps({'capture_receipt':row,'captured_streams':16}),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=('setup','capture'))
    parser.add_argument('--lap-receipt');parser.add_argument('--lap-sha256');parser.add_argument('--ready-sha256');args=parser.parse_args()
    if args.action=='setup':
        need(args.lap_receipt and re.fullmatch('[0-9a-f]{64}',args.lap_sha256 or '') and not args.ready_sha256,'explicit actual completed lap receipt/hash required');setup(args)
    else:
        need(re.fullmatch('[0-9a-f]{64}',args.ready_sha256 or '') and not args.lap_receipt and not args.lap_sha256,'explicit actual storage READY hash required');capture(args)
