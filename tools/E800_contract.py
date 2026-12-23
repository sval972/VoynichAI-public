import hashlib,re
URL='https://www.mgh-bibliothek.de/dokumente/a/a147733.pdf';CAP=33554432
def plan(v):
    if v!=dict(url=URL,method='GET',max_GETs=1,byte_cap=CAP,no_redirect=True):raise ValueError('literal plan')
    return True
def decision(r,b):
    s=r.get('stream') or {};enc=r.get('content_encoding','identity')
    complete=r.get('url')==r.get('resolved_url')==URL and r.get('error') is None and type(enc) is str and enc.casefold() in ['','identity'] and s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and s.get('automatic_retry') is False and s.get('unclassified_error_fragments_appended_to_entity') is False and (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None)
    stop=r.get('status') in [401,403,429] or any(x in b[:65536].lower() for x in [b'captcha',b'clientchallenge',b'javascript required',b'javascript-required',b'javascript is required'])
    ready=complete and not stop and r.get('status')==200 and r.get('content_type')=='application/pdf' and 0<len(b)<=CAP and b.startswith(b'%PDF-') and b.rstrip(b' \t\r\n\v\f').endswith(b'%%EOF')
    return dict(PDF_ready=bool(ready),complete_transfer=bool(complete),access_or_challenge_stop=bool(stop),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),md5=hashlib.md5(b).hexdigest(),sha1=hashlib.sha1(b).hexdigest())
