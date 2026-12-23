from pathlib import Path
from itertools import product
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from src.statistics.fixed_rule_drift import WORDS,INITIALS,TRANSITION,EMISSION,encode,decode,state,mean_state,statistics
O=Path('results/E224/v1');reg=load('data/metadata/E224_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'position_rows.json').exists();begin=time.perf_counter();packets=[]
for n in range(5):
    for packet in product(range(5),repeat=n):
        encoded=encode(packet);decoded=decode(encoded);packets.append(dict(packet=list(packet),encoded=encoded,decoded=decoded,exact=decoded==list(packet)))
assert len(packets)==781;dump(O/'packets.json',packets);positions=[];prefixes=[]
for alias in ('original','swapped'):
    words=WORDS if alias=='original' else tuple(w.translate(str.maketrans('ab','ba')) for w in WORDS)
    for name,initial in INITIALS.items():
        for n in [*range(13),100,1000]:positions.append(dict(alphabet=alias,initial=name,time=n,result=serialize(statistics(state(initial,n),words))))
        for N in [*range(1,13),100,1000]:prefixes.append(dict(alphabet=alias,initial=name,prefix_length=N,result=serialize(statistics(mean_state(initial,N),words))))
assert len(positions)==60 and len(prefixes)==56;dump(O/'position_rows.json',positions);dump(O/'prefix_rows.json',prefixes)
dump(O/'fixed_model.json',serialize(dict(words=list(WORDS),transitions=TRANSITION,emissions=EMISSION,initials=INITIALS,time_homogeneous=True,lossless_payload_not_natural_language=True)))
dump(O/'execution.json',dict(packets=781,positions=60,prefixes=56,seconds=time.perf_counter()-begin,source_free=True));print(load(O/'execution.json'))
