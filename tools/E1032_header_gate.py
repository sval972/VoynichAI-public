"""Shared acquisition gate; header parsing is not an independent scientific witness."""
import re
CAP=12*2**20
def gate(status,url,pairs,expected):
 out=dict(eligible=None,reason='HEADER_CONTRACT_UNAVAILABLE',declared_length=None,conditions=None)
 if type(status)is not int or not 100<=status<=599 or type(url)is not str or type(pairs)is not list or len(pairs)>512:return out
 fields={}
 for row in pairs:
  if type(row)is not list or len(row)!=2 or any(type(x)is not str for x in row) or not re.fullmatch(r"[!#$%&'*+.^_`|~0-9A-Za-z-]{1,256}",row[0]) or len(row[1])>8192 or any(c in row[1] for c in '\r\n\0'):return out
  fields.setdefault(row[0].lower(),[]).append(row[1])
 if any(len(fields.get(k,[]))>1 for k in ['content-type','content-length','content-encoding','transfer-encoding']):out['reason']='CRITICAL_MULTIPLICITY';return out
 if 'content-type' not in fields:out['reason']='MISSING_CONTENT_TYPE';return out
 n=None
 if 'content-length' in fields:
  s=fields['content-length'][0].strip(' \t')
  if not re.fullmatch('[0-9]{1,20}',s,re.ASCII):out['reason']='MALFORMED_DECLARED_LENGTH';return out
  n=int(s)
 mime=bool(re.fullmatch(r'[ \t]*(?:application/zip|application/octet-stream|application/x-zip-compressed)[ \t]*',fields['content-type'][0],re.I|re.ASCII));encoding=fields.get('content-encoding',['identity'])[0].strip(' \t').lower()=='identity';transfer=fields.get('transfer-encoding',[])
 cond=dict(status_200=status==200,exact_reported_URL=url==expected,BINARY_MIME=mime,identity_encoding=encoding,declared_length_within_cap=n is None or n<=CAP,transfer_framing=not transfer or transfer[0].strip(' \t').lower()=='chunked' and n is None)
 out.update(eligible=all(cond.values()),reason='BODY_READ_PERMITTED' if all(cond.values()) else 'STATUS_URL_TYPE_ENCODING_LENGTH_OR_FRAMING_NONPASS',declared_length=n,conditions=cond);return out
