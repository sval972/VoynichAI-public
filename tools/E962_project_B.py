import hashlib,string
from tools.E962_packet import load
from tools.E962_headers_B import decide
def project(path):
 p,folder=load(path);h=decide(p['response_status'],p['header_pairs'])
 if p['header_decision']!=h:raise ValueError('independent header interpretation')
 result={'source_status':p['source_status'],'reported_response_status':p['response_status'],'header_decision':h,'complete_entity_bytes':p['complete_entity_bytes'],'complete_entity_SHA256':p['complete_entity_SHA256'],'partial_entity_bytes':p['partial_entity_bytes'],'partial_entity_SHA256':p['partial_entity_SHA256'],'reported_error_type':p['error_type'],'reported_close_error_type':p['close_error_type'],'source_window_contract_ready':False,'full_decoded_scalars':None,'window_scalars':0,'unread_remainder_scalars':None,'window':'','full_decoded_UTF8_SHA256':None,'window_UTF8_SHA256':hashlib.sha256(b'').hexdigest(),'unread_remainder_UTF8_SHA256':None,'literal_occurrences':[],'phrase_coverage':None,'record_identity_literals_pass':False,'prediction_pass':None,'raw_HTML_not_rendered_or_normalized':True,'whole_entity_checksum_decode_machine_access_not_pristine_tail':True}
 if p['source_status']!='COMPLETE_ENTITY':
  if p['source_status']=='HEADER_READY':raise ValueError('missing entity outcome')
  if p['complete_entity_SHA256']is not None:raise ValueError('unexpected entity')
  if p['source_status']=='TRANSPORT_ERROR'and p['error_type']is None:raise ValueError('missing error record')
  if p['source_status']not in ['TRANSPORT_ERROR','REPORTED_URL_MISMATCH','READ_ERROR','PARTIAL_ENTITY_OVER_CAP','PARTIAL_ENTITY_LENGTH_MISMATCH',h['status']]:raise ValueError('source outcome')
  return result
 if h['status']!='HEADER_READY'or p['logical_open_calls']!=1 or p['response_url']!=p['url']or p['complete_entity_SHA256']is None:raise ValueError('complete conditions')
 raw=(folder/'entity.bin').read_bytes()
 if h['declared_length']is not None and len(raw)!=h['declared_length']:raise ValueError('length')
 try:full=raw.decode(h['codec'],errors='strict')
 except UnicodeError:result['source_status']='NOT_READY_TEXT_DECODE';return result
 window=''.join(ch for i,ch in enumerate(full)if i<16000);remainder=len(full)-len(window);alpha=set(string.ascii_letters+string.digits+'_');occ=[];covered=[]
 def lower(ch):return chr(ord(ch)+32)if 'A'<=ch<='Z'else ch
 for group,word in enumerate(('borg','cipher')):
  hits=[]
  for i in range(len(window)):
   if i and window[i-1]in alpha:continue
   j=i
   for wanted in word:
    if j>=len(window)or lower(window[j])!=wanted:break
    j+=1
   else:
    if j<len(window)and window[j]in alpha:continue
    if j==len(window)and remainder:continue
    hits.append({'phrase_index':group,'start':i,'end':j,'literal':window[i:j]})
  if len(hits)>64:raise ValueError('identity cap')
  covered.append(len(hits)>0);occ.extend(hits)
 occ.sort(key=lambda x:(x['start'],x['end'],x['phrase_index']));result.update(source_window_contract_ready=True,full_decoded_scalars=len(full),window_scalars=len(window),unread_remainder_scalars=remainder,window=window,full_decoded_UTF8_SHA256=hashlib.sha256(full.encode('utf8')).hexdigest(),window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),unread_remainder_UTF8_SHA256=hashlib.sha256(full[16000:].encode('utf8')).hexdigest(),literal_occurrences=occ,phrase_coverage=covered,record_identity_literals_pass=all(covered),prediction_pass=all(covered));return result
