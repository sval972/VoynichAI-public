"""Backward eligible-output scan and independent block-comparison predicate."""
def decode(units,key,eligible,initial=None):
 if type(key)!=dict or len([v for v in key.values()if v is None])>1:raise ValueError('key roles')
 for value in key.values():
  if value is not None and(type(value)!=str or len(value)==0):raise ValueError('literal chunk')
 if type(eligible)not in [set,frozenset]or any(type(c)!=str or len(c)!=1 for c in eligible):raise ValueError('eligible characters')
 if initial is not None and(type(initial)!=str or len(initial)!=1 or initial not in eligible):raise ValueError('initial memory')
 output=[]
 def latest():
  for piece in reversed(output):
   for c in reversed(piece):
    if c in eligible:return c
  return initial
 for index,unit in enumerate(units):
  if unit not in key:raise ValueError('unit not keyed')
  value=key[unit]
  if value is not None:output.append(value);continue
  c=latest()
  if c is None:return {'status':'UNDEFINED_COPY_CONTEXT','text':None,'failed_position':index,'final_memory':None}
  output.append(c)
 return {'status':'DEFINED','text':''.join(output),'failed_position':None,'final_memory':latest()}

def parameters(root,e,operator,L):
 if type(root)not in [list,str]or len(root)==0 or any(type(u)!=str or len(u)==0 for u in root)or type(e)!=int or e<2 or e>32768 or type(L)!=int or L not in [1,2,4]or operator is not None and(type(operator)!=str or not operator):raise ValueError('parameters')
 flags=[operator is not None and u==operator for u in root];n=len(flags);k=sum(flags)
 if k>0 and len(set(root))>2:raise ValueError('NOT_READY_THEOREM_DOMAIN')
 first=next((i for i,x in enumerate(flags)if not x),n)if operator is not None else 0
 return {'root_units':list(root),'exponent':e,'operator':operator,'L':L,'root_length':n,'copy_units_per_root':k,'initial_copy_run':first,'minimum_block_length':n,'maximum_block_length':L*(n-k)+k,'all_copy':n==k}

def accepts(word,p):
 if type(word)!=str:raise ValueError('word type')
 e=p['exponent']
 if len(word)%e!=0:return False
 d=len(word)//e
 if d<p['minimum_block_length']or d>p['maximum_block_length']:return False
 if p['all_copy']:return len(word)==e*p['root_length']and all(c==word[0]for c in word)
 r=p['initial_copy_run'];blocks=[word[d*i:d*(i+1)]for i in range(e)];first=blocks[0];suffix=first[r:]
 if not suffix:return False
 if r>0 and any(c!=first[0]for c in first[:r]):return False
 if all(block==first for block in blocks):return True
 if r==0:return False
 repeated=blocks[1][0]
 if repeated not in suffix:return False
 for block in blocks[1:]:
  if block[r:]!=suffix or any(c!=repeated for c in block[:r]):return False
 return True

def signature(p):return tuple(p[k]for k in ['exponent','root_length','copy_units_per_root','initial_copy_run','L','all_copy'])
