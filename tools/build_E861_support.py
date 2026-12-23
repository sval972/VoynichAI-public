from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
for p,h in read('data/metadata/E861_preregistration.json')['bindings'].items():assert sha(p)==h,p
rows=[]
for name in ['E860_io.py','E860_runtime_identity.py','E860_runtime_identity_worker.py','qualify_E860_release.py','E860_release_gate_contract.py','issue_E860_launch_permit.py','record_E860_reading.py']:
 source='tools/'+name;dest=source.replace('E860','E861');s=(R/source).read_text(encoding='utf8').replace('E860','E861');(R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),scope_label_only=True))
write('data/metadata/E861_support_build_manifest.json',dict(utc=now(),adapters=rows,before_target_imports=True,original_sources_unchanged=True));print(json.dumps(dict(adapters=len(rows))))
