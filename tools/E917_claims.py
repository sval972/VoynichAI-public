"""Claim span checks; semantic confidence remains a human judgment."""
def check(c,window,raised=False):
 if type(c)is not dict or c.get('kind')not in ['DOCUMENTARY_WINDOW','ACCESS_OR_ERROR_ONLY']:raise ValueError('kind')
 claims=c.get('claims');unknown=c.get('unknown_fields')
 if type(claims)is not list or len(claims)>20 or type(unknown)is not list:raise ValueError('cap/schema')
 fields={'TITLE','DOI','AUTHOR','YEAR','VERSION','ROUTE','OTHER'}
 if len(set(unknown))!=len(unknown)or any(x not in fields for x in unknown):raise ValueError('unknown fields')
 seen=set()
 for x in claims:
  if type(x)is not dict or x.get('field')not in fields or x.get('confidence')not in ['HIGH','MEDIUM','LOW']:raise ValueError('claim schema')
  start,end=x.get('start'),x.get('end');q=x.get('quote')
  if type(start)is not int or type(end)is not int or not 0<=start<end<=len(window):raise ValueError('span')
  if type(q)is not str or window.find(q,start,end)!=start or len(q)!=end-start:raise ValueError('quote')
  if any(type(x.get(k))is not str or not x[k] for k in ['value','reason']):raise ValueError('claim text')
  if x['value']not in q:raise ValueError('literal value')
  key=(x['field'],start,end)
  if key in seen:raise ValueError('duplicate')
  seen.add(key)
 if any(x['field']in unknown for x in claims):raise ValueError('unknown contradiction')
 for k in ['TITLE','DOI','AUTHOR','YEAR','VERSION','ROUTE']:
  if k not in unknown and not any(x['field']==k for x in claims):raise ValueError('missing field status')
 pos={x['field']for x in claims if x['confidence']=='HIGH'}
 pred=None if raised or c['kind']=='ACCESS_OR_ERROR_ONLY'else {'TITLE','DOI'}<=pos
 return dict(claims=len(claims),high_title='TITLE'in pos,high_DOI='DOI'in pos,prediction_pass=pred,
  P1='NOT_READY_SOURCE_RETURN'if pred is None else'EXPLICIT_TITLE_AND_DOI'if pred else'REQUIRED_METADATA_NOT_ESTABLISHED',human_semantics_not_independently_certified=True)
