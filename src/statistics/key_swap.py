"""E065 count-tuple swaps and objective summaries."""
from collections import Counter

def bag(w):return tuple(sorted(Counter(w).items()))
def swap_bag(b,pair):
 a,c=pair
 assert a!=c
 return tuple(sorted((c if ch==a else a if ch==c else ch,n) for ch,n in b))
def choose(cs):return min(cs,key=lambda r:(-r['fit_count'],r['word']))['word'] if cs else '<UNK>'
def score(word_counts,lex,pair=None):
 hits=correct=changed=0
 for word,count in word_counts.items():
  b=bag(word);new=swap_bag(b,pair) if pair else b;cs=lex.get(new,[])
  hits+=count*bool(cs);correct+=count*(choose(cs)==word);changed+=count*(new!=b)
 return dict(n=sum(word_counts.values()),hits=hits,correct=correct,changed_bags=changed)
def compare(identity,swaps):
 partition=Counter();maximum=max([identity['hits']]+[s['hits'] for s in swaps]);best=[s for s in swaps if s['hits']==maximum]
 for s in swaps:
  assert s['correct']<=identity['correct'] and s['n']==identity['n']
  if s['changed_bags']==0:
   assert s['hits']==identity['hits'] and s['correct']==identity['correct'];category='invisible'
  elif s['hits']>identity['hits']:category='better'
  elif s['hits']==identity['hits']:category='tied_changed'
  else:category='worse'
  partition[category]+=1
 recovery=[s['correct'] for s in best]+([identity['correct']] if identity['hits']==maximum else [])
 return dict(n=identity['n'],identity_hits=identity['hits'],identity_correct=identity['correct'],swap_count=len(swaps),comparison={k:partition[k] for k in ('better','tied_changed','invisible','worse')},max_hits=maximum,identity_maximizer=identity['hits']==maximum,best_swaps=[s['pair'] for s in best],maximizer_recovery_min=min(recovery),maximizer_recovery_max=max(recovery))
