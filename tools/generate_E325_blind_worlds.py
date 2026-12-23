from pathlib import Path
import sys,time,platform
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.E325_control_spec import profiles,SEEDS,TRAIN,draw
from tools.research_checkpoint_helpers import check_guard
from tools.E282_process_memory import memory
T=time.perf_counter();reg=load('data/metadata/E325_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];check_guard('E324_independent_four_letter_alias_v1')
R=Path('results/E325/v1');assert not R.exists();R.mkdir(parents=True)
train=[];held=[];answers=[]
for hi,row in enumerate(profiles()):
    for seedbase in SEEDS:
        world=f'W{len(train):03d}';seed=100000*hi+seedbase;samples=draw(row,seed)
        train.append(dict(world=world,training=samples[:TRAIN]))
        held.append(dict(world=world,heldout=samples[TRAIN:]))
        answers.append(dict(world=world,observable_class=hi,seed=seed))
for name,records in (('blind_training',train),('heldout',held),('answers',answers)):dump(R/(name+'.json'),records)
elapsed=time.perf_counter()-T;mem=memory();dump(R/'generator_binding.json',dict(registration_sha256=sha('data/metadata/E325_preregistration.json'),hashes={n:sha(R/(n+'.json')) for n in ('blind_training','heldout','answers')},worlds=96,draws=24576,seconds=elapsed,memory=mem,operational=elapsed<=300 and mem['peak_working_set_bytes']<512*2**20));print('96 artificial worlds generated; training, heldout and answers separated')
