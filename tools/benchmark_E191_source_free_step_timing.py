from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from src.imaging.local_pixel_reader import LocalReader,optimizer,update
from src.imaging.pixel_fit_geometry import reading_features,pixel_input
from tools.run_positional_inventory import dump,sha
configure(torch);T=169;r=np.random.default_rng(191003).integers(0,256,(32,2*T),dtype=np.uint8);X=reading_features(r);target=[1+k%31 for k in range(39)];times={}
for kind in ('coarse','pixel'):
 model=LocalReader(kind,191003).cuda();opt=optimizer(model.parameters());t=torch.tensor(pixel_input(r) if kind=='pixel' else X,dtype=torch.float32,device='cuda');update(model,opt,t,target);torch.cuda.synchronize();start=time.perf_counter()
 for _ in range(8):update(model,opt,t,target)
 torch.cuda.synchronize();times[kind]=(time.perf_counter()-start)/8
seconds=76800*sum(times.values());out=dict(source_free_only=True,frames=169,target_length=39,seconds_per_update=times,training169frame_step_estimate_seconds=seconds,training_plus_replay_estimate_seconds=2*seconds,full_fixed_training_updates=153600,artifact_estimate_MB=100,script_sha256=sha(__file__));dump(Path('logs/research_continuation_to_5pct/E191_step_timing_v1.json'),out);print(out)
