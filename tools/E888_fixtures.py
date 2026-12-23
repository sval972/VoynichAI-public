import copy,hashlib,struct
from tools import E888_io as io
from tools.E883_fixtures import make as software_make,runtime_value as software_value
from tools.E888_producer import canonical
def make(folder,variant='good'):
 io.local(folder).mkdir();software=software_make(folder+'/software');reg=copy.deepcopy(io.read(io.REG));reg.update(software['reg']);reg.update(expected_state_keys=2,expected_total_numel=8,expected_tensor_payload_bytes=32,qualification_expected_shapes={'bias':[2],'weight':[2,3]});software['reg']=reg
 raw=struct.pack('<8f',1.,-1.,.25,-.5,1.5,2.,0.,-3.5);path=folder+'/SYNTHETIC_OPAQUE_WEIGHTS.bin';io.local(path).open('xb').write(raw);reg['weight_source']=dict(path=path,bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),source_byte_cap=1024)
 return dict(reg=reg,inventory=software['inventory'],software=software,variant=variant,SYNTHETIC_NO_ACTUAL_TORCH_OR_WEIGHTS=True)
def runtime_value(inputs,mode,prefix,out):
 import os
 from tools.E877_policy import redirect
 soft_out=out+'/'+mode+'_synthetic_software';io.local(soft_out).mkdir();p=software_value(inputs['software'],prefix,soft_out);env=redirect(io.local(out+'/synthetic_environment'));p['cache_environment']=env;reg=inputs['reg'];records=[]
 for key,shape,values in [('bias',[2],[1.,-1.]),('weight',[2,3],[.25,-.5,1.5,2.,0.,-3.5])]:
  raw=struct.pack('<'+str(len(values))+'f',*values);records.append(dict(key=key,shape=shape,dtype='torch.float32',device='cpu',numel=len(values),contiguous=True,finite=True,payload_bytes=len(raw),payload_SHA256=hashlib.sha256(raw).hexdigest()))
 layout=[{k:r[k] for k in ['key','shape','dtype','numel']} for r in records];table=canonical(records);state=dict(positive=True,root_type='builtins.dict',records=records,schema_SHA256=canonical(layout),source_tensor_table_SHA256=table,loaded_model_table_SHA256=table,source_after_table_SHA256=table,key_count=2,total_numel=8,tensor_payload_bytes=32,missing_keys=[],unexpected_keys=[],source_object_attributes_uninterpreted_and_not_discarded=True,no_forward=True);hist={'SYNTHETIC_NOT_IMPORTED':1};identity={k:reg['weight_source'][k] for k in ['bytes','SHA256']}
 p.update(state=state,diagnostic=None,weight_before=identity.copy(),weight_after=identity.copy(),root_type='builtins.dict',model_type='SYNTHETIC_NOT_IMPORTED',module_class_histogram=hist,module_class_histogram_SHA256=canonical(hist),model_eval=True,CPU_only=True,no_forward=True,unsafe_allowlist_or_parameter_adaptation=False)
 if mode=='producer':
  variant=inputs['variant']
  if variant=='caught_load_failure':p.update(state=None,diagnostic=dict(type='SYNTHETIC_REFUSAL',stage='SYNTHETIC',code='SYNTHETIC'))
  elif variant=='wrong_shape':p['state']['records'][0]['shape']=[1,2]
  elif variant=='wrong_payload':p['state']['records'][0]['payload_SHA256']='0'*64
  elif variant=='wrong_counts':p['state']['total_numel']=9
  elif variant=='wrong_source_identity':p['weight_before']['SHA256']='0'*64
  elif variant=='software_unknown':p['loaded_module_files'].append(dict(module='SYNTHETIC',kind='UNKNOWN_EXTERNAL_FILE',path='SYNTHETIC_NOT_READ'))
  elif variant=='audit_denied':p['denied_audit_attempts'].append(dict(event='SYNTHETIC',kind='SYNTHETIC'))
  elif variant=='adapter_not_restored':p['adapter']['restored_is_original']=False
  elif variant!='good':raise ValueError('UNKNOWN_SYNTHETIC_VARIANT')
 return p
