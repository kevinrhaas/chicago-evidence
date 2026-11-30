"""Retain incoming bytes only after proving every regenerated export semantically identical."""
import datetime,gzip,hashlib,io,json,os,shutil,subprocess,xml.etree.ElementTree as E,zipfile
from pathlib import Path
app=Path.cwd();root=app.parent.parent;w=app/'work/facial-hair-eyelids-3864'
authored='4d6e5dfd3914e6159343c3fbeb43629c29d77ab5';dev='bf538fe4c2f1bf86c32f548f63866662bcb4d69d';olddev='b149e08dd8c1062a56f4fcf1e4f02940972fa1e9'
env=dict(os.environ);env.update(GIT_CONFIG_COUNT='4',GIT_CONFIG_KEY_0='credential.helper',GIT_CONFIG_VALUE_0='',GIT_CONFIG_KEY_1='credential.helper',GIT_CONFIG_VALUE_1='!gh auth git-credential',GIT_CONFIG_KEY_2='http.extraheader',GIT_CONFIG_VALUE_2='',GIT_CONFIG_KEY_3='http.https://github.com/.extraheader',GIT_CONFIG_VALUE_3='')
def git(*args):return subprocess.check_output(['git',*args],cwd=root,env=env,text=True).strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mark(phase,**extra):
 r={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'phase':phase,'authoredHead':authored,'incomingDev':dev,**extra};(w/'mechanical-lap-status.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r),flush=True)
assert git('rev-parse','HEAD')==authored and git('rev-parse','MERGE_HEAD')==dev and not git('diff','--name-only','--diff-filter=U')
assert json.loads((w/'mechanical-lap-status.json').read_text())['phase']=='publish'
failed=(w/'mechanical-bf538-lap.log').read_text();assert 'Unexpected generated changes need inspection' in failed and 'AssertionError' in failed
assert 'published ' in (w/'mechanical-publish.log').read_text()
assert 'last one moved nothing' in (w/'mechanical-scene-tail.log').read_text()
expected=set(git('diff','--name-only',olddev,authored).splitlines())
extra=set(git('diff','--cached','--name-only',dev).splitlines())-expected
paths=[
 'chicago/4d/data/research/convergence_coverage.json.gz',
 'chicago/4d/data/research/location_reconciliation.json.gz',
 'chicago/4d/data/research/research_spend_ledger.json.gz',
 'chicago/reference/resident-research/T-0509/T-0509_resident_research_working.xlsx',
 'chicago/reference/resident-research/final/audit/resident_audit_master.xlsx',
]
assert extra==set(paths),sorted(extra)
archive=w/'mechanical-serialization-normalization';assert not archive.exists();archive.mkdir()
rows=[];incoming_bytes={}
for p in paths:
 before=subprocess.check_output(['git','show',dev+':'+p],cwd=root);after=(root/p).read_bytes();incoming_bytes[p]=before
 target=archive/'generated'/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(after)
 row={'path':p,'incomingSHA256':hashlib.sha256(before).hexdigest(),'generatedSHA256':hashlib.sha256(after).hexdigest(),'generatedArchivePath':str(target.relative_to(w))}
 if p.endswith('.gz'):
  a,b=gzip.decompress(before),gzip.decompress(after);assert a==b,p
  row.update(kind='gzip',decompressedBytesIdentical=True,payloadSHA256=hashlib.sha256(a).hexdigest(),headerBefore=before[:10].hex(),headerAfter=after[:10].hex())
 else:
  members=[]
  with zipfile.ZipFile(io.BytesIO(before))as a,zipfile.ZipFile(io.BytesIO(after))as b:
   assert set(a.namelist())==set(b.namelist()),p
   for n in sorted(a.namelist()):
    ca=E.canonicalize(a.read(n),rewrite_prefixes=True);cb=E.canonicalize(b.read(n),rewrite_prefixes=True);assert ca==cb,(p,n)
    members.append({'member':n,'canonicalXMLSHA256':hashlib.sha256(ca.encode()).hexdigest()})
  row.update(kind='xlsx',allCanonicalXMLMembersIdentical=True,members=members)
 rows.append(row)
# Only now restore the byte-preserved upstream serialization. Every payload and
# every workbook XML member has already been checked; no cell/style is discarded.
for p,b in incoming_bytes.items():(root/p).write_bytes(b)
subprocess.run(['git','add',*paths],cwd=root,check=True)
record={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'incomingDev':dev,'files':rows,'allFivePayloadsEquivalent':True,'incomingBytesRetained':True,'noResearchDataOrWorkbookStyleChange':True,'reason':'Three gzip headers differ only in platform serialization; two XLSX packages use different equivalent XML namespace serialization. Keep the original incoming bytes after exact decompressed/canonical-XML proof. This removes unrelated generated serialization churn, including both files outside chicago/4d.'}
(archive/'proof.json').write_text(json.dumps(record,indent=2)+'\n')
assert not git('diff','--name-only')
delta=git('diff','--cached','--name-only',dev).splitlines();assert not(set(delta)-expected)
feature=[r for r in json.loads((w/'devb149-integration-audit.json').read_text())['checks']if r['from']=='0782f2f2181b369bf0eb4443142dd9a2911b8ff1'];assert len(feature)==75
for r in feature:assert sha(root/r['path'])==r['sha256'],r['path']
prefix=subprocess.check_output(['git','show',olddev+':chicago/4d/docs/LIBERTIES.md'],cwd=root)
own=subprocess.check_output(['git','show',authored+':chicago/4d/docs/LIBERTIES.md'],cwd=root);assert own.startswith(prefix);suffix=own[len(prefix):]
incoming=subprocess.check_output(['git','show',dev+':chicago/4d/docs/LIBERTIES.md'],cwd=root)
assert (app/'docs/LIBERTIES.md').read_bytes()==incoming+suffix
assert (app/'tools/check.sh').read_bytes()==subprocess.check_output(['git','show',authored+':chicago/4d/tools/check.sh'],cwd=root)
subprocess.run(['git','diff','--cached','--check'],cwd=root,check=True)
f=json.loads((w/'frozen.json').read_text());g=json.loads((w/'complete-native-gate.json').read_text())
assert g['all_original_checks_passed']and g['source_tree']==f['tree']and g['source_declarations']==1480
assert json.loads((w/'preflight-final.json').read_text())['exit_code']==0
# Reuse the already-reviewed commit/proof tail only after all original guards
# hold. Stage its result under a temporary name; publish the complete audit
# atomically so the next coordinator never reads a partially written record.
source=(w/'mechanical-bf538-lap.py').read_text();tail=source[source.index("tree=git('write-tree')"):]
tail=tail.replace("w/'mechanical-dev-lap.json'","w/'mechanical-dev-lap-pending.json'")
exec(compile(tail,'mechanical-bf538-lap.py:guarded-commit-tail','exec'))
pending=w/'mechanical-dev-lap-pending.json';m=json.loads(pending.read_text());m.update(serializationOnlyExportsRetainedVerbatim=True,serializationEquivalenceProof='mechanical-serialization-normalization/proof.json',noResearchDataOrWorkbookStyleChange=True)
pending.write_text(json.dumps(m,indent=2)+'\n');pending.replace(w/'mechanical-dev-lap.json')
mark('mechanical-merge-committed-needs-preflight-and-combined-CI',head=m['head'],tree=m['tree'])
