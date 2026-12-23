from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from src.statistics.length_scaling_certificates import compare
O=Path('results/E234/v1');reg=load('data/metadata/E234_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'rows.json').exists();begin=time.perf_counter();rows=[]
for file in sorted(Path('results/E228/v1/units').glob('*.json')):
    for old in load(file):
        T=F(*old['known_truth_weight']);S=F(*old['result']['selected_stream_weight']);Nt=old['target_length'];Ns=old['decoded_length'];base=compare(T,S,Nt,Ns,F(1))['relation']
        for scale in (F(1,23),F(1),F(23)):
            z={k:old[k] for k in ('case_id','language','kind','rate','arm','exact','edit_errors')};z.update(source_file=file.as_posix(),truth_length=Nt,selected_length=Ns,per_letter=serialize(scale),base_relation=base,comparison=serialize(compare(T,S,Nt,Ns,scale)));rows.append(z)
assert len(rows)==192;dump(O/'rows.json',rows);dump(O/'execution.json',dict(frozen_candidates=64,comparisons=192,seconds=time.perf_counter()-begin,no_new_parse_or_search=True));print(load(O/'execution.json'))
