import re,ipaddress
from urllib.parse import urlsplit
TERMS=" \t\r\n\v\f<>\"'()[]`"
def eligible(raw):
 if not 1<=len(raw)<=2048 or not raw.isascii()or any(not 33<=ord(c)<=126 for c in raw)or any(c in raw for c in ['?','#','\\']):return False
 try:
  p=urlsplit(raw);host=p.hostname
  if p.scheme not in ['http','https']or not host or not host.isascii()or len(host)>253 or p.username is not None or p.password is not None or p.query or p.fragment or p.port not in [None,80 if p.scheme=='http'else 443]or not p.path.lower().endswith('.pdf'):return False
  labels=host.split('.')
  if len(labels)<2 or not all(re.fullmatch('[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?',label,re.ASCII)for label in labels)or re.search('[A-Za-z]',labels[-1],re.ASCII)is None:return False
  try:ipaddress.ip_address(host);return False
  except ValueError:return True
 except ValueError:return False
def extract(window):
 assert type(window)is str and len(window)<=4096;window.encode('utf8');rows=[]
 pattern=r'https?://[^'+re.escape(TERMS)+r']*'
 for m in re.finditer(pattern,window,re.I|re.ASCII):
  assert len(rows)<128;raw=m[0];complete=m.end()<len(window);yes=complete and eligible(raw);reason='TOUCHES_CLOSED_SUFFIX'if not complete else'URI_FIELD_CAP'if len(raw)>2048 else'ELIGIBLE_LITERAL_PDF_LEAD'if yes else'UNQUALIFIED_LITERAL_PDF'
  rows.append(dict(index=len(rows),start=m.start(),end=m.end(),raw_literal=raw,complete=complete,eligible=yes,reason=reason))
 first=next((r for r in rows if r['eligible']),None);return dict(candidates=rows,candidate_count=len(rows),eligible_count=sum(r['eligible']for r in rows),selected_index=None if first is None else first['index'],selected_literal=None if first is None else first['raw_literal'],primary=first is not None)
