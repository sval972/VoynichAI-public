from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
rows=[]
for name in ['E878_io.py','E878_worker.py','run_E878.py','issue_E878_launch_permit.py','run_E878_final.py','prepare_E878_reading.py','record_E878_reading.py']:
 src='tools/'+name;dst=src.replace('E878','E879');s=(R/src).read_text(encoding='utf8').replace('E878','E879')
 if name=='E878_io.py':s=s[:s.index('def data(reg):')]+'def data(reg):return reg\n'
 if name=='E878_worker.py':s=s.replace('import analyze','import snapshot as analyze').replace('value=analyze(**data)','value=analyze(data,io.R)').replace("value['selected_rows']+=1","value['rows'][0]['bytes']+=1").replace('no_target_imports_or_referenced_payload_reads','no_target_imports_model_images_native')
 if name=='run_E878.py':s=s.replace('referenced_payload_body_reads_target_imports_model_native','target_imports_model_native')
 ast.parse(s);(R/dst).open('x',encoding='utf8').write(s);rows.append(dict(source=src,source_SHA256=sha(src),destination=dst,destination_SHA256=sha(dst),change='Scope rename; IO passes frozen snapshot contract, worker dispatches snapshot(data,project), conceptual no-payload-read claim removed for authorized current software copy.'))
write('data/metadata/E879_support_manifest.json',dict(utc=now(),adapters=rows,before_qualification_or_actual_source_reads=True));print(json.dumps(dict(created=len(rows))))
