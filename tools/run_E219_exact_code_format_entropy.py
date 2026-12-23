from pathlib import Path
from fractions import Fraction as F
from itertools import permutations
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.run_E211_context_graph import serialize
from src.statistics.exact_positional_entropy import *
P=(F(0),F(1,5),F(1,4),F(1,3),F(1,2),F(2,3),F(3,4),F(4,5),F(1))
if __name__=='__main__':
 O=Path('results/E219/v1');reg=load('data/metadata/E219_preregistration.json')
 for p,h in {**reg['code'],**reg['inputs']}.items():assert sha(p)==h
 assert sha(reg['protocol'])==reg['sha256'] and not (O/'base.json').exists()
 begin=time.perf_counter();base=[];renamed=[]
 for p in P:
  for shuffle in (False,True):
   words=code_words(p,shuffle);index=len(base);result=measure(words);cyclic=cyclic_original(words) if not shuffle else None;source=entropy({'A':p,'B':1-p});base.append(dict(index=index,p=serialize(p),mode='within_word_shuffle' if shuffle else 'coded',word_distribution=serialize(words),measurement=serialize(result),original_IID_stream=serialize(cyclic),source_binary_entropy=serialize(source)))
   for target in permutations('qroab'):
    mapping=dict(zip('qroab',target));translation=str.maketrans(mapping);other={w.translate(translation):v for w,v in words.items()};renamed.append(dict(base_index=index,mapping=mapping,measurement=serialize(measure(other)),original_IID_stream=serialize(cyclic_original(other)) if not shuffle else None))
   dump(O/'progress.json',dict(base_cases=len(base),renamed_cases=len(renamed),seconds=time.perf_counter()-begin))
   if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(base_cases=len(base),gates_not_scored=True));sys.exit(2)
 assert len(base)==18 and len(renamed)==2160;dump(O/'base.json',base);dump(O/'renamed.json',renamed);dump(O/'execution.json',dict(base_cases=18,renamed_cases=2160,seconds=time.perf_counter()-begin,source_free=True));print(load(O/'execution.json'),flush=True)