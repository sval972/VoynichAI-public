from pathlib import Path
from datetime import datetime,timezone
from itertools import permutations
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,load,sha
def transform(token,level):
 result=token;steps=[]
 if level in ['L1','L2'] and len(result)==5 and result[0] in ['p','t']:
  steps.append(dict(rule='discard_predeclared_first_unit',discarded=result[0]));result=result[1:]
 if level=='L2' and result.endswith('m'):
  result=result[:-1]+'r';steps.append(dict(rule='assume_final_m_coalesces_to_r'))
 return result,steps
def compatible(a,b):
 if len(a)!=len(b):return False
 return all((a[i]==a[j])==(b[i]==b[j]) for i in range(len(a)) for j in range(len(a)))
def run():
 reg=load('data/metadata/E125_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 OUT=Path('results/E125/v1');assert not OUT.exists();OUT.mkdir(parents=True);rows=[]
 for r in load('results/E123/v1/targets.json'):
  for candidate in reg['candidates']:
   for level in reg['levels']:
    value,steps=transform(r['full_segment'],level)
    for direction in reg['directions']:
     observed=value if direction=='forward' else value[::-1]
     rows.append(dict(source=r['source_id'],target=r['target'],full_original=r['full_segment'],candidate=candidate,level=level,direction=direction,transformed=value,compared_observed=observed,assumed_steps=steps,compatible=compatible(observed,candidate)))
 perms=[]
 for candidate in reg['candidates']:
  distinct=sorted({''.join(p) for p in permutations(candidate)});perms.append(dict(candidate=candidate,permutations=[dict(value=p,alternating=compatible(p,'ABAB')) for p in distinct],distinct_permutations=len(distinct),alternating=sum(compatible(p,'ABAB') for p in distinct),grouped_sorted=''.join(sorted(candidate)),sorted_alternating=compatible(''.join(sorted(candidate)),'ABAB')))
 source=reg['toy_source'];target=reg['toy_target'];matching=[]
 for p in permutations(target):
  mapping=dict(zip(source,p))
  if mapping['o']=='A' and mapping['r']=='B':matching.append(''.join(p))
 dump(OUT/'decisions.json',rows);dump(OUT/'permutations.json',perms);dump(OUT/'toy_keys.json',dict(source=source,target=target,fixed={'o':'A','r':'B'},matching_keys=matching,count=len(matching),meaning='Toy mathematical key ambiguity only; raw m treated outside this toy alphabet by a declared variant rule, not accepted manuscript allography'))
 expected=all(r['compatible']==(r['level']=='L2' or (r['level']=='L1' and r['full_original'] in ['poror','toror'])) for r in rows)
 dump(OUT/'summary.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),runner_sha256=sha(__file__),prediction_pass=expected,decisions=len(rows),per_level={level:sum(r['compatible'] for r in rows if r['level']==level) for level in reg['levels']},decisions_per_level=60,all_candidates_and_directions_equal=True,toy_fixed_core_key_completions=len(matching),all_levels_are_predeclared_hypothetical_rules=True,main_holdout_used=False,sign_merge_accepted=False,phonetic_mapping=False,botanical_identity=False))
 print(load(OUT/'summary.json'))
if __name__=='__main__':run()

