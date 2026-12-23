"""Analytic state schema plus independently implemented tensor-byte checks."""
from collections import OrderedDict
from hashlib import sha256
import json,sys,math
def digest(v):return sha256(json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')).hexdigest()
def schema(architecture):
 v=architecture['vision_cfg'];t=architecture['text_cfg'];vw=v['width'];tw=t['width'];embedding=architecture['embed_dim'];patch=v['patch_size'];image=v['image_size']
 if any(type(x)is not int or x<=0 for x in [vw,tw,embedding,patch,image,v['layers'],t['layers'],t['vocab_size'],t['context_length'],t['heads']]) or image%patch:raise ValueError('EXACT_POSITIVE_ARCHITECTURE_INTS_REQUIRED')
 shapes={'visual.conv1.weight':[vw,3,patch,patch],'visual.class_embedding':[vw],'visual.positional_embedding':[(image//patch)**2+1,vw],'visual.ln_pre.weight':[vw],'visual.ln_pre.bias':[vw],'visual.ln_post.weight':[vw],'visual.ln_post.bias':[vw],'visual.proj':[vw,embedding],'token_embedding.weight':[t['vocab_size'],tw],'positional_embedding':[t['context_length'],tw],'ln_final.weight':[tw],'ln_final.bias':[tw],'text_projection':[tw,embedding],'logit_scale':[]}
 for prefix,width,layers in [('visual.transformer.resblocks.',vw,v['layers']),('transformer.resblocks.',tw,t['layers'])]:
  for index in range(layers):
   base=prefix+str(index)+'.'
   for norm in ['ln_1','ln_2']:
    for kind in ['weight','bias']:shapes[base+norm+'.'+kind]=[width]
   shapes.update({base+'attn.in_proj_weight':[3*width,width],base+'attn.in_proj_bias':[3*width],base+'attn.out_proj.weight':[width,width],base+'attn.out_proj.bias':[width],base+'mlp.c_fc.weight':[4*width,width],base+'mlp.c_fc.bias':[4*width],base+'mlp.c_proj.weight':[width,4*width],base+'mlp.c_proj.bias':[width]})
 return shapes
def inspect(mapping,shapes,reg,torch):
 if type(mapping)not in (dict,OrderedDict) or len(mapping)!=len(shapes) or not 0<len(mapping)<=reg['tensor_count_cap']:raise ValueError('DIRECT_EXACT_MAPPING_REQUIRED')
 if set(mapping)!=set(shapes):raise ValueError('ANALYTIC_KEYS_REQUIRED')
 if sys.byteorder!='little':raise ValueError('LE_PLATFORM_REQUIRED')
 rows=[]
 for name in sorted(shapes):
  if type(name)is not str or not name.isascii() or not 1<=len(name)<=reg['key_scalar_cap'] or any(not(c.isalnum() or c in '._') for c in name):raise ValueError('TECHNICAL_KEYS_REQUIRED')
  value=mapping[name];shape=shapes[name]
  if type(value)is not torch.Tensor or value.device.type!='cpu' or value.dtype!=torch.float32 or not value.is_contiguous() or list(value.shape)!=shape:raise ValueError('ANALYTIC_CPU_F32_SHAPE_REQUIRED')
  if len(shape)>reg['tensor_ndim_cap'] or any(type(d)is not int or d<0 or d>reg['tensor_dimension_cap'] for d in shape):raise ValueError('DIMENSION_CAP')
  count=math.prod(shape)
  if count<0 or count>reg['tensor_numel_cap'] or count!=value.numel():raise ValueError('ELEMENT_COUNT_REQUIRED')
  flat=value.detach().reshape(count)
  for stop in range(count,0,-reg['finite_chunk_elements']):
   if torch.isfinite(flat[max(0,stop-reg['finite_chunk_elements']):stop]).all().item()is not True:raise ValueError('FINITE_REQUIRED')
  octets=flat.view(torch.uint8).numpy();raw=memoryview(octets);h=sha256();total=0
  for start in range(0,len(raw),reg['reference_hash_chunk_bytes']):
   part=raw[start:start+reg['reference_hash_chunk_bytes']];h.update(part);total+=len(part)
  if total!=count*4:raise ValueError('BYTE_COUNT_REQUIRED')
  rows.append(dict(key=name,shape=shape,dtype='torch.float32',device='cpu',numel=count,contiguous=True,finite=True,payload_bytes=total,payload_SHA256=h.hexdigest()))
 if len(rows)!=reg['expected_state_keys'] or sum(x['numel'] for x in rows)!=reg['expected_total_numel'] or sum(x['payload_bytes'] for x in rows)!=reg['expected_tensor_payload_bytes']:raise ValueError('ANALYTIC_REGISTERED_TOTALS_REQUIRED')
 return rows
def evaluate(source,model,reg,torch,np,expected=None):
 shapes=schema(reg['expected_architecture']) if expected is None else expected
 template=model.state_dict()
 if set(template)!=set(shapes) or any(list(template[k].shape)!=shapes[k] or template[k].dtype!=torch.float32 or template[k].device.type!='cpu' for k in shapes):raise ValueError('FRESH_CONSTRUCTOR_ANALYTIC_SCHEMA_REQUIRED')
 before=inspect(source,shapes,reg,torch);result=model.load_state_dict(source,assign=False,strict=True)
 if result.missing_keys!=[] or result.unexpected_keys!=[]:raise ValueError('EXACT_STRICT_LOAD_REQUIRED')
 loaded=inspect(model.state_dict(),shapes,reg,torch);retained=inspect(source,shapes,reg,torch)
 if loaded!=before or retained!=before:raise ValueError('UNCHANGED_EXACT_TENSOR_BYTES_REQUIRED')
 layout=[dict(key=x['key'],shape=x['shape'],dtype=x['dtype'],numel=x['numel']) for x in before]
 return dict(positive=True,root_type=type(source).__module__+'.'+type(source).__qualname__,records=before,schema_SHA256=digest(layout),source_tensor_table_SHA256=digest(before),loaded_model_table_SHA256=digest(loaded),source_after_table_SHA256=digest(retained),key_count=len(before),total_numel=sum(x['numel'] for x in before),tensor_payload_bytes=sum(x['payload_bytes'] for x in before),missing_keys=[],unexpected_keys=[],source_object_attributes_uninterpreted_and_not_discarded=True,no_forward=True)
