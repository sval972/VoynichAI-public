from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
a=read('results/E895/v1/independent_audit.json');assert a['P1']=='PRIMARY_PASS'
assert read('logs/resume_20261019_checkpoint_115.json')['closed_scopes']==199
assert all(not local(p).exists()for p in read('data/metadata/E899_process_partial.json')['original_missing_paths'])and list(local('results/E899/v1/raw').iterdir())==[]
sources=[]
for mode in ['producer','reference']:
 path='results/E893/v1/run/'+mode+'.json';assert sha(path)==a['bindings'][path];v=read(path)['value'];assert v['complete']and len(v['tensors'])==26
 tensors=[]
 for i,t in enumerate(v['tensors'][:8]):
  assert t['recipe']=='PRIMARY'and t['condition']==('RAW'if i<4 else'MASKED')and t['shape']==[3,224,224]and t['bytes']==602112and sha(t['path'])==t['SHA256']
  tensors.append(dict(original_row=i,path=t['path'],bytes=t['bytes'],SHA256=t['SHA256']))
 e=v['image_embeddings'];assert e['shape']==[26,512]and e['bytes']==53248and sha(e['path'])==e['SHA256'];prefix=local(e['path']).read_bytes()[:16384]
 sources.append(dict(role=mode,original_receipt_path=path,original_receipt_SHA256=sha(path),embedding_path=e['path'],embedding_bytes=e['bytes'],embedding_SHA256=e['SHA256'],selected_prefix_bytes=16384,selected_prefix_SHA256=hashlib.sha256(prefix).hexdigest(),tensors=tensors))
r=read('data/metadata/E888_preregistration.json');r893=read('data/metadata/E893_preregistration.json');w=r['weight_source'];assert sha(w['path'])==w['SHA256']
write('data/metadata/E900_source_identities.json',dict(utc=now(),sources=sources,weight_source=w,original_runtime_profile='data/metadata/E888_preregistration.json',original_runtime_profile_SHA256=sha('data/metadata/E888_preregistration.json'),original_recognition_protocol='experiments/E893_FROZEN_KNOWN_SOURCE_RECOGNITION_CONTROL_PROTOCOL.md',expected_model_schema_SHA256=r893['expected_model_schema_SHA256'],expected_model_tensor_table_SHA256=r893['expected_model_tensor_table_SHA256'],producer_order=[7,6,5,4,3,2,1,0],reference_order=[4,0,5,1,6,2,7,3],same_already_exposed_control_sources_not_new_independent_data=True,metadata_and_byte_identity_only_no_embedding_decode_or_model_execution=True,no_native_or_holdout_use=True))
print('E900 source identities bound: two existing role receipts, sixteen primary tensors, two embedding prefixes; no model or feature decode')
