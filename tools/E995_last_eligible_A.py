"""Sequential last-eligible memory and constructive necessary shape."""
def decode(units,key,eligible,initial=None):
 if type(key)is not dict or sum(v is None for v in key.values())>1 or any(v is not None and(type(v)is not str or not v)for v in key.values()):raise ValueError('one-copy/nonempty key')
 if type(eligible)not in [set,frozenset]or any(type(c)is not str or len(c)!=1 for c in eligible):raise ValueError('eligible set')
 if initial is not None and(type(initial)is not str or len(initial)!=1 or initial not in eligible):raise ValueError('incoming eligible memory')
 memory=initial;pieces=[]
 for index,unit in enumerate(units):
  if unit not in key:raise ValueError('unknown unit')
  value=key[unit]
  if value is None:
   if memory is None:return dict(status='UNDEFINED_COPY_CONTEXT',text=None,failed_position=index,final_memory=None)
   pieces.append(memory)
  else:
   pieces.append(value)
   for c in value:
    if c in eligible:memory=c
 return dict(status='DEFINED',text=''.join(pieces),failed_position=None,final_memory=memory)

def parameters(root,e,operator,L):
 if type(root)not in [list,str]or not root or any(type(u)is not str or not u for u in root)or type(e)is not int or not 2<=e<=32768 or type(L)is not int or L not in [1,2,4]or operator is not None and(type(operator)is not str or not operator):raise ValueError('shape arguments')
 n=len(root);k=sum(u==operator for u in root)if operator is not None else 0;r=0
 if k and len(set(root))>2:raise ValueError('NOT_READY_THEOREM_DOMAIN')
 if operator is not None:
  for u in root:
   if u!=operator:break
   r+=1
 return dict(root_units=list(root),exponent=e,operator=operator,L=L,root_length=n,copy_units_per_root=k,initial_copy_run=r,minimum_block_length=n,maximum_block_length=k+(n-k)*L,all_copy=k==n)

def accepts(word,p):
 if type(word)is not str:raise ValueError('literal resource word')
 e=p['exponent'];d,rem=divmod(len(word),e)
 if rem or not p['minimum_block_length']<=d<=p['maximum_block_length']:return False
 if p['all_copy']:return len(word)==e*p['root_length']and len(set(word))==1
 r=p['initial_copy_run'];block=word[:d];tail=block[r:]
 if not tail or r and block[:r]!=block[0]*r:return False
 if word==block*e:return True
 if r==0:return False
 c=word[d]
 if c not in tail:return False
 return word==block+(c*r+tail)*(e-1)

def signature(p):return(p['exponent'],p['root_length'],p['copy_units_per_root'],p['initial_copy_run'],p['L'],p['all_copy'])
