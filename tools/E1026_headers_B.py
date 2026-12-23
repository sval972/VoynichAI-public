import string
from tools.E1026_packet import load
def project(path):
 p=load(path);v=dict(source_status=p['source_status'],reported_status=p['response_status'],header_pair_count=None,location_count=None,conditions=None,primary=None,P1='NOT_READY_COMPLETE_HEAD_METADATA',complete_header_bytes=p['complete_header_bytes'],complete_header_SHA256=p['complete_header_SHA256'],entity_read_calls=p['entity_read_calls'],entity_retained_bytes=p['entity_retained_bytes'],body_eligibility_NOT_TESTED=True,no_reference_role_or_native_admission=True)
 if p['source_status']!='COMPLETE_HEADERS' or p['close_error_type']is not None:return v
 rows=p['header_pairs'];v['header_pair_count']=len(rows)
 if len(rows)>512 or p['response_status']not in range(100,600):return v
 allowed=set(string.ascii_letters+string.digits+"!#$%&'*+-.^_`|~");keys=[];values=[]
 for row in rows:
  if type(row)is not list or len(row)!=2 or type(row[0])is not str or type(row[1])is not str or not 1<=len(row[0])<=256 or any(c not in allowed for c in row[0]) or len(row[1])>8192 or any(c in '\r\n\0' for c in row[1]):v['P1']='NOT_READY_HEADER_FIELDS';return v
  keys.append(row[0].lower());values.append(row[1])
 def items(key):return [values[i] for i,k in enumerate(keys) if k==key]
 v['location_count']=keys.count('location')
 if any(keys.count(k)>1 for k in ['content-type','content-length','content-encoding','transfer-encoding']):v['P1']='NOT_READY_CRITICAL_MULTIPLICITY';return v
 types=items('content-type')
 if not types:v['P1']='NOT_READY_MISSING_CONTENT_TYPE';return v
 lengths=items('content-length');n=None
 if lengths:
  s=lengths[0].strip(' \t')
  if not 1<=len(s)<=20 or any(c not in string.digits for c in s):v['P1']='NOT_READY_DECLARED_LENGTH';return v
  n=0
  for c in s:n=n*10+ord(c)-48
 raw=types[0];parts=raw.split(';');mime=raw.isascii() and parts[0].strip(' \t').lower()=='text/html' and len(parts)<=2
 if mime and len(parts)==2:
  param=parts[1].strip(' \t').split('=');mime=len(param)==2 and param[0].strip(' \t').lower()=='charset' and param[1].strip(' \t').lower() in ['utf-8','"utf-8"']
 enc=items('content-encoding');identity=not enc or enc[0].strip(' \t').lower()=='identity';trans=items('transfer-encoding');framing=not trans or trans[0].strip(' \t').lower()=='chunked' and n is None
 cond=dict(status_200=p['response_status']==200,HTML_UTF8_header_hint=mime,identity_encoding=identity,advertised_length_within_cap=n is None or n<=2097152,transfer_framing=framing);yes=all(cond.values());v.update(conditions=cond,primary=yes,P1='BOUNDED_HTML_HEADER_HINT_ONLY' if yes else 'HEAD_STATUS_TYPE_ENCODING_OR_LENGTH_NONPASS');return v
