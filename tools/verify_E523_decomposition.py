from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import sys,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E523_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E523_output_binding_v1.json')['bindings']);o=Path('results/E523/v1');m=load('results/E522/v1/frozen_fitted_model.json');codes={c:i for i,c in enumerate(m['alphabet'])};end=len(codes);unknown=end+1;V=end+2;counts={tuple(r['context']):dict(r['counts']) for r in m['rows']}
@lru_cache(maxsize=200000)
def prob(context,event):
 value=(counts[()].get(event,0)+.5)/(sum(counts[()].values())+.5*V)
 for n in range(1,len(context)+1):
  row=counts.get(context[-n:],{});value=(row.get(event,0)+5*value)/(sum(row.values())+5)
 return value
def allocation(r,order):
 output={}
 for segment in r['scoring_segments']:
  events=[];owners=[]
  for wi,word in enumerate(segment['words']):
   events.extend(codes.get(c,unknown) for c in word);owners.extend([wi]*len(word));events.append(codes.get(' ',unknown) if wi<len(segment['words'])-1 else end);owners.append(wi)
  padded=[-1]*order+events;values=defaultdict(list);support=defaultdict(Counter)
  for j,(event,owner) in enumerate(zip(events,owners)):
   context=tuple(padded[j:j+order]);row=counts.get(context);label='UNSEEN_CONTEXT' if row is None else 'SEEN_CONTEXT_AND_EVENT' if row.get(event,0)>0 else 'SEEN_CONTEXT_UNSEEN_EVENT';support[owner][label]+=1;values[owner].append(math.log(prob(context,event)))
  for wi,(i,word) in enumerate(zip(segment['source_word_indices'],segment['words'])):output[i]=dict(word_index=wi,word=word,word_codepoints=len(word),events=len(values[wi]),log_probability=math.fsum(values[wi]),support={k:support[wi][k] for k in ['SEEN_CONTEXT_AND_EVENT','SEEN_CONTEXT_UNSEEN_EVENT','UNSEEN_CONTEXT']})
 return output
rows=load('results/E522/v1/candidate_and_order_control_inputs.json')[:82];truth={n:allocation(rows[80],n) for n in [0,2,5]};saved=load(o/'all_slot_decompositions.json');assert len(saved)==246;checked=0
for candidate in rows:
 for order in [0,2,5]:
  result=next(r for r in saved if r['identity']==candidate['identity'] and r['order']==order);allocated=allocation(candidate,order);expected=[];changed=[];unchanged=[]
  for i in sorted(truth[order]):
   a=truth[order][i];b=allocated[i];delta=a['log_probability']-b['log_probability'];is_changed=a['word']!=b['word'];(changed if is_changed else unchanged).append(delta);checked+=1
   if is_changed or abs(delta)>1e-12:expected.append(dict(source_word_index=i,word_changed=is_changed,actual=a,candidate=b,actual_minus_candidate=delta))
  assert len(result['differing_slots'])==len(expected)
  for a,b in zip(expected,result['differing_slots']):
   assert a['source_word_index']==b['source_word_index'] and a['word_changed']==b['word_changed']
   for key in ['actual','candidate']:
    for field in ['word_index','word','word_codepoints','events','support']:assert a[key][field]==b[key][field]
    assert math.isclose(a[key]['log_probability'],b[key]['log_probability'],abs_tol=1e-9)
   assert math.isclose(a['actual_minus_candidate'],b['actual_minus_candidate'],abs_tol=1e-9)
  assert math.isclose(result['changed_word_delta'],math.fsum(changed),abs_tol=1e-7) and math.isclose(result['unchanged_word_delta'],math.fsum(unchanged),abs_tol=1e-7) and math.isclose(result['actual_minus_candidate'],math.fsum(changed+unchanged),abs_tol=1e-7)
dump(o/'independent_event_slot_audit.json',dict(status='pass',allocations_checked=checked,identity_orders=246,source_model_and_scores_unchanged=True,event_ownership_and_support_independently_checked=True,exploratory_not_confirmation=True))
