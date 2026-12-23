from pathlib import Path
import sys,itertools,math
from fractions import Fraction
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E187_pair_helpers import case_rows
from src.statistics.literal_pair_allocation import counts,expected_counts,buckets
O=Path('results/E187/v1');r=load('data/metadata/E187_preregistration.json');assert sha(r['protocol'])==r['sha256'] and not (O/'summary.json').exists()
for p,h in {**r['code'],**r['inputs']}.items():assert sha(p)==h,p
results=[];total=0
for name,rows in case_rows().items():
 dump(O/(name+'_rows.json'),rows);observed=counts(rows)
 for scope in ('page','line'):
  strata=list(buckets(rows,scope).values());expected=expected_counts(rows,scope);ledgers=[]
  for choices in itertools.product(*(list(itertools.permutations(s)) for s in strata)):
   ids=list(range(len(rows)))
   for positions,donors in zip(strata,choices):
    for a,b in zip(positions,donors):ids[a]=b
   ledgers.append(dict(indices=ids,scores=counts(rows,ids)))
  exact={k:Fraction(sum(z['scores'][k] for z in ledgers),len(ledgers)) for k in ('all_pairs','adjacent')};pass_means={k:exact[k]==Fraction(expected[k]['numerator'],expected[k]['denominator']) for k in exact};invariant=all(z['scores']['all_pairs']==observed['all_pairs'] for z in ledgers) if scope=='line' else None;z=dict(case=name,scope=scope,allocations=len(ledgers),observed=observed,expected=expected,exhaustive_means={k:dict(numerator=v.numerator,denominator=v.denominator,value=float(v)) for k,v in exact.items()},mean_predictions=pass_means,line_all_pair_invariant=invariant,strata=strata,word_movable_slots=sum(len(s) for s in strata if len({rows[i]['token'] for i in s})>1));dump(O/(name+'_'+scope+'_allocations.json'),ledgers);results.append(z);total+=len(ledgers)
pred=dict(all_exact_means=all(all(z['mean_predictions'].values()) for z in results),line_all_pair_invariant=all(z['line_all_pair_invariant'] for z in results if z['scope']=='line'),between_line_positive=next(z for z in results if z['case']=='between_lines' and z['scope']=='page')['observed']['all_pairs']>next(z for z in results if z['case']=='between_lines' and z['scope']=='page')['expected']['all_pairs']['value'],within_line_suppression=next(z for z in results if z['case']=='mixed_lines' and z['scope']=='line')['observed']['adjacent']<next(z for z in results if z['case']=='mixed_lines' and z['scope']=='line')['expected']['adjacent']['value']);assert total==553;dump(O/'summary.json',dict(results=results,predictions=pred,all_predictions_pass=all(pred.values()),occurrence_allocations=total,mean_comparisons=24,source_free_only=True));print(dict(allocations=total,predictions=pred))
