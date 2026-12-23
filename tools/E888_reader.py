import json,re
from tools.E865_reader import record
def label(value):return value if type(value)is str and len(value)<=256 and re.fullmatch('[A-Za-z0-9_.]+',value) else 'UNKNOWN_OMITTED'
def diagnostic(value):
 if value is None:return None
 return dict(type=label(value.get('type')),stage=value.get('stage') if type(value.get('stage'))is str and len(value['stage'])<=128 and re.fullmatch('[A-Za-z0-9_:]+',value['stage']) else 'UNKNOWN_OMITTED',code=label(value.get('code')),raw_message_omitted=True)
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','prediction_restricted_load_and_strict_state_agree']};e=a['evaluation'];v['gates']=None if e is None else e['gates'];v['fresh_weight_identity']=None if e is None else e['fresh_weight_identity'];v['workers']=[]
 for name in ['producer','reference']:
  receipt=a[name+'_record']
  if receipt is None:continue
  p=receipt['value'];s=p['state'];adapter=p['adapter'];state=None if s is None else {**{k:s[k] for k in ['positive','key_count','total_numel','tensor_payload_bytes','schema_SHA256','source_tensor_table_SHA256','loaded_model_table_SHA256','source_after_table_SHA256','source_object_attributes_uninterpreted_and_not_discarded','no_forward']},'missing_key_count':len(s['missing_keys']),'unexpected_key_count':len(s['unexpected_keys'])};v['workers'].append(dict(role=name,diagnostic=diagnostic(p['diagnostic']),root_type=label(p['root_type']),model_type=label(p['model_type']),model_eval=p['model_eval'],CPU_only=p['CPU_only'],no_forward=p['no_forward'],module_class_histogram_SHA256=p['module_class_histogram_SHA256'],module_class_count=None if p['module_class_histogram']is None else len(p['module_class_histogram']),state=state,adapter_calls=len(adapter['events']),adapter_restored=adapter['restored_is_original'],adapter_refused=adapter['refused_calls'],audit_denials=len(p['denied_audit_attempts']),process_observations=len(p['process_observations']),metadata_rows=len(p['distribution_metadata']),primary_import_rows=len(p['primary_imports']),selected_module_rows=sum(r['kind']=='SELECTED_SITE_FILE' for r in p['loaded_module_files']),source_cache_pyc_count=p['source_cache_pyc_count']))
 if e is not None:v['independent_checks']=[dict(state_valid=c['state']['valid'],state_errors=c['state']['errors'],software_valid=c['software']['valid'],software_gates=c['software']['gates'],adapter_valid=c['adapter']['valid'],adapter_errors=c['adapter']['errors']) for c in e['worker_checks']]
 v['limits']='Two independently written tensor/schema checks and fresh processes over the same fixed PyTorch/OpenCLIP/NumPy/OS backend, not independent deserializer/model implementations or security attestation. Direct mapping entries checked; source-object attributes are retained unchanged and not interpreted by these checks. Exact state fit does not validate all serialized metadata, activations, numerical inference, recognition, control/domain transfer or translation. No forward/prompts/controlimages/native/holdouts. Software paths, parameter names/values, source/code/frames/URL-path-query/header contents omitted. E887viewdeviation/alloldnegatives/15P0partials preserved.'
 s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>12000:raise ValueError('E888 derived state summary cap')
 return s
