"""Pure receipt validation, independent of tensor evaluators and no target import."""
import math,hashlib,json,re
from tools.E888_reference import schema
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest()
def verify(value,reg,qualification=False):
 errors=[]
 try:
  s=value['state'];assert type(s)is dict and s['positive']is True and value['diagnostic']is None;shapes=reg['qualification_expected_shapes'] if qualification else schema(reg['expected_architecture']);rows=s['records'];assert type(rows)is list and len(rows)==reg['expected_state_keys'] and [r['key'] for r in rows]==sorted(shapes)
  for r in rows:
   assert set(r)=={'key','shape','dtype','device','numel','contiguous','finite','payload_bytes','payload_SHA256'} and r['shape']==shapes[r['key']] and all(type(x)is int for x in r['shape']);n=math.prod(r['shape']);assert r['dtype']=='torch.float32' and r['device']=='cpu' and r['contiguous']is True and r['finite']is True and type(r['numel'])is int and r['numel']==n and type(r['payload_bytes'])is int and r['payload_bytes']==4*n and type(r['payload_SHA256'])is str and re.fullmatch('[0-9a-f]{64}',r['payload_SHA256'])
  assert type(s['key_count'])is int and s['key_count']==len(rows) and type(s['total_numel'])is int and s['total_numel']==sum(r['numel'] for r in rows)==reg['expected_total_numel'] and type(s['tensor_payload_bytes'])is int and s['tensor_payload_bytes']==4*s['total_numel']==reg['expected_tensor_payload_bytes']
  layout=[{k:r[k] for k in ['key','shape','dtype','numel']} for r in rows];h=digest(rows);assert s['schema_SHA256']==digest(layout) and s['source_tensor_table_SHA256']==s['loaded_model_table_SHA256']==s['source_after_table_SHA256']==h and s['missing_keys']==s['unexpected_keys']==[] and s['root_type']==value['root_type'] and s['root_type']in reg['root_type_allowlist'] and s['no_forward']is True
  w={k:reg['weight_source'][k] for k in ['bytes','SHA256']};assert value['weight_before']==value['weight_after']==w and value['model_eval']is True and value['CPU_only']is True and value['no_forward']is True and value['unsafe_allowlist_or_parameter_adaptation']is False
  histogram=value['module_class_histogram'];assert type(histogram)is dict and histogram and all(type(k)is str and k.isascii() and 0<len(k)<=256 and type(v)is int and v>0 for k,v in histogram.items()) and sum(histogram.values())<=10000 and value['module_class_histogram_SHA256']==digest(histogram) and type(value['model_type'])is str and value['model_type'].isascii() and 0<len(value['model_type'])<=256
 except (AssertionError,KeyError,TypeError,ValueError,AttributeError,OverflowError):errors.append('STRICT_STATE_RECEIPT_OR_SOURCE_LINKAGE_REFUSED')
 return dict(valid=not errors,errors=errors,no_target_import_or_deserialization=True,shared_backend_and_worker_reporting_limits=True)
