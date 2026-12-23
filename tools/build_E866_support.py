from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
for p,h in read('data/metadata/E866_preregistration.json')['bindings'].items():assert sha(p)==h,p
rows=[]
for name in ['E865_io.py','E865_release_gate_contract.py','issue_E865_launch_permit.py','run_E865_final.py','prepare_E865_reading.py','record_E865_reading.py']:
 source='tools/'+name;dest=source.replace('E865','E866');s=(R/source).read_text(encoding='utf8').replace('E865','E866');(R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),changes='scope labels only'))
write('data/metadata/E866_support_build_manifest.json',dict(utc=now(),before_actual_audit_nativeworker=True,adapters=rows,original_sources_unchanged=True));print(json.dumps(dict(adapters=len(rows))))
