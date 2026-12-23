from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
for p,h in read('data/metadata/E862_preregistration.json')['bindings'].items():assert sha(p)==h,p
rows=[]
for name in ['E859_io.py','run_E859.py','E859_release_gate_contract.py','issue_E859_launch_permit.py','run_E858_final.py','prepare_E858_reading.py','record_E858_reading.py']:
 source='tools/'+name;old='E859' if 'E859'in name else 'E858';dest=source.replace(old,'E862');s=(R/source).read_text(encoding='utf8').replace(old,'E862');(R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),scope_label_only=True))
write('data/metadata/E862_support_build_manifest.json',dict(utc=now(),before_actual_audit=True,adapters=rows,original_sources_unchanged=True));print(json.dumps(dict(adapters=len(rows))))
