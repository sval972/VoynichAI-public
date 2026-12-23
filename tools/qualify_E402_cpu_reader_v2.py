from pathlib import Path
from datetime import datetime,timezone
import sys,os,time,json,hashlib,io,unittest
ROOT=Path.cwd();os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',TORCH_HOME=str(ROOT/'cache/torch260_home'),CUDA_CACHE_PATH=str(ROOT/'cache/cuda_torch260'))
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'environments/E400_pyarrow20'))
import torch,numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E402_reader import Reader,materialize_train,minimum_steps,objective
from src.imaging.ctc_numpy import loss_gradient,greedy_decode,edit_distance
reg=load('data/metadata/E402_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E402_runtime_split_v2.json')['bindings']);assert sha(reg['source_path'])==reg['source_sha256'];start=time.perf_counter();torch.set_num_threads(1);torch.use_deterministic_algorithms(True);torch.manual_seed(402001);assert torch.__version__=='2.6.0+cu124'
R=Path('results/E402/v1');assert not R.exists();R.mkdir(parents=True);(R/'checkpoints').mkdir();(R/'raw_train_images').mkdir()
suite=unittest.defaultTestLoader.loadTestsFromNames(['tests.test_E402_reader','tests.test_E402_selection_v2']);test=unittest.TextTestRunner(verbosity=1).run(suite);assert test.wasSuccessful();torch.manual_seed(402001)
math=[]
for i,target in enumerate([[],[1],[1,1],[1,2],[2,1,2]]):
    a=np.random.default_rng(402001+i).normal(size=(5,4));x=torch.tensor(a,dtype=torch.float64,requires_grad=True);lp=x.log_softmax(1)[:,None,:];value=torch.nn.functional.ctc_loss(lp,torch.tensor(target,dtype=torch.int64),torch.tensor([5]),torch.tensor([len(target)]),reduction='sum',zero_infinity=False);value.backward();v,g=loss_gradient(a,target);delta=max(abs(float(value.detach())-v),float(np.max(np.abs(x.grad.numpy()-g))));assert delta<=1e-10;math.append(dict(case=i,target=target,loss=float(value.detach()),maximum_loss_gradient_difference=delta))
dump(R/'scientific_qualification.json',dict(status='pass',selector_model_fixtures=test.testsRun,CTC_cases=math,only_synthetic_before_source_extraction=True,torch_version=torch.__version__,numpy_version=np.__version__,python_version=sys.version))

a=np.zeros((2,4));x=torch.tensor(a,dtype=torch.float64,requires_grad=True);value=torch.nn.functional.ctc_loss(x.log_softmax(1)[:,None,:],torch.tensor([1,1]),torch.tensor([2]),torch.tensor([2]),reduction='sum',zero_infinity=False);assert torch.isinf(value)
try:loss_gradient(a,[1,1]);raise AssertionError('Expected infeasibility refusal')
except ValueError:pass
dump(R/'expected_infeasible_fixture.json',dict(status='pass',Torch_infinity_preserved=True,NumPy_refuses=True,zero_infinity_not_used=True))
print(dict(stage='synthetic_qualification',status='pass',fixture_count=test.testsRun,finite_CTC_cases=5,expected_infeasible_cases=1,seconds=time.perf_counter()-start),flush=True)
