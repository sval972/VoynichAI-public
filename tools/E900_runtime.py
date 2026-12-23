"""Fresh fixed encoder replay with exact tooling-file read admission."""
import pickle
from pathlib import Path
from tools.E896_common import R,local,now
from tools.E884_io import identity
from tools.E888_session import begin,imports,stage,finish
from tools.E900_contract import profile,plan
from tools.E900_encode import execute as encode,OwnedStub
def execute(mode,cfg,inventory,inputs,prefix,out,qualification=False):
 profile(cfg);plan(inputs,mode,R,qualification);weight=cfg['weight_source'];reads=[x['path']for x in inputs['items']]+([]if qualification else[weight['path']]);ctx=begin(cfg,inventory,prefix,out,reads)
 policy=ctx['policy'];policy.read_roots=[p for p in policy.read_roots if p!=(R/'tools').resolve()];policy.read_files.update(local(p)for p in cfg['allowed_tool_files'])
 variant=dict(full_tools_read_root_removed=(R/'tools').resolve()not in policy.read_roots,exact_tool_files=len(cfg['allowed_tool_files']),source_specific_metadata_not_admitted=True)
 result=dict(complete=False,diagnostic=None,state_check_before_inference=None,post_model_state_table_unchanged=None,weight_before=None,weight_after=None,model_eval=False,CPU_only=True,original_config_defaults_no_activation_override=True,qualification_stub_only=qualification,policy_variant=variant,image_features=None,real_weight_load_entered=False,real_model_construction_entered=False,inference_mode_used=True,autocast_explicitly_disabled=True);model=None;source=None
 try:
  with ctx['adapter']:
   modules=imports(ctx);torch=modules['torch'];np=modules['numpy'];torch.manual_seed(cfg['producer_CPU_seed']if mode=='producer'else cfg['reference_CPU_seed'])
   if qualification:
    stage(ctx,'OWNED_STUB_CONSTRUCTION');model=OwnedStub(torch)
   else:
    stage(ctx,'MODEL_CONSTRUCTION');result['real_model_construction_entered']=True;model=modules['open_clip'].create_model('ViT-B-16',pretrained=None,precision='fp32',device='cpu',jit=False);model.eval();stage(ctx,'WEIGHT_PREHASH');result['weight_before']=identity(local(weight['path']),weight['source_byte_cap']);assert result['weight_before']=={k:weight[k]for k in ['bytes','SHA256']};stage(ctx,'RESTRICTED_LOAD');result['real_weight_load_entered']=True;source=torch.load(str(local(weight['path'])),weights_only=True,map_location='cpu',mmap=False)
    if mode=='producer':from tools.E888_producer import evaluate,scan,canonical
    else:from tools.E888_reference import evaluate,inspect,schema,digest
    stage(ctx,'STRICT_PREINFERENCE_STATE');state=evaluate(source,model,cfg,torch,np);assert state['schema_SHA256']==cfg['expected_model_schema_SHA256']and state['source_tensor_table_SHA256']==state['loaded_model_table_SHA256']==cfg['expected_model_tensor_table_SHA256'];result['state_check_before_inference']=state;source=None
   assert model.training is False and torch.get_num_threads()==torch.get_num_interop_threads()==1;result.update(model_eval=True,model_class=type(model).__module__+'.'+type(model).__qualname__,CPU_threads=1,CPU_interop_threads=1)
   stage(ctx,'ANONYMOUS_IMAGE_REPLAY');result['image_features']=encode(mode,model,inputs['items'],torch,np,R,local(out+'/image_features.f32'),lambda name:stage(ctx,name));result['all_parameter_gradients_absent']=result['image_features']['all_parameter_gradients_absent']
   if not qualification:
    stage(ctx,'POSTINFERENCE_MODEL_STATE')
    if mode=='producer':post=scan(model.state_dict(),{x['key']:x['shape']for x in state['records']},cfg,torch,np);post_digest=canonical(post)
    else:post=inspect(model.state_dict(),schema(cfg['expected_architecture']),cfg,torch);post_digest=digest(post)
    assert post==state['records']and post_digest==cfg['expected_model_tensor_table_SHA256'];result['post_model_state_table_unchanged']=True;stage(ctx,'WEIGHT_POSTHASH');result['weight_after']=identity(local(weight['path']),weight['source_byte_cap']);assert result['weight_before']==result['weight_after']
   result['complete']=True
 except (ImportError,OSError,RuntimeError,ValueError,AssertionError,TypeError,AttributeError,KeyError,MemoryError,pickle.UnpicklingError,EOFError)as e:result['diagnostic']=dict(type=type(e).__name__,stage=ctx['policy'].current_stage,code='ANONYMOUS_FEATURE_REPLAY_REFUSED',raw_message_omitted=True)
 finally:source=None;model=None
 result.update(finish(ctx));return result
