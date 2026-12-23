"""Producer: strict prospective header declarations, not format authentication."""
import re
from tools.E939_io import URL,CAP
def gate(packet):
 try:
  if type(packet)is not dict or set(packet)!={'status','resolved_url','headers','parsed_not_wire_octets'}or packet['parsed_not_wire_octets']is not True:raise ValueError('schema')
  if type(packet['status'])is not int or packet['status']!=200 or packet['resolved_url']!=URL:raise ValueError('status/URL')
  rows=packet['headers']
  if type(rows)is not list or len(rows)>256:raise ValueError('rows')
  d={}
  for row in rows:
   if type(row)is not list or len(row)!=2:raise ValueError('pair')
   k,v=row
   if type(k)is not str or not 0<len(k)<=128 or not k.isascii()or type(v)is not str or len(v)>8192 or any(x in k+v for x in '\r\n\0'):raise ValueError('header fields')
   d.setdefault(k.casefold(),[]).append(v)
  keys=['content-type','content-length','content-encoding','transfer-encoding']
  if any(len(d.get(k,[]))>1 for k in keys):raise ValueError('duplicate')
  if 'transfer-encoding'in d and d['transfer-encoding'][0].strip(' \t').casefold()!='chunked':raise ValueError('transfer encoding')
  if d.get('content-encoding',['identity'])[0].strip(' \t').casefold()!='identity':raise ValueError('encoding')
  t=d.get('content-type',[])
  if len(t)!=1:raise ValueError('explicit type')
  match=re.fullmatch(r'\s*application/json\s*(?:;\s*charset\s*=\s*(?:"([A-Za-z0-9-]+)"|([A-Za-z0-9-]+))\s*)?',t[0],re.I|re.ASCII)
  if not match:raise ValueError('type grammar')
  declared=next((s.casefold()for s in match.groups()if s is not None),None)
  enc={None:'utf-8','utf-8':'utf-8'}
  if declared not in enc:raise ValueError('charset')
  ls=d.get('content-length',[]);length=None
  if ls:
   s=ls[0]
   if not s.isascii()or not s.isdigit()or len(s)>20:raise ValueError('length')
   length=int(s)
   if length>CAP:raise ValueError('length cap')
  if 'transfer-encoding'in d and length is not None:raise ValueError('ambiguous framing')
  return dict(eligible=True,MIME='application/json',declared_charset=declared,decoder=enc[declared],declared_length=length)
 except(ValueError,TypeError,KeyError):return dict(eligible=False,MIME=None,declared_charset=None,decoder=None,declared_length=None)
