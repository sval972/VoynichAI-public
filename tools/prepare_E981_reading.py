from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E981_io as io
io.guard('OP_E981_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];v={k:a[k]for k in ['P0','P1','prediction_pass','projection','all_owned_children_ended']};v=copy.deepcopy(v)
if v['projection']and v['projection']['zip_directory']:
 directory=v['projection']['zip_directory'];rows=directory.pop('members');directory['human_members']=rows[:32];directory['human_omitted_members']=max(0,len(rows)-32)
 from tools.E981_blob_csv_A import decode_exact_blob as decodeA
 from tools.E981_blob_csv_B import decode_exact_blob as decodeB
 raw=io.local(io.BASE+'/raw/entity.bin').read_bytes();spec=io.read('data/metadata/E981_source_spec.json');pin=dict(blob_SHA1=spec['pinned_blob_SHA1'],bytes=spec['pinned_decoded_bytes']);payload,meta=decodeA(raw,pin);other,metaB=decodeB(raw,pin);assert payload==other and meta==metaB and meta['decoded_SHA256']==directory['decoded_SHA256']
 io.local(io.BASE+'/retained_source').mkdir(exist_ok=False);target=io.BASE+'/retained_source/archive.zip';io.local(target).open('xb').write(payload);assert io.sha(target)==meta['decoded_SHA256']and io.local(target).stat().st_size==spec['pinned_decoded_bytes']
text=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n';assert len(text)<=io.read(io.REG)['projection_scalar_cap'];io.local(io.BASE+'/reading').mkdir(exist_ok=False);p=io.BASE+'/reading/projection.txt';io.local(p).open('xb').write(text.encode('ascii'));io.write(io.BASE+'/reading/intent.json',dict(utc=io.now(),audit_SHA256=io.sha(io.BASE+'/independent_audit.json'),projection_path=p,projection_SHA256=io.sha(p),projection_scalars=len(text),original_once=True,raw_headers_and_private_error_not_displayed=True));print('E981 one safe original metadata projection prepared, not yet read.')
