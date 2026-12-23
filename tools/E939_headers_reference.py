"""Separate list-based/scalar MIME derivation; no producer import."""
from tools.E939_io import URL,CAP
def gate(p):
 no=dict(eligible=False,MIME=None,declared_charset=None,decoder=None,declared_length=None)
 try:
  if type(p)!=dict or sorted(p)!=sorted(['status','resolved_url','headers','parsed_not_wire_octets']):return no
  if p['parsed_not_wire_octets']is not True or type(p['status'])!=int or p['status']!=200 or p['resolved_url']!=URL:return no
  if type(p['headers'])!=list or len(p['headers'])>256:return no
  pairs=[]
  for pair in p['headers']:
   if type(pair)!=list or len(pair)!=2:return no
   k,v=pair
   if type(k)!=str or type(v)!=str or not 1<=len(k)<=128 or not k.isascii()or len(v)>8192:return no
   if any(c in ('\r','\n','\x00')for c in k+v):return no
   pairs.append((k.lower(),v))
  selected={}
  for key in ('content-type','content-length','content-encoding','transfer-encoding'):
   vals=[v for k,v in pairs if k==key]
   if len(vals)>1:return no
   selected[key]=vals
  if selected['transfer-encoding']and selected['transfer-encoding'][0].strip(' \t').lower()!='chunked':return no
  ce=selected['content-encoding']
  if ce and ce[0].strip(' \t').lower()!='identity':return no
  types=selected['content-type']
  if len(types)!=1 or not types[0].isascii():return no
  parts=types[0].split(';')
  if len(parts)not in (1,2)or parts[0].strip().lower()!='application/json':return no
  declared=None
  if len(parts)==2:
   part=parts[1].strip();kv=part.split('=')
   if len(kv)!=2 or kv[0].strip().lower()!='charset':return no
   value=kv[1].strip()
   if value.startswith('"')and value.endswith('"'):value=value[1:-1]
   if not value or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-'for c in value):return no
   declared=value.lower()
  allowed=[(None,'utf-8'),('utf-8','utf-8')]
  codecs=[v for k,v in allowed if k==declared]
  if len(codecs)!=1:return no
  length=None
  if selected['content-length']:
   value=selected['content-length'][0]
   if len(value)==0 or len(value)>20 or any(c not in '0123456789'for c in value):return no
   length=0
   for c in value:length=length*10+ord(c)-48
   if length>CAP:return no
  if selected['transfer-encoding']and length is not None:return no
  return dict(eligible=True,MIME='application/json',declared_charset=declared,decoder=codecs[0],declared_length=length)
 except(TypeError,KeyError,ValueError):return no
