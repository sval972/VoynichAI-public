from collections import deque

def validate(model,keys):
 alphabet=model.get('plaintext_alphabet');words=model.get('words');rules=model.get('rules');cipher=model.get('ciphertext')
 if not isinstance(alphabet,list)or len(alphabet)==0:raise ValueError('alphabet')
 seen=set()
 for c in alphabet:
  if type(c)!=str or len(c)!=1 or ord(c)in range(55296,57344)or c in seen:raise ValueError('unique scalar')
  seen.add(c)
 if type(words)!=list or not words:raise ValueError('words')
 distinct=set()
 for w in words:
  if type(w)!=str or not w or w in distinct or any(c not in seen for c in w):raise ValueError('word')
  distinct.add(w)
 if type(rules)!=list:raise ValueError('rule list')
 ids=set(['ID'])
 for rule in rules:
  if type(rule)!=dict or sorted(rule)!=['id','u','v','w']:raise ValueError('rule fields')
  if type(rule['id'])!=str or not rule['id']or rule['id']in ids:raise ValueError('rule ID')
  ids.add(rule['id'])
  for k in ['u','v','w']:
   if type(rule[k])!=str or any(c not in seen for c in rule[k]):raise ValueError('rule string')
 if type(keys)!=list or len(keys)!=2:raise ValueError('pair')
 n=None
 for key in keys:
  if type(key)!=list or not key:raise ValueError('map')
  selected=set()
  for u in key:
   if type(u)!=int or u<0 or u>=len(alphabet)or u in selected:raise ValueError('map injection')
   selected.add(u)
  if n is not None and n!=len(key):raise ValueError('map sizes')
  n=len(key)
 if type(cipher)!=list or any(type(c)!=int or c<0 or c>=n for c in cipher):raise ValueError('cipher')
 return alphabet,words,[{'id':'ID','u':'','v':'','w':''}]+rules

def compile(model,keys,budget):
 alphabet,words,rules=validate(model,keys);prefixes=sorted(set(['']+[r['v']for r in rules]));position={v:i for i,v in enumerate(prefixes)};trie={};rows=[];images=[[alphabet[u]for u in key]for key in keys]
 for index,r in enumerate(rules):
  node=trie
  for c in reversed(r['u']):node=node.setdefault(c,{})
  node.setdefault(None,[]).append(index)
 for p in prefixes:
  for wi,word in enumerate(words):
   if word[:len(p)]!=p:continue
   node=trie;choices=list(node.get(None,[]))
   for c in reversed(word):
    if c not in node:break
    node=node[c];choices.extend(node.get(None,[]))
   for ri in choices:
    budget.tick('macro_candidate_cap');r=rules[ri];middle_length=len(word)-len(p)-len(r['u'])
    if middle_length<0:continue
    out=word[len(p):len(p)+middle_length]+r['w']
    if len(out)==0 and not(len(p)>0 and len(r['v'])==0):continue
    for k,image in enumerate(images):
     emitted=[]
     for c in out:
      if c not in image:break
      emitted.append(image.index(c))
     else:budget.tick('macro_edge_cap');rows.append((k,position[p],wi,ri,position[r['v']],tuple(emitted)))
 budget.time();return prefixes,sorted(rows)

def nfa(prefixes,rows,key,budget):
 transitions={i:{}for i in range(len(prefixes))};empty={i:set()for i in transitions};nextid=len(prefixes);arcs=0
 budget.bound('NFA_state_cap',nextid)
 for which,source,word,rule,target,letters in rows:
  if which!=key:continue
  at=source
  if len(letters)==0:
   if target not in empty[at]:budget.bound('NFA_arc_cap',arcs+1);empty[at].add(target);arcs+=1
  else:
   for offset,label in enumerate(letters):
    if offset+1==len(letters):end=target
    else:
     budget.bound('NFA_state_cap',nextid+1);end=nextid;nextid+=1;transitions[end]={};empty[end]=set()
    values=transitions[at].setdefault(label,set())
    if end not in values:budget.bound('NFA_arc_cap',arcs+1);values.add(end);arcs+=1
    at=end
 budget.time();return transitions,empty,arcs

def epsilon(states,empty):
 visited=set(states);stack=list(states)
 while stack:
  q=stack.pop()
  for r in empty[q]:
   if r not in visited:visited.add(r);stack.append(r)
 return frozenset(visited)

def step(states,label,transitions,empty):
 out=set()
 for state in states:out.update(transitions[state].get(label,()))
 return epsilon(out,empty)

def decide(first,second,alphabet_size,budget,emit=lambda row:None):
 trans1,eps1,_=first;trans2,eps2,_=second;initial=(epsilon({0},eps1),epsilon({0},eps2));seen={initial:0};queue=deque([initial]);predecessor={initial:None};index=0
 budget.bound('product_state_cap',1)
 while queue:
  x,y=queue.popleft();at=seen[(x,y)]
  if(0 in x)!=(0 in y):
   q=(x,y);w=[]
   while predecessor[q]is not None:q,c=predecessor[q];w.append(c)
   return dict(distinguishable=True,witness=list(reversed(w)),reference_accept=0 in x,alternative_accept=0 in y,exhausted=False)
  nexts=[]
  for c in range(alphabet_size):
   budget.tick('subset_move_cap');pair=(step(x,c,trans1,eps1),step(y,c,trans2,eps2))
   if pair not in seen:
    budget.bound('product_state_cap',len(seen)+1);seen[pair]=len(seen);predecessor[pair]=((x,y),c);queue.append(pair)
   nexts.append(seen[pair])
  def bits(states):return hex(sum(1<<q for q in states))
  emit(dict(state=at,left=bits(x),right=bits(y),successors=nexts,status='FULLY_EXPANDED'));index+=1
 return dict(distinguishable=False,witness=None,reference_accept=None,alternative_accept=None,exhausted=True)

def accepts(nfa_value,word):
 t,e,_=nfa_value;q=epsilon({0},e)
 for c in word:q=step(q,c,t,e)
 return 0 in q
