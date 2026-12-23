from pathlib import Path
import os,sys,json
ROOT=Path.cwd();os.environ.update(TEMP=str(ROOT/'cache/torch260_setup_tmp'),TMP=str(ROOT/'cache/torch260_setup_tmp'),TORCH_HOME=str(ROOT/'cache/torch260_home'),CUDA_CACHE_PATH=str(ROOT/'cache/cuda_torch260'),PYTHONPYCACHEPREFIX=str(ROOT/'cache/pycache_torch260'),CUBLAS_WORKSPACE_CONFIG=':4096:8',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');sys.path.insert(0,str(ROOT))
import torch
from tools.run_positional_inventory import dump
p=Path('logs/runtime_torch260_cu124/device_preflight_v1.json');assert not p.exists();r=dict(torch_version=torch.__version__,torch_cuda_version=torch.version.cuda,cuda_available=torch.cuda.is_available(),compiled_architectures=torch.cuda.get_arch_list(),python=sys.executable,CPU_threads=torch.get_num_threads(),GPU_numerical_qualification_not_run=True)
if r['cuda_available']:
 d=torch.cuda.get_device_properties(0);r.update(device_name=d.name,compute_capability=list(torch.cuda.get_device_capability(0)),device_bytes=d.total_memory)
dump(p,r);print(json.dumps(r))
