import hashlib
FIXED='https://www.mgh-bibliothek.de/dokumente/a/a147733.pdf'
def plan(v):
    if v!={'url':FIXED,'method':'GET','max_GETs':1,'byte_cap':33554432,'no_redirect':True}:raise ValueError('fixed request')
    return True
def decision(r,b):
    s=r.get('stream');s=s if isinstance(s,dict) else {};enc=r.get('content_encoding','identity')
    complete=all(s.get(k) is True for k in ['complete','eof_seen']) and s.get('termination')=='eof' and s.get('exception') is None and s.get('automatic_retry') is False and s.get('unclassified_error_fragments_appended_to_entity') is False and (s.get('declared_length_matches') is None or s.get('declared_length_matches') is True)
    complete=complete and r.get('url')==FIXED and r.get('resolved_url')==FIXED and r.get('error') is None and isinstance(enc,str) and enc.lower() in ['','identity']
    blocked=r.get('status') in (401,403,429)
    for x in (b'captcha',b'clientchallenge',b'javascript required',b'javascript-required',b'javascript is required'):
        if b[:65536].lower().find(x)>=0:blocked=True
    pdf=bool(complete and not blocked and r.get('status')==200 and r.get('content_type')=='application/pdf' and 1<=len(b)<=33554432 and b[:5]==b'%PDF-' and b.rstrip(bytes([32,9,13,10,11,12]))[-5:]==b'%%EOF')
    return dict(PDF_ready=pdf,complete_transfer=bool(complete),access_or_challenge_stop=bool(blocked),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),md5=hashlib.md5(b).hexdigest(),sha1=hashlib.sha1(b).hexdigest())
