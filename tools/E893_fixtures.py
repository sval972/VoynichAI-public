import copy,struct,hashlib,json
from tools import E893_io as io
from tools.E888_fixtures import make as model_make,runtime_value
from tools.E893_scores import row_order,payload,cosine
from tools.E893_check import digest
def state_rows():
 rows=[]
 for key,shape,values in [('bias',[2],[1.,-1.]),('weight',[2,3],[.25,-.5,1.5,2.,0.,-3.5])]:
  raw=struct.pack('<'+str(len(values))+'f',*values);rows.append(dict(key=key,shape=shape,dtype='torch.float32',device='cpu',numel=len(values),contiguous=True,finite=True,payload_bytes=len(raw),payload_SHA256=hashlib.sha256(raw).hexdigest()))
 return rows
def make(folder,variant='good'):
 io.local(folder).mkdir();model=model_make(folder+'/model');reg=copy.deepcopy(io.read(io.REG));reg.update(model['reg']);rows=state_rows();reg.update(expected_model_tensor_table_SHA256=digest(rows),expected_model_schema_SHA256=digest([{k:r[k]for k in ['key','shape','dtype','numel']}for r in rows]),qualification_embedding_dimension=4,qualification_tensor_shape=[3,2,2],qualification_token_IDs=[[reg['tokenizer_BOS'],i+1,reg['tokenizer_EOS']]+[0]*74 for i in range(4)]);sources=[]
 for plate in reg['design']['plate_order']:
  path=folder+'/SYNTHETIC_SOURCE_'+str(plate)+'.bin';io.local(path).open('xb').write(b'OWNED_SYNTHETIC_BYTES_NOT_A_SOURCE_IMAGE');sources.append(dict(label='plate_'+str(plate),path=path,**io.identity(io.local(path))))
 reg['sources']=sources;model['reg']=reg;model['software']['reg']=reg;return dict(reg=reg,model=model,variant=variant,SYNTHETIC_NO_FONT_OR_TARGET_IMPORTS=True)
def value(inputs,mode,prefix,out):
 v=runtime_value(inputs['model'],mode,prefix,out);reg=inputs['reg'];v['state_check_before_inference']=v.pop('state');root=out+'/'+mode+'_artifacts';io.local(root).mkdir();controls=[]
 for label in row_order(reg['design']['plate_order'])[:13]:
  name=label['condition']+'_'+('NONE'if label['plate']is None else str(label['plate']))+'.png';path=root+'/'+name;raw=('SYNTHETIC_NOT_AN_IMAGE_'+json.dumps(label,sort_keys=True)).encode('ascii');io.local(path).open('xb').write(raw);controls.append(dict(condition=label['condition'],plate=label['plate'],pixels=reg['canvas'],mode='RGB',pixel_SHA256=hashlib.sha256(raw).hexdigest(),PNG_path=path,PNG_bytes=len(raw),PNG_SHA256=io.sha(path)))
 tensors=[]
 for index,label in enumerate(row_order(reg['design']['plate_order'])):
  raw=struct.pack('<f',index/26)*12;path=root+'/tensor_'+str(index).zfill(2)+'.f32';io.local(path).open('xb').write(raw);meta=dict(fit=[131,224,46,0,47,0],pixel_SHA256=controls[index%13]['pixel_SHA256'])if label['recipe']=='PRIMARY'else dict(resize=[224,383],crop=[0,80],pixel_SHA256=controls[index%13]['pixel_SHA256']);tensors.append(dict(**label,path=path,**payload(raw,[3,2,2]),preprocessor=meta))
 basis=[[float(i==j)for i in range(4)]for j in range(4)];images=([basis[i%4][:]for i in range(12)]+[[1.]*4])*2;variant=inputs['variant']
 if variant=='primary_failure':images[0]=basis[1][:]
 if mode=='producer'and variant=='crossworker_scale':images=[[x*2 for x in row]for row in images]
 scores=cosine(images,basis);iraw=struct.pack('<104f',*[x for row in images for x in row]);traw=struct.pack('<16f',*[x for row in basis for x in row])
 if mode=='producer'and variant=='nonfinite_payload':iraw=struct.pack('<f',float('nan'))+iraw[4:]
 ipath=root+'/image_embeddings.f32';tpath=root+'/text_embeddings.f32';io.local(ipath).open('xb').write(iraw);io.local(tpath).open('xb').write(traw);ids=copy.deepcopy(reg['qualification_token_IDs']);token_raw=struct.pack('<308q',*[x for row in ids for x in row]);v.update(complete=True,diagnostic=None,controls=controls,tensors=tensors,source_identities=[{k:s[k]for k in ['path','bytes','SHA256']}for s in reg['sources']],font_before={k:reg['font_source'][k]for k in ['bytes','SHA256']},font_after={k:reg['font_source'][k]for k in ['bytes','SHA256']},secondary_recipe=reg['expected_secondary_recipe'],tokenizer=dict(IDs=ids,shape=[4,77],dtype='torch.int64',device='cpu',SHA256=hashlib.sha256(token_raw).hexdigest(),nonpadding_lengths=[3]*4,independent_BPE_agrees=True,no_truncation=True,original_prompts_unchanged=True),image_embeddings=dict(path=ipath,**payload(iraw,[26,4])),text_embeddings=dict(path=tpath,**payload(traw,[4,4])),F32_scores=scores,progress=dict(source_controls_complete=True,text_embeddings_complete=True,image_forward_rows=26),CPU_only=True,no_native_or_holdouts=True,inference_mode_used=True,encode_normalizeFalse_then_explicit_L2=True,model_class='open_clip.model.CLIP',CPU_threads=1,CPU_interop_threads=1,original_config_defaults_no_activation_override=True)
 if mode=='producer':
  if variant=='caught_refusal':v['complete']=False;v['diagnostic']=dict(type='ValueError',stage='SYNTHETIC',code='FROZEN_CONTROL_EXECUTION_REFUSED')
  elif variant=='bad_state':v['state_check_before_inference']['source_tensor_table_SHA256']='0'*64
  elif variant=='wrong_control':v['controls'][0]['pixel_SHA256']='0'*64
  elif variant=='wrong_tokens':v['tokenizer']['IDs'][0][0]=0
  elif variant=='wrong_score':v['F32_scores'][0][0]-=.01
  elif variant=='audit_denied':v['denied_audit_attempts']=[{'SYNTHETIC':True}]
  elif variant not in ['good','primary_failure','crossworker_scale','nonfinite_payload']:raise ValueError('UNKNOWN_FIXTURE')
 return v
