from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E908_io as io
from tools.E908_verify import check
io.permit();g=io.guard('OP_E908_pipeline_v1')
a=check(io.BASE+'/run',io.PDF,io.XML)
start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json')
assert g['worker_pid']==start['parent_pid']and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc']
f=io.read(io.FREEZE);reg=io.read(io.REG)
paths=set(f['bindings'])|set(reg['bindings'])|{io.FREEZE,io.REG}
paths.update(p.relative_to(R).as_posix()for p in io.local(io.BASE+'/run').rglob('*')if p.is_file())
paths.update('logs/storage_resume_2026_10_03/'+t+s for t in ['OP_E908_freeze_v1','OP_E908_launch_gate_v1','OP_E908_pipeline_v1']for s in ['.log','_guard.json'])
p=a['PDF'];x=a['XML'];native=a['reference_PDF'];rr=a['parser_records']
pred=dict(PDF_count1096=p['page_count']==1096 if p is not None else None,
 XML_records1096=x['page_records']==1096 if x is not None else None,
 PDF_geometry_agreement=a['PDF_metadata_agree']if p is not None and native is not None else None,
 full_XML_projection_agreement=a['XML_metadata_agree']if all(rr.get(k,{}).get('value')is not None for k in ['XML_ET','XML_DOM'])else None)
a.update(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},predictions=pred,
 prediction_pass=all(pred.values())if all(v is not None for v in pred.values())else None,
 actual_source_PDF_XML_metadata_parse_only=True,no_network_render_text_pixels_model_native=True,
 original_independent_final_only=True,prior_raw_sources_hash_bound_not_new_payload_or_clone_promise=True)
io.write(io.BASE+'/independent_audit.json',a)
print('E908 original independent metadata final retained; no source metadata values displayed.')
