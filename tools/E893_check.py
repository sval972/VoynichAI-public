"""Pure independent provenance/content checks; no target library imports."""
import math,hashlib,struct,json
from tools import E893_io as io
from tools.E888_reference import schema
from tools.E893_scores import matrix,cosine,decisions,maxabs,row_order
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest()
def state_check(v,reg,synthetic=False):
 try:
  s=v['state_check_before_inference'];assert s['positive']is True;shapes=reg['qualification_expected_shapes']if synthetic else schema(reg['expected_architecture']);rows=s['records'];assert [r['key']for r in rows]==sorted(shapes) and len(rows)==reg['expected_state_keys']
  for r in rows:
   assert r['shape']==shapes[r['key']] and r['numel']==math.prod(r['shape']) and r['dtype']=='torch.float32' and r['device']=='cpu' and r['contiguous']is r['finite']is True and r['payload_bytes']==4*r['numel'] and type(r['payload_SHA256'])is str and len(r['payload_SHA256'])==64 and all(c in '0123456789abcdef'for c in r['payload_SHA256'])
  total=sum(r['numel']for r in rows);layout=[{k:r[k]for k in ['key','shape','dtype','numel']}for r in rows];assert s['key_count']==len(rows) and s['total_numel']==total==reg['expected_total_numel'] and s['tensor_payload_bytes']==4*total==reg['expected_tensor_payload_bytes'];assert s['source_tensor_table_SHA256']==s['loaded_model_table_SHA256']==s['source_after_table_SHA256']==digest(rows)==reg['expected_model_tensor_table_SHA256'] and s['schema_SHA256']==digest(layout)==reg['expected_model_schema_SHA256'] and s['missing_keys']==s['unexpected_keys']==[] and s['root_type']in reg['root_type_allowlist'] and s['no_forward']is True
  expected={k:reg['weight_source'][k]for k in ['bytes','SHA256']};assert v['weight_before']==v['weight_after']==expected and v['model_eval']is True and v['CPU_only']is True and v['original_config_defaults_no_activation_override']is True
 except (KeyError,TypeError,ValueError,AssertionError,AttributeError):return dict(valid=False,preinference_only=True)
 return dict(valid=True,preinference_only=True,table_SHA256=digest(rows),schema_SHA256=digest(layout))
def raw_file(record,root,shape,finite=False):
 path=io.local(record['path']);base=io.local(root);assert path.is_relative_to(base) and path.parent==base and record['shape']==shape and record['dtype']=='LE_F32' and record['finite_checked']is True;expected=math.prod(shape)*4;assert record['bytes']==expected and path.stat().st_size==expected;raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==record['SHA256']
 if finite:assert all(math.isfinite(v[0])for v in struct.iter_unpack('<f',raw))
 return raw
def worker(v,reg,out,mode,synthetic=False):
 result=dict(valid=False,state=state_check(v,reg,synthetic),F64=None,F32=None,image_values=None,text_values=None,diagnostic='COMPLETE_CONTROL_RECEIPT_REFUSED')
 try:
  assert result['state']['valid'] and v['complete']is True and v['diagnostic']is None and v['progress']==dict(source_controls_complete=True,text_embeddings_complete=True,image_forward_rows=26) and v['no_native_or_holdouts']is True and v['inference_mode_used']is True and v['encode_normalizeFalse_then_explicit_L2']is True and v['CPU_threads']==v['CPU_interop_threads']==1 and v['model_class']=='open_clip.model.CLIP';expected_font={k:reg['font_source'][k]for k in ['bytes','SHA256']};assert v['font_before']==v['font_after']==expected_font and v['secondary_recipe']==reg['expected_secondary_recipe'];root=out+'/'+mode+'_artifacts';labels=row_order(reg['design']['plate_order']);assert v['source_identities']==[{k:s[k]for k in ['path','bytes','SHA256']}for s in reg['sources']]
  controls=v['controls'];assert len(controls)==13
  for r,label in zip(controls,labels[:13]):
   assert r['condition']==label['condition'] and r['plate']==label['plate'] and r['pixels']==reg['canvas'] and r['mode']=='RGB' and len(r['pixel_SHA256'])==64;filename=r['condition']+'_'+('NONE'if r['plate']is None else str(r['plate']))+'.png';assert r['PNG_path']==root+'/'+filename and io.local(r['PNG_path']).stat().st_size==r['PNG_bytes']<=reg['source_byte_cap'] and io.sha(r['PNG_path'])==r['PNG_SHA256']
  assert len(v['tensors'])==26
  for index,(r,label)in enumerate(zip(v['tensors'],labels)):
   assert {k:r[k]for k in label}==label and r['path']==root+'/tensor_'+str(index).zfill(2)+'.f32';raw_file(r,root,reg['qualification_tensor_shape']if synthetic else[3,224,224],finite=True)
   if label['recipe']=='PRIMARY':assert r['preprocessor']['fit']==[131,224,46,0,47,0]
   else:assert r['preprocessor']['resize']==[224,383] and r['preprocessor']['crop']==[0,80]
  tokens=v['tokenizer'];assert tokens['shape']==[4,77] and tokens['dtype']=='torch.int64' and tokens['device']=='cpu' and tokens['independent_BPE_agrees']is tokens['no_truncation']is tokens['original_prompts_unchanged']is True;ids=tokens['IDs'];expected=reg['qualification_token_IDs']if synthetic else io.expected_tokens(reg);assert ids==expected and all(len(row)==77 for row in ids);assert hashlib.sha256(struct.pack('<308q',*[x for row in ids for x in row])).hexdigest()==tokens['SHA256'];lengths=[]
  for row in ids:
   assert row[0]==reg['tokenizer_BOS'] and row.count(reg['tokenizer_EOS'])==1;end=row.index(reg['tokenizer_EOS']);assert 0<end<76 and all(x==0 for x in row[end+1:]);lengths.append(end+1)
  assert lengths==tokens['nonpadding_lengths'];dim=reg['qualification_embedding_dimension']if synthetic else 512;a=matrix(raw_file(v['image_embeddings'],root,[26,dim]),26,dim);b=matrix(raw_file(v['text_embeddings'],root,[4,dim]),4,dim);f64=cosine(a,b);f32=v['F32_scores'];error=maxabs(f64,f32);assert error<=reg['cosine_tolerance'];d64=decisions(f64,reg['design']['plate_order'],reg['primary_margin']);d32=decisions(f32,reg['design']['plate_order'],reg['primary_margin']);result.update(valid=True,diagnostic=None,F64=d64,F32=d32,image_values=a,text_values=b,F32_F64_maxabs=error,controls_signature=[{k:r[k]for k in ['condition','plate','pixels','mode','pixel_SHA256']}for r in controls],tensor_signature=[{k:r[k]for k in ['recipe','condition','plate','shape','bytes','SHA256','dtype','finite_checked','preprocessor']}for r in v['tensors']],token_signature={k:tokens[k]for k in ['shape','dtype','device','SHA256','nonpadding_lengths']},primary_pass=d64['primary_pass']and d32['primary_pass'])
 except (OSError,KeyError,TypeError,ValueError,AssertionError,AttributeError,struct.error):pass
 return result
