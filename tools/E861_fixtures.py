"""Explicitly synthetic receipts, never an actual Torch observation."""
from tools.E861_reference import calculations,f32,shape

def origins(reg,root):
 from pathlib import Path
 sites=[(root/p).resolve() for p in reg['ordered_direct_sites']]
 return {'torch':str(sites[0]),'torchvision':str(sites[2]),'numpy':str(sites[1]),'Pillow':str(sites[1])}

def receipt(inputs,reg,root):
 ref=calculations(inputs);ops={}
 def cast(x):return [cast(v) for v in x] if isinstance(x,list) else f32(x)
 for precision in ['float64','float32']:
  ops[precision]={name:dict(shape=shape(values),dtype=precision,device='cpu',values=cast(values) if precision=='float32' else values,repeat_equal=True) for name,values in ref['operations'].items()}
 value=dict(SYNTHETIC_SOURCE_FREE_RECEIPT_NOT_TORCH=True,versions=reg['expected_versions'],origins={k:str(v)+'/SYNTHETIC.py' for k,v in origins(reg,root).items()},operations=ops,RGB=dict(shape=ref['RGB_shape'],dtype='float32',device='cpu',contiguous=True,values=ref['RGB'],normalized_values=cast(ref['RGB_normalized']),repeat_equal=True),network_attempts=[],loaded_module_files=[],selected_payload_module_matches=0,actual_sys_path=['SYNTHETIC_NO_TARGET_IMPORT'])
 return value
