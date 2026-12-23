"""Tensor checks over an existing CPU model; no import/load on module import."""
from collections import OrderedDict
import hashlib,json,sys
def canonical(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest()
def root(mapping,reg):
 if type(mapping)not in [dict,OrderedDict] or not 0<len(mapping)<=reg['tensor_count_cap']:raise ValueError('DIRECT_MAPPING_REQUIRED')
 keys=list(mapping)
 if any(type(k)is not str or not 0<len(k)<=reg['key_scalar_cap'] or not k.isascii() or not all(c.isalnum() or c in '._' for c in k) for k in keys):raise ValueError('TECHNICAL_KEY_SCHEMA')
 return sorted(keys)
def scan(mapping,expected,reg,torch,np):
 keys=root(mapping,reg)
 if keys!=sorted(expected):raise ValueError('EXACT_KEY_SET_REQUIRED')
 if sys.byteorder!='little':raise ValueError('LE_PLATFORM_REQUIRED')
 records=[]
 for key in keys:
  tensor=mapping[key]
  if type(tensor)is not torch.Tensor or str(tensor.device)!='cpu' or tensor.dtype is not torch.float32 or not tensor.is_contiguous():raise ValueError('EXACT_CPU_CONTIGUOUS_F32_TENSOR')
  shape=list(tensor.shape)
  if len(shape)>reg['tensor_ndim_cap'] or any(type(d)is not int or not 0<=d<=reg['tensor_dimension_cap'] for d in shape) or shape!=expected[key]:raise ValueError('EXACT_SHAPE_REQUIRED')
  n=tensor.numel()
  if type(n)is not int or not 0<=n<=reg['tensor_numel_cap']:raise ValueError('TENSOR_NUMEL_CAP')
  flat=tensor.detach().reshape(-1)
  for start in range(0,n,reg['finite_chunk_elements']):
   if not bool(torch.isfinite(flat[start:start+reg['finite_chunk_elements']]).all().item()):raise ValueError('FINITE_REQUIRED')
  arr=tensor.detach().numpy()
  if type(arr)is not np.ndarray or arr.dtype.str!='<f4' or not arr.flags.c_contiguous:raise ValueError('EXACT_LE_F32_NUMPY_VIEW')
  raw=memoryview(b'') if n==0 else memoryview(arr).cast('B');h=hashlib.sha256()
  if raw.nbytes!=4*n:raise ValueError('PAYLOAD_BYTES_REQUIRED')
  for start in range(0,raw.nbytes,reg['producer_hash_chunk_bytes']):h.update(raw[start:start+reg['producer_hash_chunk_bytes']])
  records.append(dict(key=key,shape=shape,dtype='torch.float32',device='cpu',numel=n,contiguous=True,finite=True,payload_bytes=raw.nbytes,payload_SHA256=h.hexdigest()))
 if len(records)!=reg['expected_state_keys'] or sum(r['numel'] for r in records)!=reg['expected_total_numel'] or sum(r['payload_bytes'] for r in records)!=reg['expected_tensor_payload_bytes']:raise ValueError('REGISTERED_COUNTS_REQUIRED')
 return records
def evaluate(source,model,reg,torch,np):
 template=model.state_dict();expected={k:list(v.shape) for k,v in template.items()};before=scan(source,expected,reg,torch,np);result=model.load_state_dict(source,strict=True,assign=False)
 if list(result.missing_keys) or list(result.unexpected_keys):raise ValueError('STRICT_EMPTY_INCOMPATIBLE_KEYS_REQUIRED')
 after=scan(model.state_dict(),expected,reg,torch,np);retained=scan(source,expected,reg,torch,np)
 if before!=after or before!=retained:raise ValueError('EXACT_SOURCE_AND_LOADED_TENSOR_PAYLOADS_REQUIRED')
 schema=[{k:r[k] for k in ['key','shape','dtype','numel']} for r in before]
 return dict(positive=True,root_type=type(source).__module__+'.'+type(source).__qualname__,records=before,schema_SHA256=canonical(schema),source_tensor_table_SHA256=canonical(before),loaded_model_table_SHA256=canonical(after),source_after_table_SHA256=canonical(retained),key_count=len(before),total_numel=sum(r['numel'] for r in before),tensor_payload_bytes=sum(r['payload_bytes'] for r in before),missing_keys=[],unexpected_keys=[],source_object_attributes_uninterpreted_and_not_discarded=True,no_forward=True)
