import hashlib
def inspect(raw):
 if type(raw)is not bytes:raise ValueError('opaque document bytes')
 eligible=bool(raw)and len(raw)<=3072 and all(b in [9,10,13]or 32<=b<=126 for b in raw)
 text=raw.decode('ascii')if eligible else None;ends=None
 if eligible:
  crlf=text.count('\r\n');ends=dict(CRLF=crlf,LF=text.count('\n')-crlf,CR=text.count('\r')-crlf)
 return dict(status='COMPLETE_FULL_ASCII_DOCUMENT'if eligible else'NO_ELIGIBLE_FULL_DOCUMENT',eligible=True if eligible else None,bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),ASCII_document=text,raw_line_endings=ends,full_document_no_prefix_or_normalization=True,no_numeric_or_trajectory_interpretation=True)
