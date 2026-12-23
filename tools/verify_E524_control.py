from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import sys,math,hashlib,itertools,unicodedata,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E524_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E524_plan_binding_v1.json')['bindings']);verify_bindings(load('data/metadata/E524_output_binding_v1.json')['bindings']);o=Path('results/E524/v1');segments=load(o/'preserved_segment_inputs.json');byid={r['segment_index']:r for r in segments};folds=load(o/'frozen_fold_candidate_plan.json');assert len(folds)==6;checked=0
for fi,fold in enumerate(folds):
 group=fold['group_id'];training=[r for r in segments if r['group_id']!=group];evaluation=[r for r in segments if r['group_id']==group];assert fold['training_segment_ids']==[r['segment_index'] for r in training] and fold['evaluation_segment_ids']==[r['segment_index'] for r in evaluation];frequency=Counter(''.join(r['text'] for r in training));target=Counter(''.join(r['text'] for r in evaluation));letters=sorted(c for c,n in frequency.items() if n>=20 and target[c]>0 and unicodedata.category(c)[0]=='L');eligible=[]
 for a,b in itertools.combinations(letters,2):eligible.append(dict(pair=[a,b],selection_digest=hashlib.sha256(('E524_SWAP_SELECTION_V1\0'+group+'\0'+a+'\0'+b).encode('utf8')).hexdigest(),training_counts=[frequency[a],frequency[b]],evaluation_counts=[target[a],target[b]]))
 eligible.sort(key=lambda r:(r['selection_digest'],r['pair']));assert eligible==fold['eligible_pairs'] and eligible[:64]==fold['selected_pairs'];m=load(o/f'fold_{fi}_model.json');alphabet=sorted(frequency);assert m['alphabet']==alphabet;codes={c:i for i,c in enumerate(alphabet)};end=len(codes);unknown=end+1;V=end+2;counts=defaultdict(Counter)
 for r in training:
  events=[codes[c] for c in r['text']]+[end];padded=[-1]*5+events
  for j,c in enumerate(events):
   for width in range(6):counts[tuple(padded[5+j-width:5+j])][c]+=1
 assert m['rows']==[dict(context=list(k),counts=[[v,n] for v,n in sorted(row.items())]) for k,row in sorted(counts.items())]
 @lru_cache(maxsize=200000)
 def probability(context,event):
  value=(counts[()].get(event,0)+.5)/(sum(counts[()].values())+.5*V)
  for width in range(1,len(context)+1):
   row=counts.get(context[-width:],{});value=(row.get(event,0)+5*value)/(sum(row.values())+5)
  return value
 candidates=load(o/f'fold_{fi}_candidate_inputs.json');assert len(candidates)==1+len(fold['selected_pairs']);expected=[('ORACLE_TRUTH',None)]+[(f'SWAP_{i:02d}',r['pair']) for i,r in enumerate(fold['selected_pairs'])];saved=[json.loads(line) for line in gzip.decompress((o/f'fold_{fi}_segment_scores.jsonl.gz').read_bytes()).decode('utf8').splitlines()];assert len(saved)==len(candidates)*3*len(evaluation);ix={(r['identity'],r['order'],r['segment_index']):r['result'] for r in saved};assert len(ix)==len(saved);aggregates=load(o/f'fold_{fi}_aggregate_scores.json');assert len(aggregates)==len(candidates)*3
 for candidate,(identity,pair) in zip(candidates,expected):
  assert candidate['identity']==identity and candidate['pair']==pair;assert len(candidate['segments'])==len(evaluation)
  for s,original in zip(candidate['segments'],evaluation):
   mapping={} if pair is None else {ord(pair[0]):pair[1],ord(pair[1]):pair[0]};converted=original['text'].translate(mapping);assert s['segment_index']==original['segment_index'] and s['text']==converted and len(converted)==len(original['text'])
   if pair is not None:assert converted!=original['text'] or (pair[0] not in original['text'] and pair[1] not in original['text']);assert converted.translate(mapping)==original['text']
  for order in [0,2,5]:
   values=[];events_total=unknowns=0
   for s in candidate['segments']:
    events=[codes.get(c,unknown) for c in s['text']]+[end];padded=[-1]*order+events;value=math.fsum(math.log(probability(tuple(padded[j:j+order]),c)) for j,c in enumerate(events));r=ix[identity,order,s['segment_index']];assert r['events']==len(events) and math.isclose(r['log_probability'],value,abs_tol=1e-7,rel_tol=1e-12) and r['unknown_occurrences']==sum(c==unknown for c in events);values.append(value);events_total+=len(events);unknowns+=sum(c==unknown for c in events);checked+=1
   r=next(r for r in aggregates if r['identity']==identity and r['order']==order);total=math.fsum(values);assert math.isclose(r['total_log_probability'],total,abs_tol=1e-7,rel_tol=1e-12) and math.isclose(r['mean_log_probability'],total/events_total,abs_tol=1e-9) and r['total_events']==events_total and r['unknown_occurrences']==unknowns
 assert len({r['total_events'] for r in aggregates})==1
 for r in load(o/f'fold_{fi}_summary.json')['rankings']:
  if 'field' not in r:continue
  actual=next(x for x in aggregates if x['identity']=='ORACLE_TRUTH' and x['order']==r['order']);wrong=[x for x in aggregates if x['identity']!='ORACLE_TRUTH' and x['order']==r['order']];value=actual[r['field']];best=max(x[r['field']] for x in wrong);assert r['oracle_rank_min']==1+sum(x[r['field']]>value+1e-8 for x in wrong) and r['oracle_strictly_best']==(value>best+1e-8) and r['best_wrong']==[x['identity'] for x in wrong if abs(x[r['field']]-best)<=1e-8]
 print(dict(audited_fold=fi,segment_scores_checked=checked),flush=True)
dump(o/'independent_group_swap_audit.json',dict(status='pass',folds=6,segment_scores_checked=checked,all_counts_swaps_plans_and_rankings_checked=True,all_length_preferences_tied=True,independent_translate_and_suffix_arithmetic=True,not_fresh_validation=True,no_native_or_protected_values=True))
