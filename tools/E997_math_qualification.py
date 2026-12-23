import itertools,copy,hashlib
from collections import deque
from tools import E997_language_A as A,E997_language_B as B
from tools.E997_direct_membership import member
from tools.E997_budget import Budget,Censored,defaults

def oracle(model,maximum):
 words=model['words'];rules=[dict(id='ID',u='',v='',w='')]+model['rules'];queue=deque([('','')]);seen={('','')};accepted=set()
 while queue:
  out,p=queue.popleft()
  if not p:accepted.add(out)
  for word in words:
   for r in rules:
    middle=len(word)-len(p)-len(r['u'])
    if middle<0:continue
    mid=word[len(p):len(p)+middle]
    if word!=p+mid+r['u']:continue
    e=mid+r['w'];target=(out+e,r['v'])
    if len(target[0])>maximum or not e and not(p and not r['v']):continue
    if target not in seen:seen.add(target);queue.append(target)
 return accepted

def check(model,keys,want=None,assert_want=False):
 pa,rows=A.compile(model,keys,Budget(defaults()));pb,other=B.compile(model,keys,Budget(defaults()));assert pa==pb and rows==other
 an=[A.nfa(pa,rows,k,Budget(defaults()))for k in [0,1]];bn=[B.nfa(pb,other,k,Budget(defaults()))for k in [0,1]];truth=oracle(model,4);count=0
 for size in range(5):
  for msg in itertools.product(range(len(keys[0])),repeat=size):
   for k in [0,1]:
    decoded=''.join(model['plaintext_alphabet'][keys[k][c]]for c in msg);expected=decoded in truth;direct=member(model,keys[k],msg,Budget(defaults()));assert A.accepts(an[k],msg)==B.accepts(bn[k],msg)==direct['accepted']==expected;count+=1
 answer=A.decide(*an,len(keys[0]),Budget(defaults()));assert answer==B.decide(*bn,len(keys[0]),Budget(defaults()))
 if assert_want:assert answer['distinguishable']is want
 if answer['distinguishable']:
  msg=answer['witness'];assert len(msg)<=8
  flags=[member(model,key,msg,Budget(defaults()))['accepted']for key in keys];assert flags==[answer['reference_accept'],answer['alternative_accept']]and flags[0]!=flags[1]
  for size in range(len(msg)+1):
   for earlier in itertools.product(range(len(keys[0])),repeat=size):
    if size==len(msg)and list(earlier)>=msg:break
    assert A.accepts(an[0],earlier)==A.accepts(an[1],earlier)
 return count,len(rows),answer

def qualify():
 basis=['a','b','aa','ab','ba','bb'];models=questions=edges=0;answers={True:0,False:0};rulesets=[[],[dict(id='R',u='a',v='a',w='a')],[dict(id='R',u='a',v='b',w='b')],[dict(id='R',u='b',v='',w='a')]]
 for mask in range(1,64):
  for rules in rulesets:
   model=dict(plaintext_alphabet=list('ab'),words=[w for i,w in enumerate(basis)if mask>>i&1],rules=rules,ciphertext=[]);n,e,answer=check(model,[[0,1],[1,0]]);models+=1;questions+=n;edges+=e;answers[answer['distinguishable']]+=1
 special=[(dict(plaintext_alphabet=list('ab'),words=['a','b','ab'],rules=[],ciphertext=[]),[[0,1],[1,0]],False),(dict(plaintext_alphabet=list('ab'),words=['a','ab'],rules=[],ciphertext=[]),[[0,1],[1,0]],True),(dict(plaintext_alphabet=list('abc'),words=['ac','cb'],rules=[dict(id='R',u='c',v='c',w='')],ciphertext=[]),[[0,1],[1,0]],True),(dict(plaintext_alphabet=list('ab'),words=['a','b'],rules=[dict(id='R1',u='a',v='a',w='a'),dict(id='R2',u='a',v='a',w='a')],ciphertext=[]),[[0,1],[1,0]],False),(dict(plaintext_alphabet=['\0','\r','\n','é','𐐀'],words=['\0','\r\n','é𐐀'],rules=[],ciphertext=[]),[[0,1,2,3,4],[4,3,2,1,0]],True)]
 for m,k,want in special:n,e,answer=check(m,k,want,True);models+=1;questions+=n;edges+=e
 model=special[0][0];key=special[0][1];refusals=0
 mutations=[lambda m,k:k[0].__setitem__(1,0),lambda m,k:k[0].__setitem__(0,True),lambda m,k:m['words'].append(m['words'][0]),lambda m,k:m['words'].append(''),lambda m,k:m['plaintext_alphabet'].__setitem__(0,'aa'),lambda m,k:m['plaintext_alphabet'].__setitem__(0,'\ud800'),lambda m,k:m['rules'].append(dict(id='ID',u='',v='',w='a')),lambda m,k:m['rules'].append(dict(id='X',u='z',v='',w='a')),lambda m,k:m['ciphertext'].append(True)]
 for mutation in mutations:
  for algorithm in [A,B]:
   m=copy.deepcopy(model);k=copy.deepcopy(key);mutation(m,k)
   try:algorithm.compile(m,k,Budget(defaults()))
   except(ValueError,TypeError):refusals+=1
   else:raise AssertionError('malformed frame')
 censored=0;m=special[1][0];k=special[1][1]
 for algorithm in [A,B]:
  for name in ['macro_candidate_cap','macro_edge_cap']:
   cap=defaults();cap[name]=0
   try:algorithm.compile(m,k,Budget(cap))
   except Censored:censored+=1
   else:raise AssertionError(name)
  p,rows=algorithm.compile(m,k,Budget(defaults()))
  for name in ['NFA_state_cap','NFA_arc_cap']:
   cap=defaults();cap[name]=0
   try:algorithm.nfa(p,rows,0,Budget(cap))
   except Censored:censored+=1
   else:raise AssertionError(name)
  nf=[algorithm.nfa(p,rows,i,Budget(defaults()))for i in [0,1]]
  for name in ['product_state_cap','subset_move_cap']:
   cap=defaults();cap[name]=0
   try:algorithm.decide(*nf,2,Budget(cap))
   except Censored:censored+=1
   else:raise AssertionError(name)
  try:algorithm.compile(m,k,Budget(defaults(),seconds=-1))
  except Censored:censored+=1
  else:raise AssertionError('time')
 return dict(status='PASS',owned_models=models,owned_message_memberships=questions,canonical_parallel_macro_edges_compared=edges,grid_distinguishable=answers[True],grid_equivalent=answers[False],special_semantic_cases=len(special),strict_frame_refusals=refusals,explicit_cap_and_time_censors=censored,full_brute_derivation_oracle_and_direct_DP_and_two_NFAs=True,shortest_lex_witnesses_checked=True,no_actual_model_keys_or_native_inputs=True)
