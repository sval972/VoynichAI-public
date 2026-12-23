"""E088 gap-aware segmentation and diagnostic summaries."""
from collections import Counter
from hashlib import sha256
import random

def segments(rows,cap=32):
 out=[];previous=None
 for r in rows:
  adjacent=previous is not None and r['paragraph_id']==previous['paragraph_id'] and r['ordinal']==previous['ordinal']+1
  if not adjacent or len(out[-1])>=cap:out.append([])
  out[-1].append(r);previous=r
 return out

def orders(chunks,lang_index,rep):
 rng=random.Random(88000+100*lang_index+rep);result=[]
 for chunk in chunks:
  order=list(range(len(chunk)))
  if rep:rng.shuffle(order)
  result.append(order)
 return result

def summarize(rows):
 out=dict(n=len(rows),target_present=sum(r['target'] in r['candidates'] for r in rows),bag_hits=sum(r['candidates']!=['<UNK>'] for r in rows),singleton_wrong=sum(len(r['candidates'])==1 and r['candidates']!=['<UNK>'] and r['target'] not in r['candidates'] for r in rows))
 for method in ['unigram','bigram']:
  out[method+'_correct']=sum(r[method]==r['target'] for r in rows);out[method+'_abstained']=sum(r[method]=='<UNK>' for r in rows);out[method+'_wrong']=out['n']-out[method+'_correct']-out[method+'_abstained']
 out['gains']=sum(r['bigram']==r['target'] and r['unigram']!=r['target'] for r in rows);out['regressions']=sum(r['unigram']==r['target'] and r['bigram']!=r['target'] for r in rows);out['net_gain']=out['gains']-out['regressions'];out['candidate_multiplicity']=dict(sorted(Counter(len(r['candidates']) if r['candidates']!=['<UNK>'] else 0 for r in rows).items()));return out
