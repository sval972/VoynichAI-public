import json
from tools.E865_reader import record

def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','producer_reference_agree','prediction_all_integrities','prediction_all_identities','prediction_nonnull_requires_dist_literal_match']};v['archives']=[]
 for row in a['projection']:
  v['archives'].append(None if row is None else {k:x for k,x in row.items() if k not in ['members','RECORD_entries','layout']})
 v['limits']='Archive integrity/embedded headers only, normalized parser values with exact raw archive and member hashes retained; separate release-vs-embedded witnesses/presence-null preserved. No license/code/description semantic body review, marker/specifier resolution, extraction/installation/target import/weights/model/native. Shared zlib/CRC/SHA/CSV/email/Python primitives limit independence. E865negative/E866separateedition/E861limits/E856design/E855absences/E847flags unchanged; no language/key/translation.';s=json.dumps(v,indent=2,ensure_ascii=True,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>48000:raise ValueError('six archive metadata summary cap')
 return s
