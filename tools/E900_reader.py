import json
def text(a):
 v=a['evaluation'];rows=[]
 for r in v['role_checks']:
  rows.append(dict(role=r['role'],valid=r['valid'],gates=r['gates'],state_valid=r['state_valid'],adapter_valid=r['adapter_valid'],software=r['software'],diagnostic=r['diagnostic'],checker_refusal_type=r['checker_refusal_type'],bit_check=r['comparison']))
 s=json.dumps(dict(scope='E900',P0=a['P0'],P1=a['P1'],technical_ready=v['technical_ready'],prediction_all16_vectors_bitwise_identical=v['prediction_all16_vectors_bitwise_identical'],roles=rows,all_owned_children_ended=v['all_owned_children_ended'],original_missing_receipt_count=len(v['original_missing_paths']),limits='Same exposed source tensors, same weights/backend/OS. Instrument-order check only; no new species/caption/native/language/key/translation evidence. No numerical-tolerance rescue.'),ensure_ascii=True,sort_keys=True,indent=2)+'\n'
 if len(s)>16000:raise ValueError('single projection cap; no shortened replacement')
 return s
