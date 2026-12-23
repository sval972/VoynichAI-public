import hashlib
from tools import E865_io as io
from tools.E865_contract import ASSET,CERTUTIL,HEADERS
def precheck(r,b,a):
 s=r.get('stream');enc=r.get('content_encoding','identity');ok=isinstance(b,bytes) and len(b)<=a['cap'] and r.get('url')==r.get('resolved_url')==a['URL'] and r.get('error')is None and isinstance(enc,str) and enc.lower()in ('','identity') and isinstance(s,dict) and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
 why='HTTP_TRANSFER_NOT_READY'
 if ok:
  if type(r.get('status'))!=int or r['status']!=200 or r.get('content_type')not in ('application/octet-stream','application/zip','application/x-wheel+zip'):why='STATUS_OR_MEDIA_NOT_READY'
  elif len(b)!=a['expected_size']:why='EXPECTED_SIZE_MISMATCH'
  elif len(b)<4 or list(b[:4])!=[80,75,3,4]:why='NOMINAL_ZIP_SIGNATURE_NOT_READY'
  else:why='ELIGIBLE_FOR_NATIVE_HASH'
 return dict(eligible_for_native=why=='ELIGIBLE_FOR_NATIVE_HASH',reason=why,bytes=len(b),Python_SHA256=hashlib.sha256(b).hexdigest(),nominal_ZIP_PK0304=len(b)>=4 and list(b[:4])==[80,75,3,4],no_ZIP_parse=True)
def parse_native(raw):
 candidates=[]
 for line in raw.split(b'\n'):
  text=line.strip(b' \t\r')
  if len(text)==64 and all(c in b'0123456789ABCDEFabcdef' for c in text):candidates.append(text.decode('ascii').lower())
 if len(candidates)!=1:raise ValueError('nativehexline')
 return candidates[0]
def finish(p,d,a,edition):
 ready=p['eligible_for_native'] and d==p['Python_SHA256'] and d==a['expected_SHA256']
 why='VERIFIED_DECLARED_WHEEL_BYTES' if ready else ('EXPECTED_OR_NATIVE_HASH_MISMATCH' if p['eligible_for_native'] else p['reason'])
 return dict(ready=ready,reason=why,actual_bytes=p['bytes'],Python_SHA256=p['Python_SHA256'],native_SHA256=d,expected_SHA256=a['expected_SHA256'],byte_edition=edition if ready else None,ZIP_contents_code_license_runtime_unreviewed=True)
def retained(out,raw,asset):
 r=io.read(out+'/receipt_00.json');assert r['index']==0 and r['url']==asset['URL'] and r['method']=='GET' and r['request_attempts']==1 and r['headers_sent']==HEADERS and r['redirects_followed']==0 and r['credentials_or_cookies']is False and r['proxy_handler']=='EMPTY_DIRECT_NO_PROXY';b=b''
 if r['body_path']is not None:
  assert r['body_path']==raw+'/00_entity.bin';b=io.local(r['body_path']).read_bytes();assert len(b)==r['bytes']<=asset['cap'] and io.sha(r['body_path'])==r['sha256']
 s=r.get('stream')
 if s:assert s['retained_bytes']==len(b) and s['sha256']==r['sha256'] and io.sha(s['error_graph_path'])==s['error_graph_sha256'] and s['automatic_retry']is False and s['unclassified_error_fragments_appended_to_entity']is False and s['strict_wire_framing_validation_claimed']is False
 if r.get('outer_error_graph'):assert r['outer_error_graph']['path']==raw+'/00_outer_error.json' and io.sha(r['outer_error_graph']['path'])==r['outer_error_graph']['sha256']
 return r,b
