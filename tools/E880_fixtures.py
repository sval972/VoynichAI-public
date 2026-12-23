from pathlib import Path
import json,struct,hashlib,copy
from tools import E880_io as io,E880_reference as q
def make(folder,variant='good'):
 root=io.local(folder);root.mkdir();sites=[]
 for i in range(4):p=root/f'env/site{i}';p.mkdir(parents=True);sites.append(p.as_posix())
 profiles=[];primary=[];files=[]
 def entry(path):
  b=path.read_bytes();r=dict(path=path.as_posix(),bytes=len(b),SHA256=hashlib.sha256(b).hexdigest());files.append(r);return r
 for i in range(31):
  name='syntheticdist'+str(i);module='syntheticpkg'+str(i);site=Path(sites[0]);dist=site/(name+'-1.0.dist-info');dist.mkdir();meta=dist/'METADATA';meta.open('xb').write(('Name: '+name+'\nVersion: 1.0\n').encode());m=entry(meta);profiles.append(dict(name=name,version='1.0',METADATA_path=str(meta),METADATA_SHA256=m['SHA256']))
  if i<11:
   package=site/module;package.mkdir();path=package/'__init__.py';path.open('xb').write(b'SYNTHETIC_NOT_IMPORTED = True\n');f=entry(path);primary.append(dict(module=module,distribution=name,version='1.0',code_version_expectation='1.0',expected_path=str(path).replace('\\','/'),bytes=f['bytes'],SHA256=f['SHA256']))
 plain=folder+'/SYNTHETIC_BPE.txt';io.local(plain).open('xb').write(b'SYNTHETIC HEADER\n');sf=dict(key='probe',dtype='F32',shape=[2,3],values=[[.25,-.5,1.5],[2.,0.,-3.5]],metadata={'source':'SYNTHETIC_E880_ONLY'});reg=dict(profiles=profiles,primary_imports=primary,ordered_canonical_sites=sites,synthetic_tokenizer_strings=['','SYNTHETIC','synthetic test','A. B-C',' '.join(['A']*80)],tokenizer_context=77,tokenizer_model_name='SYNTHETIC_LOCAL_ONLY',tokenizer_BOS=512,tokenizer_EOS=513,synthetic_safetensors=sf)
 from tools.E880_observe import DEFAULT
 reg.update(DEFAULT)
 return dict(reg=reg,inventory=dict(unique_files=files),synthetic_BPE_plain=plain,variant=variant)
def runtime_value(inputs,prefix,out):
 execution_start=io.now()
 reg=inputs['reg'];table=q.table(io.local(inputs['synthetic_BPE_plain']).read_bytes(),0);metadata=[dict(name=p['name'],version=p['version'],METADATA_SHA256=p['METADATA_SHA256']) for p in reg['profiles']];primary=[];loaded=[]
 for p in reg['primary_imports']:
  primary.append(dict(module=p['module'],distribution=p['distribution'],path=p['expected_path'],bytes=p['bytes'],SHA256=p['SHA256'],metadata_version=p['version'],code_version_expectation=p['code_version_expectation'],version_attribute=p['code_version_expectation'],version_attribute_type='builtins.str',unsupported_value_omitted=False,version_attribute_status='MATCH'));loaded.append(dict(module=p['module'],kind='SELECTED_SITE_FILE',path=p['expected_path'],bytes=p['bytes'],SHA256=p['SHA256'],inventory_match=True,issue=None))
 loaded.append(dict(module='SYNTHETIC_BUILTIN',kind='built-in',file_hint=None));sf=reg['synthetic_safetensors'];header={'probe':{'dtype':'F32','shape':[2,3],'data_offsets':[0,24]},'__metadata__':sf['metadata']};raw=json.dumps(header,separators=(',',':')).encode();raw+=b' '*(-len(raw)%8);raw=struct.pack('<Q',len(raw))+raw+struct.pack('<6f',*[x for r in sf['values'] for x in r]);path=out+'/synthetic_probe.safetensors';io.local(path).open('xb').write(raw)
 value=dict(distribution_metadata=metadata,primary_imports=primary,stage_ledger=[dict(stage='SYNTHETIC_ORCHESTRATION_ONLY',utc=io.now())],tokenizer=dict(model_name=reg['tokenizer_model_name'],shape=[5,77],dtype='torch.int64',device='cpu',IDs=q.encode(reg['synthetic_tokenizer_strings'],table,77),synthetic_strings_only=True),serialization=dict(path=path,bytes=len(raw),SHA256=io.sha(path),shape=[2,3],dtype='torch.float32',device='cpu',values=sf['values'],roundtrip_equal=True,metadata=sf['metadata']),diagnostic=None,module_ledger_diagnostic=None,runtime_probes_completed=True,source_cache_prefix=prefix,cache_environment={},loaded_module_files=loaded,denied_audit_attempts=[],allowed_output_open_events=1,actual_sys_path=reg['ordered_canonical_sites'],source_cache_pyc_count=0,isolated_no_site_no_bytecode=True,CPU_only_explicit_tensor_operations_no_model_source_images_or_native=True)
 from tools.E880_null_sink import fake_ready
 value.update(null_sink_initial=fake_ready(),allowed_null_opens=[])
 import os
 from tools.E880_policy import Policy
 from tools.E880_observe import DEFAULT
 policy=Policy(io.R,[io.local(out)]);reg.update(DEFAULT)
 try:policy.audit('subprocess.Popen',('SYNTHETIC_EXE',['SYNTHETIC_EXE','--version'],None,None))
 except PermissionError:pass
 value.update(execution_start_utc=execution_start,process_observations=policy.process_observations,process_observation_overflow_count=0,denied_audit_attempts=policy.denied)
 variant=inputs['variant']
 if variant=='caught_runtime_failure':value.update(primary_imports=[],loaded_module_files=[],tokenizer=None,serialization=None,runtime_probes_completed=False,diagnostic=dict(type='SYNTHETIC_SOURCE_REFUSAL',message='No target imports executed'))
 elif variant=='wrong_tokens':value['tokenizer']['IDs'][0][0]=0
 elif variant=='version_mismatch':value['primary_imports'][0]['version_attribute']='WRONG'
 elif variant=='wrong_origin':value['primary_imports'][0]['path']=value['primary_imports'][1]['path']
 elif variant=='audit_denied':value['denied_audit_attempts']=[dict(event='SYNTHETIC',kind='SYNTHETIC')]
 elif variant=='site_reordered':value['actual_sys_path']=list(reversed(value['actual_sys_path']))
 elif variant=='unknown_module':value['loaded_module_files'].append(dict(module='SYNTHETIC_UNKNOWN',kind='UNKNOWN_EXTERNAL_FILE',path=str(io.R/'SYNTHETIC_UNREAD')))
 elif variant=='changed_loaded_identity':value['loaded_module_files'][0]['SHA256']='0'*64
 elif variant=='wrong_payload':io.local(path).rename(io.local(out+'/preserved_probe.safetensors'));io.local(path).open('xb').write(raw[:-1]+bytes([raw[-1]^1]))
 elif variant!='good':raise ValueError(variant)
 return value
