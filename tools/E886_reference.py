from urllib.parse import urlsplit,urljoin
from hashlib import sha256
def safe_host(value):
 if type(value)is not str or not 1<=len(value)<=253:return 'UNKNOWN_OMITTED'
 if any(not('a'<=c.lower()<='z' or '0'<=c<='9' or c in '.-') for c in value):return 'UNKNOWN_OMITTED'
 return value
def interpret(h,e,reg):
 try:
  r=reg['limits'];assert type(h)is dict and set(h)=={'URL','headers','status'} and h['URL']==r['URL'] and type(h['status'])is int and h['status']==302 and type(h['headers'])is list and len(h['headers'])<=r['header_count_cap'];values={};bytecount=0
  for pair in h['headers']:
   assert type(pair)in [tuple,list] and len(pair)==2;k,v=pair;assert type(k)is str and type(v)is str and k and len(k)+len(v)<=r['field_scalar_cap'];assert all(ord(c)<128 and (c.isalnum() or c in "!#$%&'*+-.^_`|~") for c in k) and not any((ord(c)<32 and c!='\t') or ord(c)==127 or 55296<=ord(c)<=57343 for c in v);bytecount+=len(k.encode('utf8'))+len(v.encode('utf8'))+4;assert bytecount<=r['headers_bytes_cap'];values.setdefault(k.lower(),[]).append(v)
  for field in ['content-length','transfer-encoding','content-encoding','location','content-type']:assert len(values.get(field,[]))<=1
  if 'content-length'in values:
   length=values['content-length'][0].strip();assert 1<=len(length)<=20 and all('0'<=c<='9' for c in length)
  encoding=values.get('content-encoding',['identity'])[0].strip().lower();te=values.get('transfer-encoding',[''])[0].strip().lower();assert encoding in ['','identity'] and te in ['','chunked'] and not(te and 'content-length'in values)
  assert len(values.get('location',[]))==1;location=values['location'][0];assert type(location)is str and 0<len(location)<=r['URL_scalar_cap'];assert type(e)is dict and set(e)=={'type','message'} and e['type']=='ValueError' and type(e['message'])is str and e['message']in reg['raw_reason_allowlist']
  u=urljoin(r['URL'],location);parts=urlsplit(u);host=parts.hostname
  try:port=parts.port;ps='IMPLICIT_443' if port is None else 'EXPLICIT_443' if port==443 else 'OTHER_PORT'
  except ValueError:port=None;ps='PARSE_ERROR'
  c=dict(URL_scalar_bound=0<len(u)<=r['URL_scalar_cap'],URL_ASCII=all(ord(ch)<128 for ch in u),URL_no_controls_backslash=all(ord(ch)>32 and ord(ch)!=127 and ch!='\\' for ch in u),scheme_https=parts.scheme=='https',no_userinfo=parts.username is None and parts.password is None,no_fragment=parts.fragment=='',host_allowed=host in r['allowed_hosts'],port_443=ps in ('IMPLICIT_443','EXPLICIT_443'),exact_netloc=host is not None and parts.netloc in (host,host+':443'),absolute_path=parts.path.startswith('/'),path_scalar_bound=len(parts.path)<=r['path_scalar_cap'],not_cycle=u!=r['URL'],redirect_budget=1<=r['redirect_cap'])
  if not(c['URL_scalar_bound'] and c['URL_ASCII'] and c['URL_no_controls_backslash']):reason='URL_SCALARS'
  elif not all(c[k] for k in ['scheme_https','no_userinfo','no_fragment','host_allowed']):reason='URL_COMPONENTS'
  elif ps=='PARSE_ERROR':reason=None
  elif not all(c[k] for k in ['port_443','absolute_path','path_scalar_bound']):reason='URL_COMPONENTS'
  elif not c['exact_netloc']:reason='EXACT_HOST_FORM'
  elif not(c['not_cycle'] and c['redirect_budget']):reason='REDIRECT_CYCLE_OR_CAP'
  else:reason=None
  scheme=parts.scheme if 0<len(parts.scheme)<=16 and all(ch.isascii() and (ch.isalnum() or ch in '+.-') for ch in parts.scheme) else 'UNKNOWN_OMITTED';H=lambda s:sha256(s.encode('utf8')).hexdigest()
  m=dict(scheme=scheme,hostname=safe_host(host),port_status=ps,URL_scalars=len(u),URL_SHA256=H(u),path_scalars=len(parts.path),path_SHA256=H(parts.path),query_scalars=len(parts.query),query_SHA256=H(parts.query),query_present=bool(parts.query),path_query_contents_and_other_headers_human_UNREVIEWED=True);projection=dict(response_status=302,Location_count=1,raw_error_type='ValueError',retained_reason=e['message'],reconstructed_reason=reason,criteria=c,at_least_one_failed_predicate=not all(c.values()),candidate_metadata=m,retained_JSON_not_wire_header_octets=True);ready=reason is not None and reason==e['message'] and not all(c.values());return dict(ready=ready,projection=projection,diagnostic=None if ready else 'REFUSAL_RECONSTRUCTION_NOT_READY')
 except (AssertionError,ValueError,TypeError,KeyError,AttributeError,UnicodeError):return dict(ready=False,projection=None,diagnostic='BOUNDED_METADATA_SCHEMA_OR_REASON_REFUSED')
