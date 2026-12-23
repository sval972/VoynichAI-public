import json
from tools.E865_reader import record
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','prediction_exact_declared_weight_bytes','native_process_started','evaluation']};p=None if a['producer_record']is None else a['producer_record']['value']
 if p is not None:v['acquisition']=dict(request_attempts=p['request_attempts'],diagnostic=p['diagnostic'],producer_identity_ready=p['producer_identity_ready'],hops=[{k:h[k] for k in ['index','started_utc','finished_utc','url','status','body','diagnostic','next_URL_SHA256']} for h in p['hops']])
 v['limits']='Only byte acquisition/identity against earlier source metadata; no deserialization, architecture/model construction, prompts/controlpixels/native/holdouts/translation. Native/Python digests share hardware/OS and source-server declaration is not independent signed lineage, safety, terms, pretraining independence or recognition ability. Server-directed signed query values stay in raw local evidence, not this view. Client EOF not strict wire framing. Raw payload local ignored/hash-bound, not Git-clone availability. Old negatives/unknowns unchanged.'
 s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>12000:raise ValueError('E887 summary cap')
 return s
