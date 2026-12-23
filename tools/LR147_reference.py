from urllib.parse import urlparse,parse_qsl
from tools.LR144_reference import text,anchor
def plan(a):
 if a!={'click':[{'ref_id':'turn62view0','id':8}],'response_length':'long'}:raise ValueError('fixed click contract')
 return True
def admissible(u):
 if not isinstance(u,str) or chr(92) in u or any(ord(c)<33 or ord(c)==127 for c in u):return False
 try:
  p=urlparse(u);pairs=parse_qsl(p.query,keep_blank_values=True,strict_parsing=True);port=p.port
 except ValueError:return False
 if p.scheme!='https' or p.hostname!='books.google.com' or port not in (None,443) or p.username is not None or p.password is not None or p.fragment:return False
 if not p.path.startswith('/books/download/') or not p.path.endswith('.pdf'):return False
 return [v for k,v in pairs if k=='id']==['Vqz3NL3PXkwC'] and [v for k,v in pairs if k=='output']==['pdf']
def assess(s):
 events=[]
 if isinstance(s,str):
  at=0
  while True:
   start=s.find('https://',at)
   if start<0:break
   end=start
   while end<len(s) and not s[end].isspace() and s[end] not in '<>"†)':
    if s[end]==':' and end+1<len(s) and s[end+1].isspace():break
    end+=1
   u=s[start:end]
   if admissible(u):events.append({'literal':u,'start':start,'end':end})
   at=max(end,start+1)
 unique=[]
 for e in events:
  if e['literal'] not in unique:unique.append(e['literal'])
 one=len(unique)==1
 return {'candidate_occurrences':events,'distinct_eligible_URIs':unique,'pointer':unique[0] if one else None,'P1':'LITERAL_PDF_POINTER_ONLY' if one else 'NOT_READY','P2':'SOURCE_NOT_ADMITTED','P3':'OPERATIVE_RULES_NOT_READY'}
