from pathlib import Path
import ast

def write(p,t):
 q=Path(p);assert not q.exists(),p;q.write_text(t,encoding='utf8')
write('tools/E198_context_FIT_helpers.py','''"""E198 same historical FIT views/labels, new matched horizontal context."""
from tools.E191_pixel_FIT_helpers import historical_rows,background_rows,key_array,tensor_inputs as old_tensor
from src.imaging.context_pixel_reader import ContextPixelReader
ARMS={'paired_near':'near','mispaired_near':'near','paired_wide':'wide','mispaired_wide':'wide'}
def tensor_inputs(context,view,device='cuda'):return old_tensor('pixel',view,device)
def models():return {a:ContextPixelReader(context,191003).cuda() for a,context in ARMS.items()}
''')
t=Path('tools/run_E191_pixel_FIT_learning.py').read_text(encoding='utf-8-sig').replace('E191','E198');t=t.replace('from tools.E198_pixel_FIT_helpers','from tools.E198_context_FIT_helpers').replace("('coarse','pixel')","('near','wide')");t=t.replace("fit=all(get('paired_'+kind,'beam32',g)['CER']<=.5 for kind in ('near','wide') for g in groups)","fit=all(get('paired_wide','beam32',g)['CER']<=.5 for g in groups)");t=t.replace("refusal=all(get('paired_'+kind,m,g)['nonempty_outputs']==0 for kind in ('near','wide') for m in ('greedy','beam32') for g in backgrounds)","refusal=all(get('paired_wide',m,g)['nonempty_outputs']==0 for m in ('greedy','beam32') for g in backgrounds);improvement=all(get('paired_wide','beam32',g)['CER']<get('paired_near','beam32',g)['CER'] for g in groups)");t=t.replace('joint_engineering_pass=correspondence and fit and refusal,','primary_context_improvement_pass=improvement,joint_engineering_pass=correspondence and fit and refusal and improvement,parameter_count_per_arm=7696,initial_seed=191003,near_span=7,wide_span=15,');t=t.replace('fresh four-arm FIT learning','same-parameter horizontal-context four-arm FIT learning');write('tools/run_E198_context_FIT_learning.py',t)
t=Path('tools/verify_E191_pixel_FIT_learning.py').read_text(encoding='utf-8-sig').replace('E191','E198');t=t.replace('from src.imaging.local_pixel_reader import LocalReader','from src.imaging.context_pixel_replay import seed_parameters,replay_context_update').replace('from src.imaging.local_pixel_replay import functional,replay_update','from src.imaging.context_pixel_reader import functional_context');t=t.replace("'Ran 45 tests'","'Ran 55 tests'").replace('fixture_tests=45','fixture_tests=55');t=t.replace("a=np.ascontiguousarray(view['X']) if kind=='coarse' else np.ascontiguousarray((1-view['reading'].astype(float)/255)[None,None])","a=np.ascontiguousarray((1-view['reading'].astype(float)/255)[None,None])");t=t.replace("('coarse','pixel')","('near','wide')");t=t.replace("arms={'paired_coarse':'coarse','mispaired_coarse':'coarse','paired_pixel':'pixel','mispaired_pixel':'pixel'}","arms={'paired_near':'near','mispaired_near':'near','paired_wide':'wide','mispaired_wide':'wide'}");t=t.replace("proto=LocalReader(kind,seed=191003);P[arm]={k:torch.nn.Parameter(p.detach().clone().cuda()) for k,p in proto.named_parameters()}","P[arm]={k:torch.nn.Parameter(torch.tensor(v,dtype=torch.float32,device='cuda')) for k,v in seed_parameters(191003).items()}");t=t.replace('replay_update(kind,','replay_context_update(kind,').replace('functional(kind,','functional_context(kind,');t=t.replace("fit=all(get('paired_'+kind,'beam32',g)['CER']<=.5 for kind in ('near','wide') for g in groups)","fit=all(get('paired_wide','beam32',g)['CER']<=.5 for g in groups)");t=t.replace("refusal=all(get('paired_'+kind,m,g)['nonempty_outputs']==0 for kind in ('near','wide') for m in ('greedy','beam32') for g in backgrounds)","refusal=all(get('paired_wide',m,g)['nonempty_outputs']==0 for m in ('greedy','beam32') for g in backgrounds);improvement=all(get('paired_wide','beam32',g)['CER']<get('paired_near','beam32',g)['CER'] for g in groups)");t=t.replace('joint_engineering_pass=correspondence and fit and refusal,','primary_context_improvement_pass=improvement,joint_engineering_pass=correspondence and fit and refusal and improvement,parameter_count_per_arm=7696,initial_seed=191003,near_span=7,wide_span=15,');t=t.replace('shared_Torch_primitives_Adam_and_seed_constructor=True','shared_Torch_primitives_and_Adam=True,independent_seed_generation=True');t=t.replace("if n%20==0:checkpoint(n);print(dict(round=n,updates=updates,checkpoints=checks,seconds=time.perf_counter()-start),flush=True)","if n%20==0:checkpoint(n);print(dict(round=n,updates=updates,checkpoints=checks,seconds=time.perf_counter()-start),flush=True)\n  if time.perf_counter()-start>=7200:dump(O/'verification_incomplete.json',dict(round=n,reason='fixed7200second replay cap',endpoint_verification_not_claimed=True));sys.exit(2)")
anchor="dump(O/'validation.json'";pos=t.index(anchor)
addition='''oldO=Path('results/E191/v1');baseline_updates=0
with gzip.open(O/'updates.jsonl.gz','rt',encoding='utf8') as f:new=[json.loads(x) for x in f if '_near' in json.loads(x)['arm']]
with gzip.open(oldO/'updates.jsonl.gz','rt',encoding='utf8') as f:old=[json.loads(x) for x in f if '_pixel' in json.loads(x)['arm']]
assert len(new)==len(old)==76800
for a,b in zip(new,old):
 b={**b,'arm':b['arm'].replace('_pixel','_near',1)};assert a==b;baseline_updates+=1
for n in range(0,601,20):
 with np.load(O/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as a,np.load(oldO/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as b:
  for k in a.files:
   if '_near_' in k:np.testing.assert_array_equal(a[k],b[k.replace('_near_','_pixel_',1)])
with np.load(O/'endpoint_emissions.npz',allow_pickle=False) as a,np.load(oldO/'endpoint_emissions.npz',allow_pickle=False) as b:
 for k in a.files:
  if '_near__' in k:np.testing.assert_array_equal(a[k],b[k.replace('_near__','_pixel__',1)])
'''
t=t[:pos]+addition+t[pos:];t=t.replace('independent_seed_generation=True,','independent_seed_generation=True,bit_exact_E191_near_reproduction_updates=baseline_updates,bit_exact_E191_near_reproduction_states=31,bit_exact_E191_near_reproduction_emissions=512,');write('tools/verify_E198_context_FIT_learning.py',t)
for p in ('tools/E198_context_FIT_helpers.py','tools/run_E198_context_FIT_learning.py','tools/verify_E198_context_FIT_learning.py'):ast.parse(Path(p).read_text(encoding='utf8'))
print('E198 implementation prepared; unregistered/unrun and pending E197 readiness')
