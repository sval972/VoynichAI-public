import itertools
from tools import E997_language_A as A,E997_language_B as B
from tools.E998_direction_A import reference_only as DA
from tools.E998_direction_B import reference_only as DB
from tools.E997_direct_membership import member
from tools.E997_budget import Budget,Censored,defaults
from tools.E997_math_qualification import oracle

def check(model,keys,want=None,explicit=False):
 pa,rows=A.compile(model,keys,Budget(defaults()));pb,other=B.compile(model,keys,Budget(defaults()));assert pa==pb and rows==other
 an=[A.nfa(pa,rows,k,Budget(defaults()))for k in [0,1]];bn=[B.nfa(pb,other,k,Budget(defaults()))for k in [0,1]];truth=oracle(model,4);checks=0
 for size in range(5):
  for word in itertools.product(range(len(keys[0])),repeat=size):
   for k in [0,1]:
    out=''.join(model['plaintext_alphabet'][keys[k][c]]for c in word);assert A.accepts(an[k],word)==B.accepts(bn[k],word)==(out in truth);checks+=1
 answer=DA(*an,len(keys[0]),Budget(defaults()));assert answer==DB(*bn,len(keys[0]),Budget(defaults()))
 if explicit:assert answer['reference_only']is want
 if answer['reference_only']:
  w=answer['witness'];assert len(w)<=8 and answer['reference_accept']is True and answer['alternative_accept']is False and member(model,keys[0],w,Budget(defaults()))['accepted']and not member(model,keys[1],w,Budget(defaults()))['accepted']
  for size in range(len(w)+1):
   for prior in itertools.product(range(len(keys[0])),repeat=size):
    if size==len(w)and list(prior)>=w:break
    assert not(A.accepts(an[0],prior)and not A.accepts(an[1],prior))
 else:assert answer['exhausted']and answer['witness']is None
 return checks,answer,an,bn

def qualify():
 basis=['a','b','aa','ab','ba','bb'];models=checks=positives=negatives=0;rulesets=[[],[dict(id='R',u='a',v='a',w='a')],[dict(id='R',u='a',v='b',w='b')],[dict(id='R',u='b',v='',w='a')]]
 for mask in range(1,64):
  for rules in rulesets:
   model=dict(plaintext_alphabet=list('ab'),words=[w for i,w in enumerate(basis)if mask>>i&1],rules=rules,ciphertext=[]);n,a,_,_=check(model,[[0,1],[1,0]]);checks+=n;models+=1;positives+=int(a['reference_only']);negatives+=int(not a['reference_only'])
 cases=[('equal full language',list('abc'),['a','b','c','ab'],[],[[0,1],[0,2]],False),('proper reference subset',list('abc'),['a','c'],[],[[0,1],[0,2]],False),('proper alternative subset',list('abc'),['a','b'],[],[[0,1],[0,2]],True),('incomparable',list('abc'),['a','bb','ccc'],[],[[0,1],[0,2]],True),('empty only',list('abcd'),['d'],[],[[0,1],[0,2]],False),('outside map pending',list('abc'),['ac','cb'],[dict(id='R',u='c',v='c',w='')],[[0,1],[1,0]],True),('duplicate epsilon rules',list('ab'),['a','b'],[dict(id='R1',u='a',v='a',w='a'),dict(id='R2',u='a',v='a',w='a')],[[0,1],[1,0]],False),('Unicode and controls',['\0','\r','\n','é','𐐀'],['\0','\r\n','é𐐀'],[],[[0,1,2,3,4],[4,3,2,1,0]],True)]
 for name,alphabet,words,rules,keys,want in cases:
  model=dict(plaintext_alphabet=alphabet,words=words,rules=rules,ciphertext=[]);n,a,an,bn=check(model,keys,want,True);models+=1;checks+=n
  if name=='proper reference subset':assert not a['reference_only']and A.accepts(an[1],[1])and not A.accepts(an[0],[1])
 censored=0;model=dict(plaintext_alphabet=list('abc'),words=['a','c'],rules=[],ciphertext=[]);_,_,an,bn=check(model,[[0,1],[0,2]],False,True)
 for decide,nfas in [(DA,an),(DB,bn)]:
  for name in ['product_state_cap','subset_move_cap']:
   cap=defaults();cap[name]=0
   try:decide(*nfas,2,Budget(cap))
   except Censored:censored+=1
   else:raise AssertionError(name)
  try:decide(*nfas,2,Budget(defaults(),seconds=-1))
  except Censored:censored+=1
  else:raise AssertionError('time')
 return dict(status='PASS',owned_models=models,bounded_message_memberships=checks,grid_reference_only=positives,grid_included=negatives,special_cases=[c[0]for c in cases],explicit_state_move_time_censors=censored,strict_inclusion_with_opposite_witness_does_not_stop=True,shortest_lex_reference_only_witnesses_directly_certified=True,no_actual_old_macro_cache_control_or_native_input=True)
