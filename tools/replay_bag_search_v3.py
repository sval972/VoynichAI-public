"""Independent string-bag replay adapted from sealed E066 verifier, no radix arithmetic."""
import random,math,itertools
from collections import Counter
def replay(request,results):
 alphabet=request['alphabet'];k=len(alphabet);vi=request['view_index'];lex={''.join(sorted(r['word'])) for r in request['fit_words']};fit={r['word']:r['count'] for r in request['fit_words']};proposal_checks=greedy_checks=accepted_checks=type_checks=rejected_draws=0
 bags=[r['counts'] for r in request['cipher_bags']];weights=[r['weight'] for r in request['cipher_bags']];pairs=[p for p in itertools.combinations(range(k),2) if request['partition'] is None or ((p[0] in request['partition']['cipher'])==(p[1] in request['partition']['cipher']))];columns=[[dict(bag).get(i,0) for bag in bags] for i in range(k)];affected={p:[i for i,(a,b) in enumerate(zip(columns[p[0]],columns[p[1]])) if a!=b] for p in pairs};cc=Counter();pc=Counter()
 for bag,n in zip(bags,weights):
  for i,count in bag:cc[i]+=count*n
 for w,n in fit.items():
  for ch in w:pc[alphabet.index(ch)]+=n
 def strings(key):return [''.join(sorted(''.join(alphabet[key[i]]*n for i,n in bag))) for bag in bags]
 def direct_trial(key,current,pair):
  a,b=pair;table=str.maketrans({alphabet[key[a]]:alphabet[key[b]],alphabet[key[b]]:alphabet[key[a]]});changes=[];delta=0
  for i in affected[pair]:
   new=''.join(sorted(current[i].translate(table)));delta+=weights[i]*(int(new in lex)-int(current[i] in lex));changes.append((i,new))
  return delta,changes
 pair_set=set(pairs)
 for start,result in enumerate(results):
  key=list(request['initial_keys'][start])
  assert key==result['initial_key'];current=strings(key);score=sum(n*(s in lex) for s,n in zip(current,weights));assert score==result['initial_score'];best_score=score;best_key=list(key);rng=random.Random(68000+10*vi+start);assert len(result['annealing'])==request['settings']['steps']
  for step,event in enumerate(result['annealing']):
   pair=tuple(sorted(rng.sample(range(k),2)))
   while pair not in pair_set:
    rejected_draws+=1;pair=tuple(sorted(rng.sample(range(k),2)))
   delta,changes=direct_trial(key,current,pair);temperature=20*(0.2/20)**(step/(request['settings']['steps']-1));u=rng.random() if delta<0 else None;accepted=delta>=0 or u<math.exp(delta/temperature)
   if accepted:
    a,b=pair;key[a],key[b]=key[b],key[a];score+=delta
    for i,s in changes:current[i]=s
    accepted_checks+=1
    if score>best_score:best_score=score;best_key=list(key)
   assert event==dict(step=step,pair=list(pair),delta=delta,uniform=u,accepted=accepted,score=score,best_score=best_score);proposal_checks+=1
  assert result['annealing_best_key']==best_key and result['annealing_best_score']==best_score;key=list(best_key);current=strings(key);score=best_score;assert 1<=len(result['greedy'])<=25
  for step,event in enumerate(result['greedy']):
   deltas=[direct_trial(key,current,p)[0] for p in pairs];greedy_checks+=len(pairs);maximum=max(deltas);pair=pairs[deltas.index(maximum)] if maximum>0 else None
   if pair:
    delta,changes=direct_trial(key,current,pair);a,b=pair;key[a],key[b]=key[b],key[a];score+=delta
    for i,s in changes:current[i]=s
    accepted_checks+=1
   assert event==dict(step=step,deltas=deltas,selected=list(pair) if pair else None,score=score)
   if pair is None:assert step==len(result['greedy'])-1
  assert result['final_key']==key and result['final_score']==score and result['greedy_local_optimum']==(result['greedy'][-1]['selected'] is None);assert current==strings(key);type_checks+=len(current)
 return dict(proposals=proposal_checks,greedy=greedy_checks,accepted=accepted_checks,bag_types=type_checks,rejected_draws=rejected_draws)
