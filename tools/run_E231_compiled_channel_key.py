from pathlib import Path
from fractions import Fraction as F
from itertools import permutations
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from tools.run_E229_joint_key_parse import BOOK,profiles,questions
from tools.E228_full_cipher_helpers import models
from src.statistics.compiled_channel_key import CompiledChannelKey
O=Path('results/E231/v1');reg=load('data/metadata/E231_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'units').exists();(O/'units').mkdir();begin=time.perf_counter();P={name:(start,pair,tri) for name,start,pair,tri in profiles()};keys=list(permutations(range(3)));index=0
for file in sorted(Path('results/E229/v1/units').glob('*.json')):
    old=load(file);start,pair,tri=P[old['profile']];g=CompiledChannelKey(BOOK,start,pair,F(*old['rate']),old['streams'],tri if old['order']==3 else None)
    evaluations=[g.evaluate(k) for k in keys];searches={objective:[g.search(k,objective,20) for k in keys] for objective in ('total_mass','best_path_product')}
    dump(O/'units'/file.name,dict(index=old['index'],key_evaluations=serialize(evaluations),searches=serialize(searches),compiled_features=len(g.features),compiled_reachable_states=sum(sum(len(r) for r in c['reach']) for c in g.compiled)));index+=1
    if index%100==0:dump(O/'progress.json',dict(stage='toy',instances=index,seconds=time.perf_counter()-begin))
    if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(stage='toy',gates_not_scored=True));sys.exit(2)
assert index==2070;source=[];swaps=[];seen=set();gs=models()
for file in sorted(Path('results/E228/v1/units').glob('*.json')):
    for old in load(file):
        m=gs[old['candidate_model'],old['rate']];g=CompiledChannelKey(m.reader.book,m.start,m.transition,m.rate,[old['result']['tokens']],m.trigrams);key=list(range(23));source.append(dict(source_file=file.as_posix(),case_id=old['case_id'],arm=old['arm'],result=serialize(g.evaluate(key)['records'][0])))
        family=(old['language'],old['rate'])
        if old['kind']=='natural' and old['arm']=='MATCHING_TRIGRAM' and family not in seen:
            seen.add(family)
            for pair in (None,(0,1),(11,12),(0,22)):
                key=list(range(23))
                if pair is not None:a,b=pair;key[a],key[b]=key[b],key[a]
                swaps.append(dict(source_file=file.as_posix(),case_id=old['case_id'],arm=old['arm'],candidate_model=old['candidate_model'],rate=old['rate'],key=key,pair=pair,result=serialize(g.evaluate(key)['records'][0])))
    if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(stage='source',gates_not_scored=True));sys.exit(2)
assert len(source)==64 and len(swaps)==16;dump(O/'source.json',source);dump(O/'source_swaps.json',swaps);dump(O/'execution.json',dict(instances=2070,key_evaluations=12420,searches=24840,source_identity=64,source_key_maps=16,seconds=time.perf_counter()-begin));print(load(O/'execution.json'))
