from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
for p,h in read('data/metadata/LR162_preregistration.json')['bindings'].items():assert sha(p)==h,p
rows=[]
for name in ['LR161_io.py','LR161_entity.py','LR161_entity_worker.py','LR161_release_gate_contract.py','issue_LR161_launch_permit.py','record_LR161_reading.py']:
 source='tools/'+name;dest=source.replace('LR161','LR162');s=(R/source).read_text(encoding='utf8').replace('LR161','LR162').replace('bounded pinned OpenCLIP package metadata research','bounded pinned dependency metadata research')
 if name=='LR161_io.py':s+="\nREG='data/metadata/LR162_preregistration.json'\n\ndef synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))\n"
 (R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),changes='scope and fixed User-Agent labels; io adds registered metadata path/synthetic confinement helper'))
write('data/metadata/LR162_support_build_manifest.json',dict(utc=now(),before_requests=True,adapters=rows,original_sources_unchanged=True));print(json.dumps(dict(adapters=len(rows))))
