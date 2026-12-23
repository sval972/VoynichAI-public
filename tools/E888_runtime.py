from collections import Counter
import pickle,hashlib,json
from tools import E888_io as io
from tools.E888_session import begin,imports,stage,finish
def label(obj):
 value=type(obj).__module__+'.'+type(obj).__qualname__
 return value if value.isascii() and len(value)<=256 else 'UNKNOWN_OMITTED'
def execute(mode,reg,inventory,prefix,out):
 weight=reg['weight_source'];ctx=begin(reg,inventory,prefix,out,[weight['path']]);model=None;source=None
 result=dict(state=None,diagnostic=None,weight_before=None,weight_after=None,root_type=None,model_type=None,module_class_histogram=None,module_class_histogram_SHA256=None,model_eval=False,CPU_only=True,no_forward=True,unsafe_allowlist_or_parameter_adaptation=False)
 try:
  with ctx['adapter']:
   modules=imports(ctx);torch=modules['torch'];np=modules['numpy'];torch.manual_seed(reg['producer_CPU_seed'] if mode=='producer' else reg['reference_CPU_seed']);stage(ctx,'MODEL_CONSTRUCTION')
   assert reg['model_name']=='ViT-B-16' and reg['create_model_kwargs']==dict(pretrained=None,precision='fp32',device='cpu',jit=False)
   model=modules['open_clip'].create_model('ViT-B-16',pretrained=None,precision='fp32',device='cpu',jit=False);model.eval();result.update(model_type=label(model),model_eval=model.training is False)
   histogram=dict(sorted(Counter(label(m) for m in model.modules()).items()));assert sum(histogram.values())<=10000;result['module_class_histogram']=histogram
   result['module_class_histogram_SHA256']=hashlib.sha256(json.dumps(histogram,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest();stage(ctx,'WEIGHT_PREHASH');result['weight_before']=io.identity(io.local(weight['path']),weight['source_byte_cap']);assert result['weight_before']=={k:weight[k] for k in ['bytes','SHA256']}
   stage(ctx,'RESTRICTED_LOAD');assert reg['safe_load_kwargs']==dict(weights_only=True,map_location='cpu',mmap=False);source=torch.load(str(io.local(weight['path'])),weights_only=True,map_location='cpu',mmap=False);result['root_type']=label(source)
   stage(ctx,'STRICT_STATE_CHECK');assert reg['strict_load_kwargs']==dict(strict=True,assign=False)
   if mode=='producer':from tools.E888_producer import evaluate
   else:from tools.E888_reference import evaluate
   result['state']=evaluate(source,model,reg,torch,np);stage(ctx,'WEIGHT_POSTHASH');result['weight_after']=io.identity(io.local(weight['path']),weight['source_byte_cap']);assert result['weight_after']==result['weight_before']
 except (ImportError,OSError,RuntimeError,ValueError,AssertionError,TypeError,AttributeError,pickle.UnpicklingError,MemoryError,EOFError,KeyError,UnicodeError) as error:
  codes={'DIRECT_MAPPING_REQUIRED','TECHNICAL_KEY_SCHEMA','EXACT_KEY_SET_REQUIRED','EXACT_CPU_CONTIGUOUS_F32_TENSOR','EXACT_SHAPE_REQUIRED','TENSOR_NUMEL_CAP','FINITE_REQUIRED','EXACT_LE_F32_NUMPY_VIEW','PAYLOAD_BYTES_REQUIRED','REGISTERED_COUNTS_REQUIRED','STRICT_EMPTY_INCOMPATIBLE_KEYS_REQUIRED','EXACT_SOURCE_AND_LOADED_TENSOR_PAYLOADS_REQUIRED','DIRECT_EXACT_MAPPING_REQUIRED','ANALYTIC_KEYS_REQUIRED','ANALYTIC_CPU_F32_SHAPE_REQUIRED','ANALYTIC_REGISTERED_TOTALS_REQUIRED','FRESH_CONSTRUCTOR_ANALYTIC_SCHEMA_REQUIRED','EXACT_STRICT_LOAD_REQUIRED','UNCHANGED_EXACT_TENSOR_BYTES_REQUIRED'}
  args=error.args;code=args[0] if args and type(args[0])is str and args[0]in codes else 'BOUNDED_MODEL_OR_LOAD_REFUSAL';result['diagnostic']=dict(type=label(error),stage=ctx['policy'].current_stage,code=code,raw_message_omitted=True)
 finally:source=None;model=None
 result.update(finish(ctx));return result
