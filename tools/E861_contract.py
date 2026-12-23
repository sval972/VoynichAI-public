"""The numerical engine imports target packages only when explicitly invoked."""
from pathlib import Path
import sys,os,types,json,hashlib

def execute(inputs,reg,root,inventory):
 sites=[str((root/p).resolve()) for p in reg['ordered_direct_sites']];sys.path.extend(sites)
 cache=root/'cache/E861';cache.mkdir(parents=True,exist_ok=True)
 for key in ['TEMP','TMP','TMPDIR','XDG_CACHE_HOME','TORCH_HOME','TORCH_EXTENSIONS_DIR','HF_HOME','HF_HUB_CACHE','HUGGINGFACE_HUB_CACHE','TRANSFORMERS_CACHE','MPLCONFIGDIR','NUMBA_CACHE_DIR','TORCHINDUCTOR_CACHE_DIR','TRITON_CACHE_DIR','PYTORCH_KERNEL_CACHE_PATH','CUDA_CACHE_PATH']:
  p=cache/key;p.mkdir(exist_ok=True);os.environ[key]=str(p)
 os.environ.update(PYTHONDONTWRITEBYTECODE='1',CUDA_VISIBLE_DEVICES='',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
 attempts=[]
 def audit(event,args):
  if event in ['socket.connect','socket.getaddrinfo']:attempts.append(event);raise RuntimeError('E861 network denied: '+event)
 sys.addaudithook(audit)
 import torch
 import torchvision
 import numpy
 import PIL
 from PIL import Image
 from torchvision.transforms import ToTensor,Normalize
 import torch.nn.functional as functional
 torch.set_num_threads(1)
 versions={'torch':str(torch.__version__),'torchvision':str(torchvision.__version__),'numpy':str(numpy.__version__),'Pillow':str(PIL.__version__)}
 origins={name:Path(module.__file__).resolve().as_posix() for name,module in [('torch',torch),('torchvision',torchvision),('numpy',numpy),('Pillow',PIL)]}
 operations={}
 with torch.no_grad():
  for precision,dtype in [('float64',torch.float64),('float32',torch.float32)]:
   a=torch.tensor(inputs['A'],dtype=dtype,device='cpu');b=torch.tensor(inputs['B'],dtype=dtype,device='cpu');x=torch.tensor(inputs['x'],dtype=dtype,device='cpu');left=torch.tensor(inputs['cosine_a'],dtype=dtype,device='cpu');right=torch.tensor(inputs['cosine_b'],dtype=dtype,device='cpu')
   functions={'matmul':lambda:a@b,'layer_norm':lambda:functional.layer_norm(x,(len(inputs['x'][0]),),eps=inputs['layer_norm_eps']),'softmax':lambda:torch.softmax(x,dim=-1),'gelu':lambda:functional.gelu(x,approximate='none'),'cosine':lambda:functional.cosine_similarity(left,right,dim=0)}
   results={}
   for name,fn in functions.items():
    first,second=fn(),fn()
    if not torch.isfinite(first).all().item():raise ValueError('nonfinite '+precision+' '+name)
    results[name]=dict(shape=list(first.shape),dtype=str(first.dtype).removeprefix('torch.'),device=str(first.device),values=first.tolist(),repeat_equal=torch.equal(first,second))
   operations[precision]=results
  width,height=inputs['synthetic_RGB']['width'],inputs['synthetic_RGB']['height'];raw=bytes((17*x+31*y+53*c)%256 for y in range(height) for x in range(width) for c in range(3));image=Image.frombytes('RGB',(width,height),raw);tensor=ToTensor()(image);second=ToTensor()(image);normalized=Normalize(mean=inputs['RGB_mean'],std=inputs['RGB_std'])(tensor)
  if not torch.isfinite(tensor).all().item() or not torch.isfinite(normalized).all().item():raise ValueError('nonfinite RGB')
  rgb=dict(shape=list(tensor.shape),dtype=str(tensor.dtype).removeprefix('torch.'),device=str(tensor.device),contiguous=tensor.is_contiguous(),values=tensor.tolist(),normalized_values=normalized.tolist(),repeat_equal=torch.equal(tensor,second))
 expected={row['path']:row for profile in inventory['profiles'] for row in profile['payloads']};loaded=[];seen={};bound_selected=0
 for name,module in sorted(list(sys.modules.items())):
  if not isinstance(module,types.ModuleType):continue
  filename=vars(module).get('__file__')
  if not isinstance(filename,str):continue
  path=Path(filename).resolve()
  if not path.is_file():continue
  # Retain real loaded file identities without introspection invoking lazy APIs.
  key=path.as_posix()
  if key not in seen:seen[key]=hashlib.sha256(path.read_bytes()).hexdigest()
  if key in expected:
   if seen[key]!=expected[key]['SHA256']:raise ValueError('loaded selected payload changed: '+key)
   bound_selected+=1
  loaded.append(dict(module=name,path=key,SHA256=seen[key],selected_four_distribution_inventory_match=key in expected))
 forbidden=[n for n in sys.modules if n.split('.')[0]in ['open_clip','timm','ftfy','huggingface_hub','transformers']]
 if forbidden:raise ValueError('forbidden target imports: '+repr(forbidden))
 return dict(versions=versions,origins=origins,operations=operations,RGB=rgb,network_attempts=attempts,loaded_module_files=loaded,selected_payload_module_matches=bound_selected,actual_sys_path=list(sys.path),isolated_no_site_no_bytecode=True,CPU_only_allocations_no_model_or_source_data=True,transitive_modules_recorded_not_complete_dependency_or_OS_attestation=True)
