"""Four-word windows from frozen E087 fitting spans without joining gaps."""
from collections import Counter

def make_pool(paragraphs,language):
 pool=[];counts=Counter();groups=Counter();runs=[]
 for p in paragraphs:
  if p['usage']!='fit' or p['language']!=language:raise ValueError('Only named fitting source allowed')
  counts['paragraphs']+=1;run=[];ri=0
  def flush():
   nonlocal run,ri
   if not run:return
   gid=language+'|'+p['group'];sid=p['paragraph_id']+'|run'+str(ri);counts['runs']+=1;counts['discarded_tail_words']+=len(run)%4;runs.append(dict(segment_id=sid,group_id=gid,paragraph_id=p['paragraph_id'],words=len(run),tail=len(run)%4))
   for i in range(0,len(run)-3,4):
    rr=run[i:i+4];pool.append(dict(segment_id=sid,group_id=gid,start=i,content=[s['target'] for s in rr],token_ids=[s['token_id'] for s in rr]));groups[gid]+=1
   run=[];ri+=1
  for s in p['spans']:
   if s['kind']!='word':continue
   counts['word_spans']+=1
   if not s['eligible']:counts['ineligible_breaks']+=1;flush();continue
   if not s['target']:raise ValueError('Empty eligible target')
   counts['eligible_words']+=1;counts['hyphen_adjacent_eligible_words']+=bool(s['hyphen_adjacent']);run.append(s)
  flush()
 counts['windows']=len(pool);counts['used_words']=4*len(pool);assert counts['used_words']+counts['discarded_tail_words']==counts['eligible_words']
 return pool,dict(counts),dict(groups),runs
