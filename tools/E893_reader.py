import json,math
from tools.E865_reader import record
def diagnostic(d):
 if d is None:return None
 stage=d.get('stage');fixed={'MODEL_CONSTRUCTION','WEIGHT_PREHASH','RESTRICTED_LOAD','STRICT_PREINFERENCE_STATE','SOURCE_CONTROLS','TRANSFORM_RECIPE','EXACT_PROMPT_TOKENIZATION','TEXT_FORWARD','POST_IDENTITIES','METADATA'}|{'TENSOR_'+str(i)for i in range(26)}|{'IMAGE_FORWARD_'+str(i)for i in range(26)}
 return dict(type=d.get('type')if d.get('type')in ['ImportError','OSError','RuntimeError','ValueError','AssertionError','TypeError','AttributeError','KeyError','MemoryError','UnpicklingError','EOFError']else'UNKNOWN_OMITTED',stage=stage if stage in fixed else'IMPORT_OR_UNKNOWN_OMITTED',code='FROZEN_CONTROL_EXECUTION_REFUSED'if d.get('code')=='FROZEN_CONTROL_EXECUTION_REFUSED'else'UNKNOWN_OMITTED')
def text(a,cap=16000):
 if type(cap)is not int or not 1<=cap<=16000:raise ValueError('FROZEN_SUMMARY_CAP')
 v={k:a[k]for k in ['P0','P1','P2','P3','prediction_RAW4_MASKED4_all_unique_correct','technical_ready']};e=a['evaluation'];v['technical_gates']=None if e is None else e['gates'];v['crossworker_maxabs']=None if e is None else e['crossworker_maxabs'];v['workers']=[]
 for index,mode in enumerate(['producer','reference']):
  receipt=a.get(mode+'_record')
  if receipt is None:continue
  value=receipt['value'];p=value['progress'];progress={k:p.get(k)if type(p.get(k))is bool else'UNKNOWN_OMITTED'for k in ['source_controls_complete','text_embeddings_complete']};progress['image_forward_rows']=p.get('image_forward_rows')if type(p.get('image_forward_rows'))is int and 0<=p['image_forward_rows']<=26 else'UNKNOWN_OMITTED';r=dict(role=mode,diagnostic=diagnostic(value['diagnostic']),progress=progress)
  if e is not None:
   check=e['worker_checks'][index];r['technical_valid']=check['valid'];r['software_valid']=e['software'][index]['valid'];r['adapter_valid']=e['adapter'][index]['valid'];r['state_valid']=check['state']['valid']
   if check['valid']:
    r.update(F32_F64_maxabs=check['F32_F64_maxabs'],F32_counts=check['F32']['counts'],F64_counts=check['F64']['counts'],primary_pass=check['primary_pass'],token_nonpadding_lengths=value['tokenizer']['nonpadding_lengths'],token_SHA256=value['tokenizer']['SHA256'],image_embedding_SHA256=value['image_embeddings']['SHA256'],text_embedding_SHA256=value['text_embeddings']['SHA256']);primary=[]
    for x,y in zip(check['F64']['rows'],check['F32']['rows']):
     if x['recipe']=='PRIMARY'and x['condition']in ['RAW','MASKED']:
      row={k:x[k]for k in ['condition','plate','top1_plate','margin','unique','correct']};row.update(F32_top1=y['top1_plate'],F32_margin=y['margin'],F32_correct=y['correct'])
      if mode=='producer':row['F64_cosines_plate_order_361_362_363_364']=x['scores']
      primary.append(row)
    r['primary_rows']=primary
    if mode=='producer':r['diagnostic_rows_recipe_condition_plate_top1_margin']=[[x['recipe'],x['condition'],x['plate'],x['top1_plate'],x['margin']]for x in check['F64']['rows']if not(x['recipe']=='PRIMARY'and x['condition']in ['RAW','MASKED'])]
  v['workers'].append(r)
 v['limits']='Four same-book public already-exposed source attributions, not pristine/independent botanical truth or general accuracy. Plate364 fidelity/pretraining overlap/modern taxonomy unknown; masks may remove plant pixels. Text-only/blank/secondary cannot rescue primary. Shared model/runtime/Pillow/OS/backend and source evidence limit independence. Exact candidate config defaults, not authors activation equivalence. No native data/holdouts, plant crib, language, key or translation admission.';s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii()or len(s)>cap:raise ValueError('E893_SUMMARY_CAP_BEFORE_DISPLAY')
 return s
