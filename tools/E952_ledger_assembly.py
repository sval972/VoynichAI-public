"""Record explicit human decisions; locate unique literal spans, infer no claims."""
def assemble(decisions,frames,reading_hash):
 if type(decisions)is not dict or set(decisions)!= {'roles'}or type(decisions['roles'])is not dict or set(decisions['roles'])!={'A','B'}:raise ValueError('decision schema')
 roles={};words=0
 for role in ['A','B']:
  row=dict(decisions['roles'][role]);claims=row.pop('claims');frame=frames[role];window=frame['window'];made=[]
  if set(row)!= {'assessable','observations','inferences','unknowns','public_native_text_example_observed'}or type(claims)is not list:raise ValueError('role schema')
  for claim in claims:
   if type(claim)is not dict or set(claim)!= {'field','scope','literal','interpretation','confidence','abstraction'}:raise ValueError('claim schema')
   literal=claim['literal']
   if type(literal)is not str or not literal or window.count(literal)!=1:raise ValueError('unique literal required')
   lo=window.index(literal);words+=len(literal.split());made.append(dict(claim,start=lo,end=lo+len(literal)))
  roles[role]=dict(role=role,source_window_SHA256=frame['window_UTF8_SHA256'],claims=made,**row)
 if words>25:raise ValueError('combined quote cap')
 return dict(roles=roles,reading_return_SHA256=reading_hash)
