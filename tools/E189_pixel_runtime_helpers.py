"""E189 fixed opaque numerical cases and project-local runtime controls."""
from pathlib import Path
import os,sys
ROOT=Path.cwd();sys.pycache_prefix=str(ROOT/'cache/pycache_torch260');os.environ.update(TEMP=str(ROOT/'cache/torch260_setup_tmp'),TMP=str(ROOT/'cache/torch260_setup_tmp'),TORCH_HOME=str(ROOT/'cache/torch260_home'),CUDA_CACHE_PATH=str(ROOT/'cache/cuda_torch260'),CUBLAS_WORKSPACE_CONFIG=':4096:8',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
import numpy as np
CASES=((1,()),(1,(1,)),(2,(1,2)),(3,(1,1)),(4,(2,3,2)),(4,()),(3,(31,)),(5,(31,31)),(6,(2,3,2,3)),(5,(5,2,5)),(6,()),(2,(1,1)))
def case_logits(i):
 T,target=CASES[i];a=np.random.default_rng(189100+i).normal(0,.2,(T,32))
 if i==10:a[:,0]+=80
 return a,list(target)
def configure(torch):
 torch.set_num_threads(1);torch.use_deterministic_algorithms(True);torch.backends.cudnn.benchmark=False;torch.backends.cudnn.deterministic=True;torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
