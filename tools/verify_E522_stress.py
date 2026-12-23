from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import sys,math,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E522_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E522_output_binding_v1.json')['bindings']);o=Path('results/E522/v1');m=load(o/'frozen_fitted_model.json');external=load('results/E520/v1/external_scoring_segments.json');alphabet=sorted(set(''.join(r['scoring_text'] for r in external)));assert alphabet==m['alphabet'];codes={c:i for i,c in enumerate(alphabet)};end=len(alphabet);unknown=end+1;V=end+2;counts=defaultdict(Counter)
for r in external:
 events=[codes[c] for c in r['scoring_text']]+[end];padded=[-1]*5+events
 for i,event in enumerate(events):
  for n in range(6):counts[tuple(padded[5+i-n:5+i])][event]+=1
assert m['rows']==[dict(context=list(k),counts=[[v,n] for v,n in sorted(row.items())]) for k,row in sorted(counts.items())]
@lru_cache(maxsize=200000)
def probability(context,event):
 value=(counts[()].get(event,0)+.5)/(sum(counts[()].values())+.5*V)
 for n in range(1,len(context)+1):
  row=counts.get(context[-n:],{});value=(row.get(event,0)+5*value)/(sum(row.values())+5)
 return value
inp=load('results/E498/v1/case_0.json');truth=inp['input']['actual_observed_key'];keys=[(f'INFERRED_{i:02d}',k) for i,k in enumerate(inp['result']['solutions'])]+[('ORACLE_TRUTH',truth),('ORACLE_COUNTERMODEL',load('results/E500/v1/admissible_countermodels.json')[0]['full_key'])];rows=load(o/'candidate_and_order_control_inputs.json');spans=load('results/E520/v1/legacy_scoring_segments.json');assert len(rows)==93;assert [r['identity'] for r in rows[:82]]==[k for k,_ in keys]
for r,(identity,key) in zip(rows[:82],keys):
 assert r['key']==key;d=dict(key);assert set(d)==set(dict(truth)) and len(set(d.values()))==219;words=[''.join(d[u] for u in w) for w in inp['input']['encoded']];assert words==r['full_decoded_words'] and all(w in inp['input']['vocabulary'] for w in words)
 expected=[dict(line_index=s['line_index'],source_word_indices=s['source_word_indices'],words=[words[i] for i in s['source_word_indices']],text=' '.join(words[i] for i in s['source_word_indices'])) for s in spans];assert expected==r['scoring_segments'] and r['key_CP_cost']==sum(map(len,d.values())) and r['exact_word_occurrences']==sum(a==b for a,b in zip(words,inp['input']['actual_plaintext']))
oracle=rows[80]
for r,seed in zip(rows[82:],list(range(10))+['REVERSE']):
 assert r['identity']=='ORDER_CONTROL_'+str(seed)
 for a,b in zip(oracle['scoring_segments'],r['scoring_segments']):
  permutation=list(range(len(a['words'])))[::-1] if seed=='REVERSE' else sorted(range(len(a['words'])),key=lambda i:(hashlib.sha256(f"E522_SHUFFLE_V1\0{seed}\0{a['line_index']}\0{i}".encode('utf8')).hexdigest(),i));assert b['permutation']==permutation and b['words']==[a['words'][i] for i in permutation] and b['text']==' '.join(b['words']) and b['line_index']==a['line_index'] and Counter(b['text'])==Counter(a['text'])
saved=load(o/'all_scores.json');assert len(saved)==279;recomputed={};checked=0
for r in rows:
 for order in [0,2,5]:
  entry=next(s for s in saved if s['identity']==r['identity'] and s['order']==order);assert len(entry['segment_scores'])==52;values=[];events_total=0;unknown_total=0
  for segment,result in zip(r['scoring_segments'],entry['segment_scores']):
   text=segment['text'];events=[codes.get(c,unknown) for c in text]+[end];padded=[-1]*order+events;value=math.fsum(math.log(probability(tuple(padded[i:i+order]),c)) for i,c in enumerate(events));x=result['result'];assert result['line_index']==segment['line_index'] and x['events']==len(events) and x['codepoints']==len(text) and x['unknown_occurrences']==sum(c==unknown for c in events) and math.isclose(x['log_probability'],value,rel_tol=1e-12,abs_tol=1e-7) and math.isclose(x['mean_log_probability'],value/len(events),rel_tol=1e-12,abs_tol=1e-9);values.append(value);events_total+=len(events);unknown_total+=sum(c==unknown for c in events);checked+=1
  total=math.fsum(values);assert math.isclose(entry['total_log_probability'],total,rel_tol=1e-12,abs_tol=1e-7) and math.isclose(entry['mean_log_probability'],total/events_total,abs_tol=1e-9) and entry['total_events']==events_total and entry['unknown_occurrences']==unknown_total and entry['length_preference']==-events_total;recomputed[r['identity'],order]=entry
for rank in load(o/'rankings.json'):
 order=rank['order'];field=rank['field'];actual=recomputed['ORACLE_TRUTH',order][field];wrong=[recomputed[r['identity'],order] for r in rows[:82] if r['identity']!='ORACLE_TRUTH'];best=max(r[field] for r in wrong)
 assert rank['oracle_rank_min']==1+sum(r[field]>actual+1e-8 for r in wrong) and rank['oracle_strictly_best']==(actual>best+1e-8) and math.isclose(rank['oracle_minus_best_wrong'],actual-best,abs_tol=1e-7) and rank['best_wrong_identities']==[r['identity'] for r in wrong if abs(r[field]-best)<=1e-8]
for r in load(o/'missing_answer_controls.json'):
 subset=rows[:80] if r['subset']=='INFERRED_ONLY_80' else [x for x in rows[:82] if x['identity']!='ORACLE_TRUTH'];values=[recomputed[x['identity'],r['order']] for x in subset];best=max(x[r['field']] for x in values);assert r['raw_best_identities']==[x['identity'] for x in values if abs(x[r['field']]-best)<=1e-8] and not r['correct_key_present']
for r in load(o/'word_order_controls.json'):
 delta=recomputed['ORACLE_TRUTH',r['order']]['total_log_probability']-recomputed[r['identity'],r['order']]['total_log_probability'];assert math.isclose(r['original_minus_permuted_total'],delta,abs_tol=1e-7)
 if r['order']==0:assert abs(delta)<1e-8
dump(o/'independent_natural_probability_audit.json',dict(status='pass',natural_model_rows=len(m['rows']),identities=93,score_rows=279,segment_scores=checked,all_counts_and_readings_checked=True,all_rank_and_missing_controls_checked=True,independent_suffix_unwinding_arithmetic=True,no_native_or_protected_values=True,parity_unestablished=True))
