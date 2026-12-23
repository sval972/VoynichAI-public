import json
from tools import E861_io as io

def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','numeric_checks','numeric_diagnostic']};records=a['original_records'];v['producer_diagnostic']=records[0]['diagnostic'] if records else 'MISSING';p=records[0]['value'] if records and records[0]['ready'] else None
 if p is not None:v['runtime']={k:p[k] for k in ['versions','origins','network_attempts','selected_payload_module_matches','actual_sys_path']};v['loaded_module_file_records']=len(p['loaded_module_files'])
 v['installed_identity_limits']=a.get('installed_identity_limits');v['limits']='Selected synthetic CPU operations only, no OpenCLIP/model/weights/native data. Installed-byte snapshots include 30 known NumPy/Pillow RECORD discrepancies and missing torchvision declarations; originals preserved/causeUNKNOWN/not publisher integrity or safety proof. Older completed Torch/torchvision snapshots linked, not fresh global replay. Transitive/OS/DLL attestation incomplete; no full dependency or biological ability claim.'
 s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>12000:raise ValueError('CPU summary cap')
 return s

def record(base,path):
 v=io.read(path);assert set(v)=={'status','note'} and v['status']in ['COMPLETE','PARTIAL','TRUNCATED'] and type(v['note'])is str and 0<len(v['note'])<=3000;io.write(base+'/return.json',dict(utc=io.now(),intent_sha256=io.sha(base+'/intent.json'),input_sha256=io.sha(path),**v))
