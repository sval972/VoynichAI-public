import string,ipaddress
from urllib.parse import urlsplit as urlparse
TERMS=set(string.whitespace+'<>"\'()[]`')
def eligible(raw):
 if len(raw)==0 or len(raw)>2048:return False
 for c in raw:
  if ord(c)<33 or ord(c)>126 or c in '?#\\':return False
 try:
  p=urlparse(raw);host=p.hostname
  if p.scheme!='http'and p.scheme!='https':return False
  if not host or len(host)>253 or not host.isascii()or p.username is not None or p.password is not None or p.query!=''or p.fragment!=''or p.path[-4:].lower()!='.pdf':return False
  default=80 if p.scheme=='http'else 443
  if p.port is not None and p.port!=default:return False
  labels=host.split('.')
  if len(labels)<2 or not any(c in string.ascii_letters for c in labels[-1]):return False
  for label in labels:
   if not 1<=len(label)<=63 or label[0]not in string.ascii_letters+string.digits or label[-1]not in string.ascii_letters+string.digits or any(c not in string.ascii_letters+string.digits+'-'for c in label):return False
  try:ipaddress.ip_address(host)
  except ValueError:return True
  return False
 except ValueError:return False
def extract(window):
 assert type(window)is str and len(window)<=4096;window.encode('utf8');records=[];i=0
 while i<len(window):
  size=8 if window[i:i+8].lower()=='https://'else 7 if window[i:i+7].lower()=='http://'else 0
  if not size:i+=1;continue
  start=i;i+=size
  while i<len(window)and window[i]not in TERMS:i+=1
  assert len(records)<128;literal=window[start:i];complete=i<len(window);ok=complete and eligible(literal)
  if not complete:reason='TOUCHES_CLOSED_SUFFIX'
  elif len(literal)>2048:reason='URI_FIELD_CAP'
  elif ok:reason='ELIGIBLE_LITERAL_PDF_LEAD'
  else:reason='UNQUALIFIED_LITERAL_PDF'
  records.append(dict(index=len(records),start=start,end=i,raw_literal=literal,complete=complete,eligible=ok,reason=reason))
 selected=None
 for record in records:
  if record['eligible']:selected=record;break
 return dict(candidates=records,candidate_count=len(records),eligible_count=len([r for r in records if r['eligible']]),selected_index=None if selected is None else selected['index'],selected_literal=None if selected is None else selected['raw_literal'],primary=selected is not None)
