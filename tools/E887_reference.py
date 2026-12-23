"""Independent URL/header and retained-entity interpretation, never acquires."""
from pathlib import Path
from urllib.parse import urlsplit,urljoin
from datetime import datetime
import hashlib
from tools import E887_io as io
def url_data(url,r):
 assert type(url)is str and 0<len(url)<=r['URL_scalar_cap'] and url.isascii() and not any(ord(c)<33 or ord(c)==127 or c=='\\' for c in url)
 p=urlsplit(url);assert p.scheme=='https' and p.username is None and p.password is None and not p.fragment and p.hostname in r['allowed_hosts'] and p.port in [None,443] and p.netloc in (p.hostname,p.hostname+':443') and p.path.startswith('/') and len(p.path)<=r['path_scalar_cap']
 return dict(host=p.hostname,path=p.path,URL_SHA256=hashlib.sha256(url.encode('ascii')).hexdigest())
def fields(items,r):
 assert type(items)is list and len(items)<=r['header_count_cap'];values={};n=0
 for item in items:
  assert type(item)in (tuple,list) and len(item)==2;k,v=item
  assert type(k)is str and type(v)is str and k and len(k)+len(v)<=r['field_scalar_cap'] and all(ord(c)<128 and (c.isalnum() or c in "!#$%&'*+-.^_`|~") for c in k) and not any((ord(c)<32 and c!='\t') or ord(c)==127 or 55296<=ord(c)<=57343 for c in v)
  n+=len((k+v).encode('utf8'))+4;assert n<=r['headers_bytes_cap'];values.setdefault(k.lower(),[]).append(v)
 for name in ('location','content-length','content-type','content-encoding','transfer-encoding'):assert len(values.get(name,[]))<=1
 length=None
 if 'content-length'in values:
  x=values['content-length'][0].strip();assert 0<len(x)<=20 and all('0'<=c<='9' for c in x);length=int(x)
 te=values.get('transfer-encoding',[''])[0].strip().lower();encoding=values.get('content-encoding',['identity'])[0].strip().lower();assert te in ('','chunked') and not(te and length is not None) and encoding in ('','identity')
 return dict(content_length=length,transfer_encoding=te,content_encoding=encoding,media=values.get('content-type',[''])[0].partition(';')[0].strip().lower(),location=values.get('location',[None])[0],header_bytes=n,header_count=len(items))
def check(producer,r,raw):
 hops=producer['hops'];assert 1<=len(hops)<=r['redirect_cap']+1 and producer['raw_root']==raw and producer['request_attempts']==len(hops) and producer['no_automatic_redirect_retry_credentials_proxy']is True and producer['no_deserialization_target_import_model_images_native']is True
 current=r['URL'];seen=[];checks=[];last=None;previous=None
 for i,hop in enumerate(hops):
  assert hop['index']==i and type(hop['index'])is int and hop['url']==url_data(current,r) and current not in seen;seen.append(current)
  start=datetime.fromisoformat(hop['started_utc']);end=datetime.fromisoformat(hop['finished_utc']);assert start.utcoffset().total_seconds()==end.utcoffset().total_seconds()==0 and start<=end
  if previous is not None:assert previous<=start
  previous=end;prefix=raw+f'/{i:02}';parsed=None;header_ok=False;body_ok=False;identity=None
  if hop['headers_path']is not None:
   assert hop['headers_path']==prefix+'_headers.json' and io.sha(hop['headers_path'])==hop['headers_SHA256'];h=io.read(hop['headers_path']);assert h['URL']==current and type(h['status'])is int and h['status']==hop['status']
   try:parsed=fields(h['headers'],r);header_ok=True
   except (AssertionError,ValueError,TypeError):assert hop['diagnostic']is not None
  else:assert hop['diagnostic']is not None and i==len(hops)-1
  body=hop['body']
  if body is not None:
   assert header_ok and body['path']==prefix+'_entity.bin';identity=io.identity(io.local(body['path']));assert identity==dict(bytes=body['retained_bytes'],SHA256=body['SHA256']);assert type(body['retained_bytes'])is int and body['automatic_retry']is False and body['strict_wire_framing_validation_claimed']is False
   eligible_status=hop['status']==200 and parsed['media']in r['accepted_media'];cap=r['expected_bytes'] if eligible_status else r['small_entity_cap'];assert body['byte_cap']==cap and identity['bytes']<=cap and body['expected_length']==parsed['content_length']
   assert hop['parsed']=={k:v for k,v in parsed.items() if k!='location'} and hop['errors_path']==prefix+'_errors.json' and io.sha(hop['errors_path'])==hop['errors_SHA256']
   graphs=io.read(hop['errors_path']);assert type(graphs['graphs'])is list
   if body['overflow']is not None:
    extra=body['overflow'];assert extra['path']==prefix+'_entity.bin.overflow.bin' and io.identity(io.local(extra['path']),1)=={k:extra[k] for k in ['bytes','SHA256']} and extra['bytes']==1 and body['termination']=='ENTITY_CAP_EXCEEDED' and not body['complete']
   match=None if parsed['content_length']is None else identity['bytes']==parsed['content_length'];assert body['declared_length_matches']is match
   body_ok=bool(body['complete']is True and body['termination']=='EOF' and body['eof_seen']is True and body['error']is None and body['overflow']is None and not graphs['graphs'] and match is not False)
   assert body['complete']is body_ok
   if not body_ok:assert hop['diagnostic']is not None
  else:assert hop['diagnostic']is not None
  if hop['diagnostic']is not None:
   d=hop['diagnostic'];assert i==len(hops)-1 and d['raw_path']==prefix+'_outer_error.json' and io.sha(d['raw_path'])==d['SHA256'];assert io.read(d['raw_path'])['type']==d['type'] and hop['next_URL_SHA256']is None
  elif hop['status']in [301,302,303,307,308]:
   assert body_ok and parsed['location']is not None and i<r['redirect_cap'] and i<len(hops)-1
   candidate=urljoin(current,parsed['location']);safe=url_data(candidate,r);assert candidate not in seen and safe['URL_SHA256']==hop['next_URL_SHA256'];current=candidate
  else:assert i==len(hops)-1 and hop['status']==200 and header_ok and body_ok and parsed['media']in r['accepted_media'] and hop['next_URL_SHA256']is None
  last=dict(hop=i,status=hop['status'],header_ok=header_ok,body_ok=body_ok,identity=identity,body_path=None if body is None else body['path'],media=None if parsed is None else parsed['media']);checks.append(last)
 eligible=bool(last['status']==200 and last['header_ok'] and last['body_ok'] and last['identity']['bytes']==r['expected_bytes'] and producer['diagnostic']is None)
 predicted=eligible and last['identity']['SHA256']==r['expected_SHA256'];assert producer['producer_identity_ready']is predicted
 return dict(eligible_for_native=eligible,hops=checks,fresh_identity=last['identity'],body_path=last['body_path'],Python_SHA256=None if last['identity']is None else last['identity']['SHA256'],producer_prediction_agrees=True,no_target_imports=True,no_acquisition_or_deserialization=True)
def native_digest(raw):
 lines=[]
 for line in raw.splitlines():
  v=line.strip()
  if len(v)==64 and all(c in b'0123456789abcdefABCDEF' for c in v):lines.append(v.decode('ascii').lower())
 if len(lines)!=1:raise ValueError('EXACT_ONE_NATIVE_HEX_LINE')
 return lines[0]
def finish(check,native,r):
 positive=bool(check['eligible_for_native'] and native is not None and check['Python_SHA256']==native==r['expected_SHA256'])
 return dict(positive=positive,reason='VERIFIED_PINNED_WEIGHT_BYTES_ONLY' if positive else 'NOT_READY_TRANSFER_OR_DECLARED_NATIVE_IDENTITY',fresh_check=check,native_SHA256=native,expected_bytes=r['expected_bytes'],expected_SHA256=r['expected_SHA256'],source_server_declaration_not_independent_provenance_or_safety=True)
