from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
io.guard('OP_E919_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['analysis']is None
p=io.read(io.BASE+'/independent_pre_view_audit.json');assert not p['ready']
text=json.dumps(dict(P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],source=p['source'],all_owned_children_ended=a['all_owned_children_ended'],
 no_page_view_authorized=True,no_failure_cause_or_work_absence_inference=True),ensure_ascii=True,indent=2)+'\n'
assert len(text)<=2000;io.local(io.BASE+'/outcome_reading').mkdir(exist_ok=False)
with io.local(io.BASE+'/outcome_reading/projection.txt').open('xb')as f:f.write(text.encode('ascii'))
io.write(io.BASE+'/outcome_reading/intent.json',dict(utc=io.now(),projection_SHA256=io.sha(io.BASE+'/outcome_reading/projection.txt'),projection_scalars=len(text),original_once=True,
 final_SHA256=io.sha(io.BASE+'/independent_audit.json'),no_private_error_header_or_body=True))
print('E919 original bounded non-view outcome projection prepared, not yet read.')
