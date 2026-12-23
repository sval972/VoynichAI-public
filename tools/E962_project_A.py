import hashlib,re
from tools.E962_packet import load
from tools.E962_headers_A import decide
def project(path):
 p,root=load(path);gate=decide(p['response_status'],p['header_pairs'])
 if gate!=p['header_decision']:raise ValueError('header decision')
 source=p['source_status'];ready=source=='COMPLETE_ENTITY';base=dict(source_status=source,reported_response_status=p['response_status'],header_decision=gate,complete_entity_bytes=p['complete_entity_bytes'],complete_entity_SHA256=p['complete_entity_SHA256'],partial_entity_bytes=p['partial_entity_bytes'],partial_entity_SHA256=p['partial_entity_SHA256'],reported_error_type=p['error_type'],reported_close_error_type=p['close_error_type'],source_window_contract_ready=False,full_decoded_scalars=None,window_scalars=0,unread_remainder_scalars=None,window='',full_decoded_UTF8_SHA256=None,window_UTF8_SHA256=hashlib.sha256(b'').hexdigest(),unread_remainder_UTF8_SHA256=None,literal_occurrences=[],phrase_coverage=None,record_identity_literals_pass=False,prediction_pass=None,raw_HTML_not_rendered_or_normalized=True,whole_entity_checksum_decode_machine_access_not_pristine_tail=True)
 if not ready:
  if source=='HEADER_READY':raise ValueError('missing read outcome')
  if p['complete_entity_SHA256']is not None:raise ValueError('nonpass complete entity')
  if source=='TRANSPORT_ERROR'and p['error_type']is None:raise ValueError('unreported transport failure')
  if source not in ['TRANSPORT_ERROR','REPORTED_URL_MISMATCH','READ_ERROR','PARTIAL_ENTITY_OVER_CAP','PARTIAL_ENTITY_LENGTH_MISMATCH',gate['status']]:raise ValueError('source status')
  return base
 if gate['status']!='HEADER_READY'or p['logical_open_calls']!=1 or p['response_url']!=p['url']or p['complete_entity_SHA256']is None:raise ValueError('complete source contract')
 data=(root/'entity.bin').read_bytes()
 if gate['declared_length']is not None and gate['declared_length']!=len(data):raise ValueError('declared length')
 try:text=data.decode(gate['codec'],'strict')
 except UnicodeError:base['source_status']='NOT_READY_TEXT_DECODE';return base
 window=text[:16000];tail=text[16000:];folded=window.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'));occ=[];coverage=[]
 for group,word in enumerate(['borg','cipher']):
  matches=[]
  for m in re.finditer(r'(?<![A-Za-z0-9_])'+word+r'(?![A-Za-z0-9_])',folded):
   if m.end()==len(window)and tail:continue
   matches.append(dict(phrase_index=group,start=m.start(),end=m.end(),literal=window[m.start():m.end()]))
  if len(matches)>64:raise ValueError('identity occurrence cap')
  coverage.append(bool(matches));occ.extend(matches)
 occ.sort(key=lambda x:(x['start'],x['end'],x['phrase_index']));base.update(source_window_contract_ready=True,full_decoded_scalars=len(text),window_scalars=len(window),unread_remainder_scalars=len(tail),window=window,full_decoded_UTF8_SHA256=hashlib.sha256(text.encode('utf8')).hexdigest(),window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),unread_remainder_UTF8_SHA256=hashlib.sha256(tail.encode('utf8')).hexdigest(),literal_occurrences=occ,phrase_coverage=coverage,record_identity_literals_pass=all(coverage),prediction_pass=all(coverage));return base
