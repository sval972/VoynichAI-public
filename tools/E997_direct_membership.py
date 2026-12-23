import heapq

def member(model,key,message,budget):
 alphabet=model['plaintext_alphabet'];out=''.join(alphabet[key[c]]for c in message);words=model['words'];word_ids={w:i for i,w in enumerate(words)};lengths=sorted({len(w)for w in words});rules=[dict(id='ID',u='',v='',w='')]+model['rules'];pending=sorted({''}|{r['v']for r in rules});ids={p:i for i,p in enumerate(pending)};start=(0,'');queue=[(0,1,'')];seen={start:None};expanded=[]
 while queue:
  pos,rank,p=heapq.heappop(queue);assert rank==int(not p);edges=[]
  for ri,r in enumerate(rules):
   for size in lengths:
    budget.tick('macro_candidate_cap');middle=size-len(p)-len(r['u']);width=middle+len(r['w'])
    if middle<0 or width<0 or pos+width>len(out)or out[pos+middle:pos+width]!=r['w']:continue
    if width==0 and not(p and not r['v']):continue
    word=p+out[pos:pos+middle]+r['u']
    if word not in word_ids:continue
    target=(pos+width,r['v']);assert(target[0],int(not target[1]))>(pos,rank)
    step=[word_ids[word],ri,pos,pos+width,ids[p],ids[r['v']]];edges.append(step)
    if target not in seen:seen[target]=((pos,p),step);heapq.heappush(queue,(target[0],int(not target[1]),target[1]))
  expanded.append(dict(position=pos,pending=ids[p],steps=edges))
 budget.time();terminal=(len(out),'');accepted=terminal in seen;path=None
 if accepted:
  path=[];q=terminal
  while seen[q]is not None:q,step=seen[q];path.append(step)
  path.reverse()
 return dict(accepted=accepted,accepting_steps=path,complete_reachable_table=expanded,exhausted=True)

def original_certificate(model,entry):
 key=entry['mapping'];w=entry['witness'];rules={r['id']:r for r in [dict(id='ID',u='',v='',w='')]+model['rules']};target=''.join(model['plaintext_alphabet'][key[c]]for c in model['ciphertext']);p='';pos=0
 fields=['words','rule_ids','emissions','cipher_spans']
 if any(type(w.get(k))is not list for k in fields)or len({len(w[k])for k in fields})!=1:raise ValueError('parallel original witness')
 for word,rid,emission,span in zip(*(w[k]for k in fields)):
  if word not in model['words']or rid not in rules:raise ValueError('original word/rule')
  r=rules[rid];middle_length=len(word)-len(p)-len(r['u'])
  if middle_length<0:raise ValueError('overlap')
  middle=word[len(p):len(p)+middle_length];end=pos+len(emission)
  if word!=p+middle+r['u']or emission!=middle+r['w']or span!=[pos,end]or target[pos:end]!=emission or(end,int(not r['v']))<=(pos,int(not p)):raise ValueError('original equation/rank')
  pos=end;p=r['v']
 if p or pos!=len(target)or w.get('output')!=target:raise ValueError('original terminal')
 return True
