from pathlib import Path
import sys,time,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E269_control_spec import encode
from tools.E320_hidden_key_reference import reference_table,draws
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();reg=load('data/metadata/E320_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'] and check_guard('E319_independent_literal_map_output_view_v1')['worker_returncode']==0;R=Path('results/E320/v1');assert not R.exists();R.mkdir(parents=True);table=reference_table();blind=[];answers=[]
for si in range(2):
 for mi in range(2):
  for seed in (701,702,703):
   world=f'W{len(blind):02d}';sample=draws(table[si*2+mi]['conditional'],10000*si+1000*mi+seed);blind.append(dict(world=world,training=sample[:64],heldout=sample[64:]));answers.append(dict(world=world,base_profile=si,key=mi,seed=10000*si+1000*mi+seed,observable_class=(si,mi)))
dump(R/'blind_input.json',blind);dump(R/'answers.json',encode(answers));dump(R/'generator_binding.json',dict(registration_sha256=sha('data/metadata/E320_preregistration.json'),blind_sha256=sha(R/'blind_input.json'),answers_sha256=sha(R/'answers.json'),worlds=12,seconds=time.perf_counter()-T,heldout_closed=True));print('12 artificial worlds generated; answerfile separate from decoder')
