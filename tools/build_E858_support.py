from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,read,now
for p,h in read('data/metadata/E858_preregistration.json')['bindings'].items():assert sha(p)==h,p
rows=[]
for name in ['issue_E856_launch_permit.py','run_E856_final.py','prepare_E856_reading.py','record_E856_reading.py']:
 source='tools/'+name;dest=source.replace('E856','E858');s=(R/source).read_text(encoding='utf8').replace('E856','E858');(R/dest).open('xb').write((s.rstrip()+'\n').encode());rows.append(dict(source=source,source_sha256=sha(source),destination=dest,destination_sha256=sha(dest),scope_label_only=True))
write('data/metadata/E858_support_build_manifest.json',dict(utc=now(),before_actual_ZIP_parse=True,adapters=rows,original_sources_unchanged=True));print(json.dumps(dict(adapters=len(rows))))
