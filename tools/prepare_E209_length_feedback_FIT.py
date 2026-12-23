from pathlib import Path
import ast

def write(p,s):
 q=Path(p);assert not q.exists();ast.parse(s);q.write_text(s,encoding='utf8')
write('tools/E209_length_FIT_helpers.py','''"""Same sealed historical practice views, fixed zero/count objectives."""
from tools.E191_pixel_FIT_helpers import historical_rows,background_rows,key_array,tensor_inputs as old_tensor
from src.imaging.context_pixel_reader import ContextPixelReader
ARMS={'paired_zero':'zero','mispaired_zero':'zero','paired_length':'length','mispaired_length':'length'}
WEIGHTS={'zero':0.,'length':.25}
def tensor_inputs(kind,view,device='cuda'):return old_tensor('pixel',view,device)
def models():return {a:ContextPixelReader('wide',191003).cuda() for a in ARMS}
''')
s=Path('tools/run_E198_context_FIT_learning.py').read_text(encoding='utf-8-sig').replace('E198','E209').replace('tools.E209_context_FIT_helpers','tools.E209_length_FIT_helpers').replace('ARMS,historical_rows','ARMS,WEIGHTS,historical_rows').replace('from src.imaging.local_pixel_reader import update,optimizer','from src.imaging.local_pixel_reader import optimizer\nfrom src.imaging.expected_length_update import update_length');s=s.replace("('near','wide')","('zero','length')").replace('_near','_zero').replace('_wide','_length');s=s.replace('value,norm=update(M[arm],A[arm],tensor,target)','value,norm=update_length(M[arm],A[arm],tensor,target,WEIGHTS[kind])');s=s.replace('near_span=7,wide_span=15,','fixed_span=15,zero_weight=0.,length_weight=.25,').replace('primary_context_improvement_pass','primary_count_feedback_improvement_pass');write('tools/run_E209_length_feedback_FIT.py',s)
s=Path('tools/verify_E198_context_FIT_learning.py').read_text(encoding='utf-8-sig').replace('E198','E209').replace("'Ran 55 tests'","'Ran 81 tests'").replace('fixture_tests=55','fixture_tests=81');s=s.replace('from src.imaging.context_pixel_replay import seed_parameters,replay_context_update','from src.imaging.context_pixel_replay import seed_parameters\nfrom src.imaging.expected_length_replay_v2 import replay_length_update');s=s.replace("('near','wide')","('zero','length')").replace('_near','_zero').replace('_wide','_length');s=s.replace("arms={'paired_zero':'near','mispaired_zero':'near','paired_length':'wide','mispaired_length':'wide'}","arms={'paired_zero':'zero','mispaired_zero':'zero','paired_length':'length','mispaired_length':'length'}");s=s.replace('value,norm=replay_context_update(kind,X,P[arm],A[arm],target)','value,norm=replay_length_update(X,P[arm],A[arm],target,0. if kind==\'zero\' else .25)');s=s.replace('functional_context(kind,tensor(kind,','functional_context(\'wide\',tensor(kind,');s=s.replace('near_span=7,wide_span=15,','fixed_span=15,zero_weight=0.,length_weight=.25,').replace('primary_context_improvement_pass','primary_count_feedback_improvement_pass');a=s.index("oldO=Path('results/E191/v1')");b=s.index("dump(O/'validation.json'",a);extra='''oldO=Path('results/E198/v1');baseline_updates=0
with gzip.open(O/'updates.jsonl.gz','rt',encoding='utf8') as f:new=[json.loads(x) for x in f if '_zero' in json.loads(x)['arm']]
with gzip.open(oldO/'updates.jsonl.gz','rt',encoding='utf8') as f:old=[json.loads(x) for x in f if '_wide' in json.loads(x)['arm']]
assert len(new)==len(old)==76800
for a,b in zip(new,old):
 b={**b,'arm':b['arm'].replace('_wide','_zero',1)};assert a==b;baseline_updates+=1
for n in range(0,601,20):
 with np.load(O/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as a,np.load(oldO/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as b:
  for k in a.files:
   if '_zero_' in k:np.testing.assert_array_equal(a[k],b[k.replace('_zero_','_wide_',1)])
with np.load(O/'endpoint_emissions.npz',allow_pickle=False) as a,np.load(oldO/'endpoint_emissions.npz',allow_pickle=False) as b:
 for k in a.files:
  if '_zero__' in k:np.testing.assert_array_equal(a[k],b[k.replace('_zero__','_wide__',1)])
''';s=s[:a]+extra+s[b:];s=s.replace('bit_exact_E191_zero_reproduction','bit_exact_E198_zero_reproduction').replace('shared_Torch_primitives_and_Adam=True,','shared_Torch_primitives_and_Adam=True,shared_qualified_count_arithmetic_and_two_transfer_graph=True,');write('tools/verify_E209_length_feedback_FIT.py',s);print('E209 prepared/unregistered/unrun')
