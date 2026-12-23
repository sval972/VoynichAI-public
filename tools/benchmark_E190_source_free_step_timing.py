from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import torch
from tools.E190_pixel_geometry_helpers import dataset,input_tensor
from src.imaging.local_pixel_reader import LocalReader,optimizer,update
from tools.run_positional_inventory import dump,sha
configure(torch);rows=dataset();real=rows[20];blank=next(z for z in rows if z['role']=='EMPTY_white' and len(z['X'])==len(real['X']));record={}
for kind in ('coarse','pixel'):
 m=LocalReader(kind).cuda();opt=optimizer(m.parameters());inputs={z['id']:input_tensor(kind,z) for z in (real,blank)}
 for i in range(4):z=real if i%2==0 else blank;update(m,opt,inputs[z['id']],z['target'])
 torch.cuda.synchronize();start=time.perf_counter()
 for i in range(40):z=real if i%2==0 else blank;update(m,opt,inputs[z['id']],z['target'])
 torch.cuda.synchronize();elapsed=time.perf_counter()-start;record[kind]=dict(measured_updates=40,frames=len(real['X']),seconds=elapsed,seconds_per_update=elapsed/40,timing_only_no_recognition_metrics=True)
p=Path('logs/research_continuation_to_5pct/E190_step_timing_v1.json');assert not p.exists();training=28800*(record['coarse']['seconds_per_update']+record['pixel']['seconds_per_update']);dump(p,dict(status='timing_preflight',source_free_only=True,script_sha256=sha(__file__),architectures=record,estimated_training_seconds_from_constant_step_rate=training,estimated_full_replay_training_plus_verification_seconds=2*training,estimate_not_learning_prediction=True));print(dict(architectures=record,training_seconds=training,training_plus_replay_seconds=2*training))
