from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.run_E229_joint_key_parse import BOOK,profiles
from tools.E239_partial_key_helpers import partials,SEARCH_SETTINGS,OBJECTIVES
from src.statistics.compiled_channel_key import CompiledChannelKey
from src.statistics.partial_channel_key_bound import PartialChannelKeyBound
O=Path('results/E239/v1');reg=load('data/metadata/E239_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();P={name:(start,pair,tri) for name,start,pair,tri in profiles()};ps=partials();begin=time.perf_counter();index=0
for file in sorted(Path('results/E229/v1/units').glob('*.json')):
    old=load(file);start,pair,tri=P[old['profile']];g=CompiledChannelKey(BOOK,start,pair,F(*old['rate']),old['streams'],tri if old['order']==3 else None);b=PartialChannelKeyBound(g)
    bounds=[b.evaluate(p) for p in ps];searches=[b.search(o,width=w,cap=c) for o in OBJECTIVES for w,c in SEARCH_SETTINGS]
    dump(O/'units'/file.name,dict(index=old['index'],bounds=serialize(bounds),searches=serialize(searches)));index+=1
    if index%100==0:dump(O/'progress.json',dict(instances=index,bound_records=index*34,searches=index*6,seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
    if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(instances=index,gates_not_scored=True));sys.exit(2)
assert index==2070;dump(O/'execution.json',dict(instances=index,bound_records=index*34,searches=index*6,seconds=time.perf_counter()-begin,no_source_or_native_text=True));print(load(O/'execution.json'))
