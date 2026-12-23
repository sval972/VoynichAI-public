from pathlib import Path
import sys,importlib.metadata as im,csv,base64
sys.path.insert(0,str(Path.cwd()))
from packaging.utils import canonicalize_name
from tools.run_positional_inventory import load,dump,sha
p=load('data/metadata/E425_preregistration.json');a=load('results/E425/v1/independent_audit.json');assert a['status']=='pass';out=Path('results/E425/v1/installed_metadata_snapshot');out.mkdir(exist_ok=False);site=Path(p['environment'])/'Lib/site-packages';ds={canonicalize_name(d.metadata['Name']):d for d in im.distributions(path=[str(site)])};ledger={};count=0;size=0
for asset in p['assets']:
    name=asset['name'];d=ds[name];dest=out/name;dest.mkdir();files=[]
    for f in ['METADATA','RECORD','WHEEL','INSTALLER','direct_url.json']:
        text=d.read_text(f)
        if text is not None:q=dest/f;q.write_text(text,encoding='utf8');files.append(dict(path=q.as_posix(),sha256=sha(q)))
    for r in csv.reader(d.read_text('RECORD').splitlines()):
        f,h,n=r
        if not h:continue
        kind,value=h.split('=',1);assert kind=='sha256';path=Path(d.locate_file(f)).resolve().relative_to(Path.cwd()).as_posix();digest=base64.urlsafe_b64decode(value+'='*((4-len(value)%4)%4)).hex();entry=dict(sha256=digest,bytes=int(n))
        if path in ledger:assert ledger[path]==entry
        ledger[path]=entry;count+=1;size+=int(n)
assert count==a['installed_record_files_checked'] and size==a['installed_record_bytes_checked']
dump(Path('results/E425/v1/installed_record_declared_hash_ledger.json'),dict(status='pass',source='Copied installed RECORD digests, each byte validated in frozen corrected independent audit; not a third fresh full hash pass',hashes=ledger,record_entries=count,record_bytes=size,unique_files=len(ledger)))
print(dict(metadata_snapshot=True,record_entries=count,unique_files=len(ledger)))
