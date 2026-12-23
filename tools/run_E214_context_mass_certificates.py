from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import sys
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz
from src.statistics.stream_mass_certificates import classify
O=Path('results/E214/v1')
def aggregate(rows):
 out=[]
 for key in sorted({tuple(r[x] for x in ('language','version','rate','kind','arm')) for r in rows}):
  rr=[r for r in rows if tuple(r[x] for x in ('language','version','rate','kind','arm'))==key];c=Counter(r['category'] for r in rr)
  out.append(dict(zip(('language','version','rate','kind','arm'),key),messages=len(rr),categories=dict(sorted(c.items())),majority=sum(r['truth_unique_mass_maximizer_certified'] for r in rr),half=sum(r['truth_at_least_half'] for r in rr),equal_mass=sum(r['truth_selected_mass_equal'] for r in rr),length_delta=sum(r['decoded_length_delta'] for r in rr)))
 return out
if __name__=='__main__':
 reg=load('data/metadata/E214_preregistration.json')
 for p,h in {**reg['code'],**reg['inputs']}.items():assert sha(p)==h
 assert sha(reg['protocol'])==reg['sha256'] and not (O/'rows.json').exists()
 messages=readgz('results/E212/v2/messages.jsonl.gz');rows=[]
 for f in sorted(Path('results/E212/v2/units').glob('*.json')):
  for j,z in enumerate(load(f)):
   msg=messages[z['message_index']];r=z['result'];same=r['selected_plaintext']==msg['truth'];assert same==z['exact']
   cert=classify(F(*r['total_weight']),F(*z['known_truth_weight']),F(*r['selected_stream_weight']),F(*r['best_path_weight']),same)
   rows.append(dict(unit=z['unit'],arm_index=j,message_index=z['message_index'],source_path=f.as_posix(),**{x:z[x] for x in ('language','version','rate','kind','arm')},decoded_length_delta=z['decoded_length']-z['target_length'],**cert))
 assert len(rows)==1504;strata=aggregate(rows);assert len(strata)==64
 primary=all(z['categories'].get('score_defect',0)>0 for z in strata if z['kind']=='natural' and z['rate']=='0.03' and z['arm']=='MATCHING_BIGRAM')
 dump(O/'rows.json',rows);dump(O/'strata.json',strata);dump(O/'summary.json',dict(outputs=len(rows),strata=len(strata),categories=dict(Counter(z['category'] for z in rows)),truth_majority_certificates=sum(z['truth_unique_mass_maximizer_certified'] for z in rows),primary_score_defect_each_matching_source_version=primary,all_consistency_conditions=True,adaptive_fixed_E212_FIT_only=True,not_original_encoder_likelihood_or_semantic_confidence=True));print(load(O/'summary.json'))