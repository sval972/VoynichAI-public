"""E089 deterministic group breadth and exact boundary-aware phrase overlap."""
from collections import defaultdict,Counter

def balanced(rows,n):
 groups={}
 for r in rows:groups.setdefault(r['group'],[]).append(r)
 assert len({r['token_id'] for r in rows})==len(rows) and 0<n<=len(rows)
 chosen=set();counts=Counter();rounds=0
 while len(chosen)<n:
  for g,rr in groups.items():
   if counts[g]<len(rr):chosen.add(rr[counts[g]]['token_id']);counts[g]+=1
   if len(chosen)==n:break
  rounds+=1
 return [r for r in rows if r['token_id'] in chosen],dict(counts),rounds

def overlap(fit_chunks,query_chunks,n):
 lookup={}
 for ci,chunk in enumerate(fit_chunks):
  for start in range(len(chunk)-n+1):
   rr=chunk[start:start+n];lookup.setdefault(tuple(r['target'] for r in rr),dict(segment=ci,start=start,token_ids=[r['token_id'] for r in rr]))
 windows=[];covered=set()
 for ci,chunk in enumerate(query_chunks):
  for start in range(len(chunk)-n+1):
   rr=chunk[start:start+n];words=tuple(r['target'] for r in rr);witness=lookup.get(words);ids=[r['token_id'] for r in rr]
   if witness is not None:covered.update(ids)
   windows.append(dict(segment=ci,start=start,group=rr[0]['group'],token_ids=ids,words=list(words),match=witness is not None,first_fit_witness=witness))
 return windows,sorted(covered)
