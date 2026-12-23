"""Pure production schema and exact feature/permutation checks; no target imports."""
import hashlib,math,struct
from pathlib import Path
REQUIRED=['ordered_canonical_sites','profiles','primary_imports','assets','weight_source','expected_architecture','expected_state_keys','expected_total_numel','expected_tensor_payload_bytes','expected_model_schema_SHA256','expected_model_tensor_table_SHA256','model_name','create_model_kwargs','safe_load_kwargs','strict_load_kwargs','producer_CPU_seed','reference_CPU_seed','allowed_tool_files','tensor_count_cap','key_scalar_cap','tensor_ndim_cap','tensor_dimension_cap','tensor_numel_cap','finite_chunk_elements','producer_hash_chunk_bytes','reference_hash_chunk_bytes','root_type_allowlist']
def profile(v):
 if any(k not in v for k in REQUIRED):raise ValueError('MISSING_PRODUCTION_PROFILE_KEY')
 if v['model_name']!='ViT-B-16' or v['create_model_kwargs']!=dict(pretrained=None,precision='fp32',device='cpu',jit=False) or v['safe_load_kwargs']!=dict(weights_only=True,map_location='cpu',mmap=False)or v['strict_load_kwargs']!=dict(strict=True,assign=False):raise ValueError('FIXED_MODEL_CONTRACT')
 if [v['expected_state_keys'],v['expected_total_numel'],v['expected_tensor_payload_bytes']]!=[302,149620737,598482948]:raise ValueError('FIXED_STATE_TOTALS')
 if not isinstance(v['allowed_tool_files'],dict)or not v['allowed_tool_files']:raise ValueError('EXACT_TOOL_FILES_REQUIRED')
 return True
def plan(v,role,root,qualification=False):
 if role not in ['producer','reference']or v.get('role')!=role or set(v)!= {'role','items'}:raise ValueError('OPAQUE_PLAN_SHAPE')
 items=v['items']
 if not isinstance(items,list)or len(items)!=8:raise ValueError('EXACT_EIGHT_INPUTS')
 seen=set()
 for i,x in enumerate(items):
  if set(x)!={'slot','path','bytes','SHA256'}or type(x['slot'])is not int or x['slot']!=i or x['bytes']!=602112 or type(x['bytes'])is not int:raise ValueError('INPUT_METADATA')
  p=Path(root,x['path']).resolve();allowed=Path(root,'results/E900/v1/qualification'if qualification else'results/E900/v1/anonymous_inputs/'+role).resolve()
  if not p.is_relative_to(allowed)or x['path']in seen:raise ValueError('OPAQUE_INPUT_PATH')
  seen.add(x['path']);h=x['SHA256']
  if type(h)is not str or len(h)!=64 or any(c not in '0123456789abcdef'for c in h):raise ValueError('INPUT_DIGEST')
 return True
def values(raw,rows=8):
 if len(raw)!=rows*512*4:raise ValueError('FEATURE_BYTE_COUNT')
 out=list(struct.unpack('<'+str(rows*512)+'f',raw))
 if any(not math.isfinite(x)for x in out):raise ValueError('FINITE_FEATURES')
 for i in range(rows):
  if not 0<math.hypot(*out[i*512:(i+1)*512])<math.inf:raise ValueError('NONZERO_FEATURES')
 return out
def restore(raw,order):
 if len(order)!=8 or any(type(v)is not int for v in order)or sorted(order)!=list(range(8)):raise ValueError('EXACT_PERMUTATION')
 values(raw);out=[None]*8
 for slot,original in enumerate(order):out[original]=raw[slot*2048:(slot+1)*2048]
 return b''.join(out)
def compare(raw,baseline,order):
 canon=restore(raw,order);a=values(canon);b=values(baseline)
 rows=[canon[i*2048:(i+1)*2048]==baseline[i*2048:(i+1)*2048]for i in range(8)]
 return dict(valid=True,canonical_SHA256=hashlib.sha256(canon).hexdigest(),baseline_SHA256=hashlib.sha256(baseline).hexdigest(),row_bit_identities=rows,all_bitwise_identical=all(rows),diagnostic_F64_maxabs=max(abs(x-y)for x,y in zip(a,b)),numeric_tolerance_cannot_rescue_bit_mismatch=True)
