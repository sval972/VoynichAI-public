from pathlib import Path
from collections import Counter,defaultdict
import sys,math,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E521_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E521_output_binding_v1.json')['bindings']);cases=load('results/E521/v1/finite_cases.json');assert len(cases)==147;normalized=0;scores=0
expected_tests=[''.join(c) for n in range(5) for c in itertools.product('ab',repeat=n)]+['?','a?','\x00'];assert [(c['training'],c['model']['max_order']) for c in cases]==[(list(pair),order) for pair in itertools.product(p['training_strings'],repeat=2) for order in p['orders']]
for case in cases:
 m=case['model'];alphabet=sorted(set(''.join(case['training'])));assert m['alphabet']==alphabet;codes={c:i for i,c in enumerate(alphabet)};end=len(alphabet);unknown=end+1;V=end+2;order=m['max_order'];counts=defaultdict(Counter)
 for text in case['training']:
  events=[codes[c] for c in text]+[end];padded=[-1]*order+events
  for i,event in enumerate(events):
   for n in range(order+1):counts[tuple(padded[order+i-n:order+i])][event]+=1
 assert m['rows']==[dict(context=list(k),counts=[[v,n] for v,n in sorted(row.items())]) for k,row in sorted(counts.items())]
 def probability(context,event):
  row=counts.get(tuple(context),{});total=sum(row.values())
  if not context:return (row.get(event,0)+.5)/(total+.5*V)
  return (row.get(event,0)+5*probability(context[1:],event))/(total+5)
 for context in list(counts)+[tuple([unknown]*n) for n in range(order+1)]:
  assert math.isclose(sum(probability(context,c) for c in range(V)),1,rel_tol=1e-12,abs_tol=1e-12);normalized+=1
 assert [s['text'] for s in case['scores']]==expected_tests
 for row in case['scores']:
  text=row['text'];events=[codes.get(c,unknown) for c in text]+[end];padded=[-1]*order+events;value=math.fsum(math.log(probability(tuple(padded[i:i+order]),event)) for i,event in enumerate(events));r=row['result']
  assert r['events']==len(events) and r['codepoints']==len(text) and r['unknown_occurrences']==sum(c==unknown for c in events) and math.isclose(r['log_probability'],value,abs_tol=1e-10,rel_tol=1e-12) and math.isclose(r['mean_log_probability'],value/len(events),abs_tol=1e-10,rel_tol=1e-12);scores+=1
dump(Path('results/E521/v1/independent_event_probability_audit.json'),dict(status='pass',models=147,scores=scores,normalized_contexts=normalized,independent_full_event_count_and_recursion=True,no_natural_inputs=True))
