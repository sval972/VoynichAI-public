from pathlib import Path
original=Path('tools/run_E402_cpu_pilot.py').read_text(encoding='utf8')
helper=Path('tools/E402_reader.py').read_text(encoding='utf8');pure=helper[helper.index('def selected_indices'):helper.index('class Reader')]
p=Path('tools/E402_selection_v2.py');assert not p.exists();p.write_text(pure,encoding='utf8')
prefix=original[:original.index('ledger=load(')].replace('import torch,numpy as np,pyarrow.parquet as pq','import torch,numpy as np')
prefix=prefix.replace("verify_bindings(reg['bindings']);assert", "verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E402_runtime_split_v2.json')['bindings']);assert")
prefix=prefix.replace("loadTestsFromName('tests.test_E402_reader')", "loadTestsFromNames(['tests.test_E402_reader','tests.test_E402_selection_v2'])")
prefix=prefix.replace("only_synthetic_before_source_extraction=True)", "only_synthetic_before_source_extraction=True,torch_version=torch.__version__,numpy_version=np.__version__,python_version=sys.version)")
extra="""
a=np.zeros((2,4));x=torch.tensor(a,dtype=torch.float64,requires_grad=True);value=torch.nn.functional.ctc_loss(x.log_softmax(1)[:,None,:],torch.tensor([1,1]),torch.tensor([2]),torch.tensor([2]),reduction='sum',zero_infinity=False);assert torch.isinf(value)
try:loss_gradient(a,[1,1]);raise AssertionError('Expected infeasibility refusal')
except ValueError:pass
dump(R/'expected_infeasible_fixture.json',dict(status='pass',Torch_infinity_preserved=True,NumPy_refuses=True,zero_infinity_not_used=True))
print(dict(stage='synthetic_qualification',status='pass',fixture_count=test.testsRun,finite_CTC_cases=5,expected_infeasible_cases=1,seconds=time.perf_counter()-start),flush=True)
"""
p=Path('tools/qualify_E402_cpu_reader_v2.py');assert not p.exists();p.write_text(prefix+extra,encoding='utf8')
head="""from pathlib import Path
from datetime import datetime,timezone
import sys,io,hashlib,time,unittest
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str(Path('environments/E400_pyarrow20').resolve()))
import numpy as np,pyarrow.parquet as pq
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E402_selection_v2 import materialize_train
reg=load('data/metadata/E402_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E402_runtime_split_v2.json')['bindings']);assert sha(reg['source_path'])==reg['source_sha256']
R=Path('results/E402/v1');assert load(R/'scientific_qualification.json')['status']=='pass' and load(R/'expected_infeasible_fixture.json')['status']=='pass';start=time.perf_counter()
assert not (R/'training_records.json').exists()
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E402_selection_v2'));assert test.wasSuccessful()
def minimum_steps(target):return len(target)+sum(a==b for a,b in zip(target,target[1:]))
"""
body=original[original.index('ledger=load('):original.index("assert all(z['status']=='READY' for z in records[:4])")]
tail="""dump(R/'extraction_stage.json',dict(status='pass',python_version=sys.version,numpy_version=np.__version__,TRAIN_materialized=32,protected_materialized=0,seconds=time.perf_counter()-start))
print(dict(stage='TRAIN_extraction',rows=32,ready=sum(z['status']=='READY' for z in records),protected_materialized=0,seconds=time.perf_counter()-start),flush=True)
"""
p=Path('tools/extract_E402_train_values_v2.py');assert not p.exists();p.write_text(head+body+tail,encoding='utf8')
head=original[:original.index("R=Path('results/E402/v1')")].replace('import torch,numpy as np,pyarrow.parquet as pq','import torch,numpy as np')
head=head.replace("verify_bindings(reg['bindings']);assert", "verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E402_runtime_split_v2.json')['bindings']);assert")
head+="""R=Path('results/E402/v1');assert load(R/'scientific_qualification.json')['status']=='pass' and load(R/'extraction_stage.json')['status']=='pass';assert not (R/'summary.json').exists()
records=load(R/'training_records.json');alphabet=load(R/'alphabet.json');views=dict(np.load(R/'training_views.npz'));assert len(records)==32
"""
body=original[original.index("assert all(z['status']=='READY' for z in records[:4])"):]
p=Path('tools/train_E402_cpu_reader_v2.py');assert not p.exists();p.write_text(head+body,encoding='utf8')
print('E402 v2 stages prepared without changing original settings')
