import json,hashlib
from tools.E865_reader import record

def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','producer_reference_agree','prediction_exact_overlay']};p=a['projection'];f=a['verified_filesystem']
 if p is None:v['overlay']=None;v['source_refusal_reason']=None if not a['original_records'] else a['original_records'][0].get('reason')
 else:v['overlay']=dict(archive_totals=p['archive_totals'],file_count=p['file_count'],payload_bytes=p['payload_bytes'],canonical_file_inventory_SHA256=hashlib.sha256(json.dumps(p['files'],ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')).hexdigest(),independent_destination_all_exact=f is not None and f['all_exact'],root=a['original_records'][0]['overlay_root'],site=a['original_records'][0]['overlay_site'])
 v['limits']='File overlay materialization only; no pip/resolver/setup/entrypoint/target-package execution, existing environments unchanged. Exact archive/member/destination byte agreement and bounded path checks are not publisher/security/ABI/import/model/native proof. Source directories/attributes not restored, source records retained. Shared zlib/CRC/SHA/Python/OS/storage limit independence. E868metadata-only closure/E867original capstop/E865negative/E866separateedition/E861limits/E856design/E855absences/E847flags retained. No weights/model/images/native/language/key/translation.';s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>8000:raise ValueError('overlay metadata summary cap')
 return s
