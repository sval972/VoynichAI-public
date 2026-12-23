import re
from tools.E1026_packet import load
def project(path):
 p=load(path);out=dict(source_status=p['source_status'],reported_status=p['response_status'],header_pair_count=None,location_count=None,conditions=None,primary=None,P1='NOT_READY_COMPLETE_HEAD_METADATA',complete_header_bytes=p['complete_header_bytes'],complete_header_SHA256=p['complete_header_SHA256'],entity_read_calls=p['entity_read_calls'],entity_retained_bytes=p['entity_retained_bytes'],body_eligibility_NOT_TESTED=True,no_reference_role_or_native_admission=True)
 if p['source_status']!='COMPLETE_HEADERS' or p['close_error_type']is not None:return out
 pairs=p['header_pairs'];out['header_pair_count']=len(pairs)
 if len(pairs)>512 or not 100<=p['response_status']<=599:return out
 fields={}
 for row in pairs:
  if type(row)is not list or len(row)!=2 or any(type(x)is not str for x in row) or not re.fullmatch(r"[!#$%&'*+.^_`|~0-9A-Za-z-]+",row[0]) or len(row[0])>256 or len(row[1])>8192 or any(c in row[1] for c in '\r\n\x00'):out['P1']='NOT_READY_HEADER_FIELDS';return out
  fields.setdefault(row[0].lower(),[]).append(row[1])
 out['location_count']=len(fields.get('location',[]));critical=['content-type','content-length','content-encoding','transfer-encoding']
 if any(len(fields.get(k,[]))>1 for k in critical):out['P1']='NOT_READY_CRITICAL_MULTIPLICITY';return out
 if 'content-type' not in fields:out['P1']='NOT_READY_MISSING_CONTENT_TYPE';return out
 length=None
 if 'content-length' in fields:
  s=fields['content-length'][0].strip(' \t')
  if not re.fullmatch(r'[0-9]{1,20}',s,re.ASCII):out['P1']='NOT_READY_DECLARED_LENGTH';return out
  length=int(s)
 mime=bool(re.fullmatch(r'[ \t]*text/html[ \t]*(?:;[ \t]*charset[ \t]*=[ \t]*(?:"utf-8"|utf-8)[ \t]*)?',fields['content-type'][0],re.I|re.ASCII));encoding=fields.get('content-encoding',['identity'])[0].strip(' \t').lower()=='identity';transfer=fields.get('transfer-encoding',[]);framing=not transfer or transfer[0].strip(' \t').lower()=='chunked' and length is None
 conditions=dict(status_200=p['response_status']==200,HTML_UTF8_header_hint=mime,identity_encoding=encoding,advertised_length_within_cap=length is None or length<=2*2**20,transfer_framing=framing);primary=all(conditions.values());out.update(conditions=conditions,primary=primary,P1='BOUNDED_HTML_HEADER_HINT_ONLY' if primary else 'HEAD_STATUS_TYPE_ENCODING_OR_LENGTH_NONPASS');return out
