import hashlib
def inspect(raw):
 if type(raw)!=bytes:raise ValueError('binary document')
 ready=len(raw)>0 and len(raw)<=3072
 for c in raw:
  if c not in (9,10,13)and not 32<=c<=126:ready=False
 text=None;endings=None
 if ready:
  text=''.join(chr(c)for c in raw);crlf=lf=cr=0;i=0
  while i<len(raw):
   if raw[i]==13:
    if i+1<len(raw)and raw[i+1]==10:crlf+=1;i+=2;continue
    cr+=1
   elif raw[i]==10:lf+=1
   i+=1
  endings=dict(CRLF=crlf,LF=lf,CR=cr)
 return dict(status='COMPLETE_FULL_ASCII_DOCUMENT'if ready else'NO_ELIGIBLE_FULL_DOCUMENT',eligible=True if ready else None,bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),ASCII_document=text,raw_line_endings=endings,full_document_no_prefix_or_normalization=True,no_numeric_or_trajectory_interpretation=True)
