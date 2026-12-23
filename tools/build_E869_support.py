from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
for p,h in read('data/metadata/E869_preregistration.json')['bindings'].items():assert sha(p)==h,p
rows=[]
for name in ['E867_io.py','E867_release_gate_contract.py','issue_E867_launch_permit.py','run_E867_final.py','prepare_E867_reading.py','record_E867_reading.py']:
 source='tools/'+name;dest=source.replace('E867','E869');s=(R/source).read_text(encoding='utf8').replace('E867','E869');(R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_SHA256=sha(source),destination=dest,destination_SHA256=sha(dest),changes='scope labels only'))
write('data/metadata/E869_support_build_manifest.json',dict(utc=now(),before_actual_construction=True,adapters=rows,original_sources_unchanged=True));print(json.dumps(dict(adapters=len(rows))))
