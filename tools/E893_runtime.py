import hashlib,struct,pickle
from pathlib import Path
from tools import E893_io as io
from tools.E888_session import begin,imports,stage,finish
from tools.E893_scores import payload,row_order
def execute(mode,reg,inventory,prefix,out):
 weight=reg['weight_source'];reads=[weight['path'],reg['font_source']['path']]+[s['path']for s in reg['sources']];ctx=begin(reg,inventory,prefix,out,reads);artifact=out+'/'+mode+'_artifacts';result=dict(complete=False,diagnostic=None,state_check_before_inference=None,weight_before=None,weight_after=None,font_before=None,font_after=None,controls=None,tensors=[],tokenizer=None,image_embeddings=None,text_embeddings=None,F32_scores=None,progress=dict(source_controls_complete=False,text_embeddings_complete=False,image_forward_rows=0),CPU_only=True,registered_control_inference_requested=True,no_native_or_holdouts=True);model=None;source=None
 try:
  with ctx['adapter']:
   modules=imports(ctx);torch=modules['torch'];np=modules['numpy'];torch.manual_seed(reg['producer_CPU_seed']if mode=='producer'else reg['reference_CPU_seed']);stage(ctx,'MODEL_CONSTRUCTION');assert reg['create_model_kwargs']==dict(pretrained=None,precision='fp32',device='cpu',jit=False);model=modules['open_clip'].create_model('ViT-B-16',pretrained=None,precision='fp32',device='cpu',jit=False);model.eval();assert model.training is False and torch.get_num_threads()==torch.get_num_interop_threads()==1
   stage(ctx,'WEIGHT_PREHASH');result['weight_before']=io.identity(io.local(weight['path']),weight['source_byte_cap']);assert result['weight_before']=={k:weight[k]for k in ['bytes','SHA256']};stage(ctx,'RESTRICTED_LOAD');source=torch.load(str(io.local(weight['path'])),weights_only=True,map_location='cpu',mmap=False)
   if mode=='producer':from tools.E888_producer import evaluate,scan;from tools.E893_preprocess import produce as primary,secondary_producer
   else:from tools.E888_reference import evaluate;from tools.E893_preprocess import reference as primary
   stage(ctx,'STRICT_PREINFERENCE_STATE');state=evaluate(source,model,reg,torch,np);assert state['schema_SHA256']==reg['expected_model_schema_SHA256'] and state['source_tensor_table_SHA256']==state['loaded_model_table_SHA256']==reg['expected_model_tensor_table_SHA256'];result['state_check_before_inference']=state;source=None
   stage(ctx,'SOURCE_CONTROLS');from PIL import Image,ImageFont,ImageDraw
   from tools.E893_controls import build
   io.local(artifact).mkdir();result['font_before']=io.identity(io.local(reg['font_source']['path']));images,controls,identities=build(mode,reg,Image,ImageFont,ImageDraw,artifact);result['controls']=controls;result['source_identities']=identities;result['progress']['source_controls_complete']=True
   stage(ctx,'TRANSFORM_RECIPE');from open_clip.transform import image_transform
   if mode=='producer':from tools.E892_producer import recipe
   else:from tools.E892_reference import recipe
   secondary=image_transform(224,is_train=False,mean=reg['primary_mean'],std=reg['primary_std']);result['secondary_recipe']=recipe(secondary);assert result['secondary_recipe']==reg['expected_secondary_recipe']
   stage(ctx,'EXACT_PROMPT_TOKENIZATION');strings=[v['candidate_prompt']for v in reg['design']['items']];tokens=modules['open_clip'].get_tokenizer('ViT-B-16')(strings);ids=tokens.tolist();assert list(tokens.shape)==[4,77] and str(tokens.dtype)=='torch.int64' and str(tokens.device)=='cpu' and ids==io.expected_tokens(reg);lengths=[]
   for row in ids:
    assert row[0]==49406 and row.count(49407)==1;end=row.index(49407);assert 0<end<76 and all(x==0 for x in row[end+1:]);lengths.append(end+1)
   token_raw=struct.pack('<308q',*[x for row in ids for x in row]);result['tokenizer']=dict(IDs=ids,shape=[4,77],dtype='torch.int64',device='cpu',SHA256=hashlib.sha256(token_raw).hexdigest(),nonpadding_lengths=lengths,independent_BPE_agrees=True,no_truncation=True,original_prompts_unchanged=True)
   with torch.inference_mode():
    stage(ctx,'TEXT_FORWARD');text=model.encode_text(tokens,normalize=False);assert list(text.shape)==[4,512] and text.dtype==torch.float32 and str(text.device)=='cpu' and bool(torch.isfinite(text).all()) and bool((text.norm(dim=-1)>0).all()) and bool(torch.isfinite(text.norm(dim=-1)).all());text=text.contiguous();traw=text.numpy().astype('<f4').tobytes();tpath=artifact+'/text_embeddings.f32';io.local(tpath).open('xb').write(traw);result['text_embeddings']=dict(path=tpath,**payload(traw,[4,512]));result['progress']['text_embeddings_complete']=True;embeddings=[]
    for index,label in enumerate(row_order(reg['design']['plate_order'])):
     image=images[index%13];stage(ctx,'TENSOR_'+str(index))
     if label['recipe']=='PRIMARY':tensor,meta=primary(image,reg,Image,np,torch)
     else:
      if mode=='producer':manual,meta=secondary_producer(image,reg,Image,np,torch)
      else:
       from tools.E893_preprocess import secondary_manual
       manual,meta=secondary_manual(image,reg,Image,torch)
      tensor=secondary(image).contiguous();assert float((tensor-manual).abs().max())<=reg['cosine_tolerance']
     assert list(tensor.shape)==[3,224,224] and tensor.dtype==torch.float32 and str(tensor.device)=='cpu' and tensor.is_contiguous() and bool(torch.isfinite(tensor).all());raw=tensor.numpy().astype('<f4').tobytes();path=artifact+'/tensor_'+str(index).zfill(2)+'.f32';io.local(path).open('xb').write(raw);result['tensors'].append(dict(**label,path=path,**payload(raw,[3,224,224]),preprocessor=meta));stage(ctx,'IMAGE_FORWARD_'+str(index));embedding=model.encode_image(tensor.unsqueeze(0),normalize=False);assert list(embedding.shape)==[1,512] and embedding.dtype==torch.float32 and str(embedding.device)=='cpu' and bool(torch.isfinite(embedding).all()) and bool((embedding.norm(dim=-1)>0).all()) and bool(torch.isfinite(embedding.norm(dim=-1)).all());embeddings.append(embedding[0]);result['progress']['image_forward_rows']=len(embeddings)
    image_values=torch.stack(embeddings).contiguous();iraw=image_values.numpy().astype('<f4').tobytes();ipath=artifact+'/image_embeddings.f32';io.local(ipath).open('xb').write(iraw);result['image_embeddings']=dict(path=ipath,**payload(iraw,[26,512]));scores=(image_values/image_values.norm(dim=-1,keepdim=True))@(text/text.norm(dim=-1,keepdim=True)).T;assert list(scores.shape)==[26,4] and bool(torch.isfinite(scores).all());result['F32_scores']=scores.tolist()
   assert all(parameter.grad is None for parameter in model.parameters());result['all_parameter_gradients_absent']=True
   stage(ctx,'POST_IDENTITIES');result['weight_after']=io.identity(io.local(weight['path']),weight['source_byte_cap']);result['font_after']=io.identity(io.local(reg['font_source']['path']));assert result['weight_before']==result['weight_after'] and result['font_before']==result['font_after']=={k:reg['font_source'][k]for k in ['bytes','SHA256']};assert len(result['tensors'])==26
   result.update(complete=True,model_eval=model.training is False,torch_grad_enabled_after_inference=torch.is_grad_enabled(),inference_mode_used=True,encode_normalizeFalse_then_explicit_L2=True,model_class=type(model).__module__+'.'+type(model).__name__,CPU_threads=1,CPU_interop_threads=1,original_config_defaults_no_activation_override=True)
 except (ImportError,OSError,RuntimeError,ValueError,AssertionError,TypeError,AttributeError,KeyError,MemoryError,pickle.UnpicklingError,EOFError)as error:result['diagnostic']=dict(type=type(error).__name__,stage=ctx['policy'].current_stage,code='FROZEN_CONTROL_EXECUTION_REFUSED',raw_message_omitted=True)
 finally:source=None;model=None
 result.update(finish(ctx));return result
