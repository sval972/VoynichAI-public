from pathlib import Path
from fractions import Fraction as F
from itertools import permutations
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.run_E229_joint_key_parse import BOOK,profiles
from src.statistics.compiled_channel_key import CompiledChannelKey
from src.statistics.alternating_channel_key import search
O=Path('results/E232/v1');reg=load('data/metadata/E232_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();begin=time.perf_counter();P={name:(start,pair,tri) for name,start,pair,tri in profiles()};keys=list(permutations(range(3)));index=0
for file in sorted(Path('results/E229/v1/units').glob('*.json')):
    old=load(file);start,pair,tri=P[old['profile']];g=CompiledChannelKey(BOOK,start,pair,F(*old['rate']),old['streams'],tri if old['order']==3 else None);trials=[search(g,k,20) for k in keys]
    dump(O/'units'/file.name,dict(index=old['index'],searches=serialize(trials)));index+=1
    if index%100==0:dump(O/'progress.json',dict(instances=index,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(instances=index,gates_not_scored=True));sys.exit(2)
assert index==2070;dump(O/'execution.json',dict(instances=index,searches=12420,seconds=time.perf_counter()-begin));print(load(O/'execution.json'))
