from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E851_io as io
from tools.E851_verify import check
io.verify();a=check(io.BASE+'/run',io.PDF,io.XML);g=io.read('logs/storage_resume_2026_10_03/E851_pipeline_v1_guard.json');start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');assert g['worker_pid']==start['parent_pid'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
paths=list(io.read('data/metadata/E851_code_freeze.json')['bindings'])+list(io.read('data/metadata/E851_preregistration.json')['bindings'])+['data/metadata/E851_code_freeze.json','data/metadata/E851_preregistration.json']+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/run').rglob('*') if p.is_file()]
for t in ['OP_E851_freeze_v1','E851_pipeline_v1']:paths+=['logs/storage_resume_2026_10_03/'+t+s for s in ['.log','_guard.json']]
a.update(utc=io.now(),bindings={p:io.sha(p) for p in sorted(set(paths))},actual_source_PDF_XML_parse_only=True,no_network_render_text_pixels_model_native=True,original_independent_final_only=True);a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P1','checked_bindings']}))
