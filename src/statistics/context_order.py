"""E079 grouping, order controls and recovery summaries."""
import random
from src.models.known_key_context import verse_key

def segments(rows):
 out=[]
 for r in rows:
  key=(r['book'],r['block'],verse_key(r['token_id']))
  if not out or out[-1][0]!=key:out.append((key,[]))
  out[-1][1].append(r)
 return out

def permutations(chunks,view_index,repetition):
 rng=random.Random(79000+100*view_index+repetition);out=[]
 for key,rows in chunks:
  order=list(range(len(rows)))
  if repetition:rng.shuffle(order)
  out.append(order)
 return out

def summarize(rows):
 u=sum(r['unigram']==r['target'] for r in rows);b=sum(r['bigram']==r['target'] for r in rows);g=sum(r['unigram']!=r['target'] and r['bigram']==r['target'] for r in rows);loss=sum(r['unigram']==r['target'] and r['bigram']!=r['target'] for r in rows);assert b-u==g-loss
 return dict(n=len(rows),unigram_correct=u,bigram_correct=b,gains=g,regressions=loss,net_gain=b-u,changed=sum(r['unigram']!=r['bigram'] for r in rows),abstained=sum(r['bigram']=='<UNK>' for r in rows),wrong=sum(r['bigram'] not in ['<UNK>',r['target']] for r in rows),candidate_coverage=sum(r['target'] in r['candidates'] for r in rows))
