"""Bounded source-free counts and deterministic feasible wrong-target assignments."""
from src.imaging.qualified_lines import ctc_minimum_steps

def parameter_count32(inputs,hidden):
 if type(inputs) is not int or type(hidden) is not int or not 2<=inputs<=256 or not 1<=hidden<=128:raise ValueError('Bounded export32 dimensions required')
 return inputs*hidden+(hidden+1)*32

def feasible_donors(groups,rows):
 keys=[k for g in sorted(groups) for k in groups[g]]
 if not groups or len(keys)!=len(set(keys)) or set(keys)!=set(rows) or any(len(v)<2 or len(v)>1000 for v in groups.values()):raise ValueError('Distinct bounded documentary groups required')
 for key,row in rows.items():
  T=row['T'];target=row['target_labels']
  if type(T) is not int or not 1<=T<=512 or not target or any(type(n) is not int or not 1<=n<32 for n in target) or ctc_minimum_steps(target)>T:raise ValueError('Qualified literal recipient target required')
 result={};offsets={}
 for group,values in sorted(groups.items()):
  for i,key in enumerate(values):
   for offset in range(1,len(values)):
    candidate=values[(i+offset)%len(values)]
    if rows[candidate]['target_labels']!=rows[key]['target_labels'] and ctc_minimum_steps(rows[candidate]['target_labels'])<=rows[key]['T']:
     result[key]=candidate;offsets[key]=offset;break
   else:raise ValueError('No feasible distinct target donor for '+key)
 return result,offsets
