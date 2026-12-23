from urllib.parse import urlsplit
from tools import E850_io as io,E850_reference_v2 as q
def retained(out,raw,asset,hop,a):
 name=f'{asset:02}_{hop:02}';r=io.read(out+'/receipt_'+name+'.json');assert type(r['asset'])is int and r['asset']==asset and type(r['hop'])is int and r['hop']==hop and r['method']=='GET' and r['request_attempts']==1 and r['headers_sent']==q.HEADERS and r['redirects_followed_automatically']==0 and r['credentials_or_cookies']is False and r['proxy_handler']=='EMPTY_DIRECT_NO_PROXY';b=b''
 if r['body_path']is not None:
  assert r['body_path']==raw+'/'+name+'_entity.bin';b=io.local(r['body_path']).read_bytes();assert len(b)==r['bytes']<=(a['cap'] if r.get('status')==200 else 65536) and io.sha(r['body_path'])==r['sha256']
 s=r.get('stream')
 if s:assert s['retained_bytes']==len(b) and s['sha256']==r['sha256'] and io.sha(s['error_graph_path'])==s['error_graph_sha256'] and s['automatic_retry']is False and s['unclassified_error_fragments_appended_to_entity']is False and s['strict_wire_framing_validation_claimed']is False
 if r.get('outer_error_graph'):assert r['outer_error_graph']['path']==raw+'/'+name+'_outer_error.json' and io.sha(r['outer_error_graph']['path'])==r['outer_error_graph']['sha256']
 return r,b
def audit(out,raw,asset,stem):
 a=q.plan(io.read(out+'/plan.json'),out)[asset];start=io.read(out+f'/network_{asset:02}_start.json');end=io.read(out+f'/network_{asset:02}_completion.json');hops=end['request_hops'];assert type(hops)is list and 1<=len(hops)<=3 and hops==list(range(len(hops))) and start['asset']==end['asset']==asset and start['initial_URL']==a['initial_URL'] and end['all_response_contexts_closed'];url=a['initial_URL'];seen=[];last=start['utc'];view=[];final=None;reason=None;r=None;b=b''
 for hop in hops:
  assert q.safe_url(url,a) and url not in seen;seen.append(url);name=f'{asset:02}_{hop:02}';hs=io.read(out+'/hop_'+name+'_start.json');r,b=retained(out,raw,asset,hop,a);assert hs['url']==r['url']==url and hs['asset']==asset and hs['hop']==hop and hs['pid']==start['pid'] and hs['parent_pid']==start['parent_pid'] and hs['request_attempts']==1 and last<=hs['utc']<=r['utc']<=r['finished_utc']<=end['utc'];last=r['finished_utc'];view.append(dict(hop=hop,status=r.get('status'),host=urlsplit(url).hostname,bytes=len(b)))
  valid=q.transfer_ready(r,b,a);target=q.redirect(url,r.get('locations'),a,seen) if r.get('status')in (301,302,303,307,308) else None
  if hop<len(hops)-1:assert valid and r['status']in (301,302,303,307,308) and hop<2 and target is not None;url=target;continue
  if not valid:reason='TRANSFER_NOT_READY'
  elif r['status']==200:final=hop;reason='FINAL_RESPONSE_RETAINED'
  elif r['status']not in (301,302,303,307,308):reason='SOURCE_STATUS_NOT_READY'
  elif hop==2:reason='REDIRECT_LIMIT'
  elif target is None:reason='DISALLOWED_REDIRECT'
  else:raise AssertionError('Network stage stopped before required next hop')
 assert end['final_hop']==final and end['stop_reason']==reason
 hashes=None;ready=False;nominal=False
 if final is not None:
  nominal=q.signature(b,a['kind'])
  if len(b)!=a['expected_size']:reason='DECLARED_SIZE_NOT_READY'
  elif not nominal:reason='NOMINAL_SIGNATURE_NOT_READY'
  else:
   hashes=q.digest(r['body_path'],stem);ready=hashes['MD5']==a['expected_MD5'] and hashes['SHA1']==a['expected_SHA1'];reason='DECLARED_FILE_BYTES_ONLY' if ready else 'DECLARED_IDENTITY_OR_SIGNATURE_NOT_READY'
 return dict(asset=asset,ready=ready,reason=reason,final_body_path=r['body_path'] if final is not None else None,actual_bytes=len(b) if final is not None else None,actual_hashes=hashes,nominal_signature_only=nominal,request_count=len(hops),hop_metadata=view,no_document_parse_text_or_pixels=True)
