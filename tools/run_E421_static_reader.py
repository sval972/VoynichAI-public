from pathlib import Path
import sys,zipfile,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E421_static_zip import bounded_inventory,import_inventory
P=load('data/metadata/E421_preregistration.json');verify_bindings(P['bindings']);R=Path('results/E421/v1');R.mkdir(parents=True,exist_ok=False);start=time.monotonic();rows=[]
with zipfile.ZipFile(P['wheel']) as z:
    infos=z.infolist();names=bounded_inventory(infos,P['members']);dump(R/'zip_directory.json',[dict(name=i.filename,size=i.file_size,compressed_size=i.compress_size,CRC=i.CRC,compression=i.compress_type) for i in infos])
    for name in P['members']:
        if name not in names:rows.append(dict(member=name,status='MISSING'));continue
        data=z.read(name);out=R/'source'/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
        rows.append(dict(member=name,status='PRESERVED_STATIC',path=out.as_posix(),bytes=len(data),sha256=sha(out),imports=import_inventory(data.decode('utf8')) if name.endswith('.py') else None))
dump(R/'selected_members.json',rows);dump(R/'producer_summary.json',dict(status='pass',body_seconds=time.monotonic()-start,members_in_directory=len(infos),selected_members=len(rows),source_bytes=sum(r.get('bytes',0) for r in rows),code_executed=False,corpus_or_graphics_opened=False))
print(dict(status='pass',members=len(infos),selected=[(r['member'],r['status'],r.get('bytes')) for r in rows]))
