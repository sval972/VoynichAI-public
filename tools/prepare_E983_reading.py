from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E983_io as io
io.guard('OP_E983_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];p=a['projection'];d=p['document']if p else None
view=None if d is None else {k:d[k]for k in ['reported_blob_SHA1','decoded_bytes','decoded_SHA256','Git_blob_ID_verified','document_scalars','raw_line_endings','static_window']}
v=dict(scope='E983',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],document_frame_and_fixed_tail=view,source_executed=False,all_source_text_quarantined_no_native_or_control_admission=True)
text=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n';assert len(text)<=io.read(io.REG)['projection_scalar_cap']==8192
io.local(io.BASE+'/reading').mkdir(exist_ok=False);file=io.BASE+'/reading/projection.txt';io.local(file).open('xb').write(text.encode('ascii'))
io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/independent_audit.json'),projection_path=file,projection_SHA256=io.sha(file),projection_scalars=len(text),original_once=True,raw_headers_and_private_error_not_displayed=True,only_last4096_source_scalars_human_admitted=True,source_prefix_human_CLOSED=True))
print('E983 fixed-tail static source projection prepared once; no source execution or path follow.')
