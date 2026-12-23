from collections import defaultdict,deque

def frame(model,mappings):
 alphabet=model['plaintext_alphabet'];words=model['words'];rules=model['rules'];cipher=model['ciphertext']
 if type(alphabet)is not list or not alphabet or any(type(c)is not str or len(c)!=1 or 55296<=ord(c)<=57343 for c in alphabet)or len(set(alphabet))!=len(alphabet):raise ValueError('literal scalar alphabet')
 if type(words)is not list or not words or any(type(w)is not str or not w or not set(w)<=set(alphabet)for w in words)or len(set(words))!=len(words):raise ValueError('word inventory')
 if type(rules)is not list:raise ValueError('rules')
 names={'ID'}
 for r in rules:
  if type(r)is not dict or set(r)!={'id','u','v','w'}or type(r['id'])is not str or not r['id']or r['id']in names or any(type(r[k])is not str or not set(r[k])<=set(alphabet)for k in ['u','v','w']):raise ValueError('rule frame')
  names.add(r['id'])
 if type(mappings)is not list or len(mappings)!=2:raise ValueError('two keys')
 sizes=[]
 for key in mappings:
  if type(key)is not list or not key or any(type(x)is not int or not 0<=x<len(alphabet)for x in key)or len(set(key))!=len(key):raise ValueError('injective map')
  sizes.append(len(key))
 if len(set(sizes))!=1 or type(cipher)is not list or any(type(c)is not int or not 0<=c<sizes[0]for c in cipher):raise ValueError('cipher labels')
 return alphabet,words,[dict(id='ID',u='',v='',w='')]+rules,cipher

def compile(model,mappings,budget):
 alphabet,words,rules,cipher=frame(model,mappings);pending=sorted({''}|{r['v']for r in rules});state={p:i for i,p in enumerate(pending)};by_suffix=defaultdict(list)
 for i,r in enumerate(rules):by_suffix[r['u']].append(i)
 lengths=sorted({len(u)for u in by_suffix});prefix_lengths=sorted({len(p)for p in pending});inverse=[{alphabet[u]:c for c,u in enumerate(key)}for key in mappings];rows=[]
 for wi,word in enumerate(words):
  prefixes=[word[:n]for n in prefix_lengths if n<=len(word)and word[:n]in state]
  suffixes=[word[len(word)-n:]if n else''for n in lengths if n<=len(word)]
  for p in prefixes:
   for u in suffixes:
    for ri in by_suffix.get(u,[]):
     budget.tick('macro_candidate_cap');r=rules[ri];stop=len(word)-len(u)
     if stop<len(p):continue
     emission=word[len(p):stop]+r['w'];v=r['v']
     if not emission and not(p and not v):continue
     for ki,inv in enumerate(inverse):
      if all(c in inv for c in emission):
       budget.tick('macro_edge_cap');rows.append((ki,state[p],wi,ri,state[v],tuple(inv[c]for c in emission)))
 rows.sort();budget.time();return pending,rows

def nfa(pending,rows,which,budget):
 edges=[defaultdict(set)for _ in pending];epsilon=[set()for _ in pending];prefix={};arcs=0
 def node():
  budget.bound('NFA_state_cap',len(edges)+1);edges.append(defaultdict(set));epsilon.append(set());return len(edges)-1
 def arc(s,t,label=None):
  nonlocal arcs
  group=epsilon[s]if label is None else edges[s][label]
  if t not in group:budget.bound('NFA_arc_cap',arcs+1);group.add(t);arcs+=1
 budget.bound('NFA_state_cap',len(pending))
 for key,start,wi,ri,end,letters in rows:
  if key!=which:continue
  at=start
  for j,label in enumerate(letters):
   identity=start,letters[:j+1]
   if identity not in prefix:prefix[identity]=node()
   target=prefix[identity];arc(at,target,label);at=target
  arc(at,end)
 budget.time();return [{c:sum(1<<t for t in destinations)for c,destinations in e.items()}for e in edges],[sum(1<<t for t in e)for e in epsilon],arcs

def closure(bits,epsilon):
 result=bits;todo=bits
 while todo:
  bit=todo&-todo;todo-=bit;fresh=epsilon[bit.bit_length()-1]&~result;result|=fresh;todo|=fresh
 return result

def move(bits,label,edges,epsilon):
 target=0
 while bits:
  bit=bits&-bits;bits-=bit;target|=edges[bit.bit_length()-1].get(label,0)
 return closure(target,epsilon)

def decide(left,right,labels,budget,emit=lambda row:None):
 a,ae,_=left;b,be,_=right;start=(closure(1,ae),closure(1,be));queue=deque([0]);pairs=[start];seen={start:0};parents=[None];moves=0
 budget.bound('product_state_cap',1)
 def word(index):
  result=[]
  while parents[index]is not None:index,label=parents[index];result.append(label)
  return list(reversed(result))
 if bool(start[0]&1)!=bool(start[1]&1):return dict(distinguishable=True,witness=[],reference_accept=bool(start[0]&1),alternative_accept=bool(start[1]&1),exhausted=False)
 while queue:
  index=queue.popleft();x,y=pairs[index];successors=[]
  for label in range(labels):
   budget.tick('subset_move_cap');moves+=1;pair=(move(x,label,a,ae),move(y,label,b,be))
   if pair not in seen:
    budget.bound('product_state_cap',len(pairs)+1);target=len(pairs);seen[pair]=target;pairs.append(pair);parents.append((index,label));queue.append(target)
   else:target=seen[pair]
   successors.append(target)
   if bool(pair[0]&1)!=bool(pair[1]&1):
    emit(dict(state=index,left=hex(x),right=hex(y),successors=successors,status='WITNESS_PREFIX'));return dict(distinguishable=True,witness=word(index)+[label],reference_accept=bool(pair[0]&1),alternative_accept=bool(pair[1]&1),exhausted=False)
  emit(dict(state=index,left=hex(x),right=hex(y),successors=successors,status='FULLY_EXPANDED'))
 return dict(distinguishable=False,witness=None,reference_accept=None,alternative_accept=None,exhausted=True)

def accepts(nfa_value,word):
 e,eps,_=nfa_value;states=closure(1,eps)
 for c in word:states=move(states,c,e,eps)
 return bool(states&1)
