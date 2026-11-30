R8 post-proof storage plan — prepared instructions only, 2026-11-30 UTC

Run only after the complete original R8 Native controller has finished successfully
and Root has renewed its own lap. No action in this plan has been executed.
Keep candidate p8, every frozen helper, primary source, private Root7 Git/DATA/
runtime/publication, all nine source mounts, and every existing checkpoint intact.

The target is the task-owned metadata directory
`/workspace/work/living-flora-native-source-r8-preparation`. Its current 20 regular
files total 15,069,624 bytes. Copy them privately into the new, initially absent
`/dev/shm/living-flora-r8-post-proof-storage`, then cover the existing nonempty
target with that copy. Leave the original directory/files in place underneath.

The installed binary is
`/tmp/living-flora-bindfs-package/root/usr/bin/bindfs`, SHA256
`448177651f8fe35b1a42fd5e7f127103f14bfd40789f49ad837cc57527de5dbf`.
Its actual `--help` supports `-f`, `--no-allow-other` and `-o`; its linked library
is libfuse3.so.4 (installed implementation 3.17.2). FUSE3 permits a nonempty
mountpoint without requiring the old FUSE2 `nonempty` option. Static inspection
also finds bindfs's internal `-ononempty` compatibility token and fusermount3's
recognized `nonempty` token; its presence is not evidence that this command needs
an extra argument. The linked library has no legacy nonempty token or old
empty-mountpoint refusal. This was read-only inspection, not an actual mount probe.

Use exactly this existing command in a retained foreground tool session after the
validated copy is ready:

```sh
/tmp/living-flora-bindfs-package/root/usr/bin/bindfs -f --no-allow-other /dev/shm/living-flora-r8-post-proof-storage /workspace/work/living-flora-native-source-r8-preparation
```

This storage mount must be RW because the original post helper writes new files
there. Do not supply `-r`, `--perms`, `nonempty`, or alter any existing mount.
Redirect its full stdout/stderr to a NEW log outside the covered directory,
for example `/workspace/work/living-flora-r8-post-proof-storage-mount.log`.
Keep the foreground mount session alive. If this exact mount fails, retain the
copy/log/originals; do not empty the target or change a source mount to force it.

Validated-copy and receipt checklist:

1. Confirm actual Native complete/source p8 and quiescence; save its exact receipt
   binding and the completed own-lap renewal receipt. Confirm cachePOST output
   `/workspace/work/living-flora-data-cache-post-native-r8` is still absent.
2. Capture the old target directory identity/mode/uid/gid and open a directory FD
   before covering it (`os.open(target, os.O_RDONLY | os.O_DIRECTORY)`). Keep this
   FD open in the setup process until the old hidden files have been rechecked.
3. Inventory every current target leaf: relative name, type, SHA256, size,
   permissions, uid/gid and device/inode. Expect the known 20 regular files, no
   symlinks/nested mounts. If the set differs, inspect and retain the actual set
   rather than silently dropping additional evidence. Use bounded file reads.
4. Create only the new absent backing directory, copy each file with copy2, and
   preserve directory permissions. Never link the new copy to the originals.
   Verify the complete leaf set, every hash/size/mode/uid/gid, and private nlink1
   with distinct device/inode pairs. Rehash originals after copying. Retain this
   manifest and setup intent OUTSIDE the target (or on the new backing) using
   exclusive new filenames. Do not rename/move/delete the original target.
5. Before overlay, capture all eight source-mount daemon identities (boot ID,
   PID, /proc/PID/stat start_ticks, exact argv/exe digest), and original fd1/fd2
   device/inode/type/mode/size/readlink. They are the eight `new_daemons` in the
   frozen R8 READY; actual PIDs are 3149889,3149900,3149903,3149907,3149911,
   3149914,3149921,3149925. Revalidate identity from READY, not PID alone.
6. Run the exact bindfs command. Record actual new PID/session, executable hash,
   argv, mountinfo source/target/RW epoch, backing and visible directory identities.
   Verify the visible complete initial manifest matches both original and copy.
   Using `os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=old_directory_fd)`,
   rehash all hidden originals and check their original modes/identities. Close
   the old directory FD only after this validation/receipt completes.
7. Run only cheap `verify_ready(p8,p8.execution_layout)` and verify all nine old
   source epochs/actual Root7 identities remain identical. The metadata directory
   inode/device is not a proof invariant: retained readers check regular nonsymlink
   files and path+content SHA256. No helper/pin bytes change. Record that these are
   copied retained evidence bytes, not a new Native or source qualification.
8. Execute the already reviewed original R8 post helper, then its append-only
   observation command. The paired gzip inventories plus tickets output are
   approximately 7.41 MB and now land on the new backing; future exact compressed
   lengths depend on observed metadata/UTC/ticket changes. Keep cachePOST's fresh
   output absent until its own helper creates it; its expected archive is about
   2,217,882 bytes plus a small receipt, which stays on root storage.
9. After post/observation, BEFORE qualified evidence packaging or Root7 retirement,
   retain the ACTUAL eight original daemon log transcripts through `/proc` FDs,
   as below. Their still-open descriptors refer to hidden originals. Visible
   copied `mount-*.log` files preserve the initial snapshot and must not be called
   the final live daemon transcript. The existing asset PID3112558 and its log
   are outside this overlay and remain untouched.

Original-fd transcript capture, prepared code pattern (Root supplies only fresh
output paths and the saved setup identities). Run after post with those eight
daemons still alive; do not open/truncate their original log paths:

```python
# saved_daemons is the setup receipt's actual PID/start_ticks/argv/fd1/fd2 table.
# The visible W path is on the new backing and remains inside evidence scope.
import base64, hashlib, json, os, stat
from pathlib import Path
out = Path('/workspace/work/living-flora-native-source-r8-preparation/original-daemon-fd-observations')
out.mkdir(exist_ok=False)
captures = []
for saved in saved_daemons:
    pid = saved['pid']
    proc = Path('/proc') / str(pid)
    raw_stat = (proc / 'stat').read_text()
    start_ticks = raw_stat[raw_stat.rfind(')') + 2:].split()[19]
    assert start_ticks == saved['start_ticks']
    assert Path('/proc/sys/kernel/random/boot_id').read_text().strip() == saved['boot_id']
    assert (proc / 'cmdline').read_bytes() == base64.b64decode(saved['argv_b64'], validate=True)
    assert (proc / 'exe').resolve() == Path(saved['exe']['path']).resolve()
    with (proc / 'exe').open('rb') as executable:
        assert hashlib.file_digest(executable, 'sha256').hexdigest() == saved['exe']['sha256']
    for number, stream_name in [(1, 'stdout'), (2, 'stderr')]:
        fd = os.open(proc / 'fd' / str(number), os.O_RDONLY | os.O_CLOEXEC)
        try:
            before = os.fstat(fd)
            assert stat.S_ISREG(before.st_mode)
            original = saved['fds'][str(number)]
            assert [before.st_dev, before.st_ino] == original['device_inode']
            target = out / f'{pid}-{stream_name}-original-fd.log'
            h = hashlib.sha256()
            offset = 0
            with target.open('xb') as output:
                while True:
                    block = os.pread(fd, 65536, offset)
                    if not block:
                        break
                    output.write(block)
                    h.update(block)
                    offset += len(block)
            after = os.fstat(fd)
            assert (before.st_dev, before.st_ino, before.st_size,
                    before.st_mtime_ns, before.st_ctime_ns) == (
                    after.st_dev, after.st_ino, after.st_size,
                    after.st_mtime_ns, after.st_ctime_ns)
            assert offset == before.st_size
            captures.append({'pid': pid, 'start_ticks': start_ticks,
                'stream': stream_name, 'source': f'/proc/{pid}/fd/{number}',
                'original_device_inode': [before.st_dev, before.st_ino],
                'original_mode': stat.S_IMODE(before.st_mode),
                'path': str(target), 'bytes': offset, 'sha256': h.hexdigest(),
                'method': 'os.pread; original daemon FD offset unchanged'})
        finally:
            os.close(fd)
with (out / 'original-daemon-fd-captures.json').open('x') as output:
    json.dump(captures, output, indent=2)
    output.write('\n')
```

Save the exact NUL-separated cmdline bytes as base64 in `argv_b64` in the setup
receipt; do not serialize Python bytes directly. Save the boot ID, string
`start_ticks`, executable path/hash and both `fds` rows too. If a log
changes during a snapshot, keep the actual partial capture and report it; do not
overwrite it or label it complete. A new explicitly named attempt may be retained
only after inspecting the change. Both FDs were intentionally merged onto one
original regular file by the mount-launch Popen; retaining two exact copies is
small and states their actual shared-inode provenance without separating merged
stdout/stderr that the original launch did not separate.

Retain setup/copy/mount receipts, original-fd capture metadata and every raw
captured log in the bounded task evidence closure. No stage or original evidence
record is removed by this plan.
