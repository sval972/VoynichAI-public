import hashlib,re
from tools.E784_reference import source_entity_ready,delivery_location,dimensions
def safe(x):return isinstance(x,str) and 1<=len(x)<=100 and x not in ['.','..'] and all(c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-' for c in x)
def filename(x):return safe(x) and x.endswith('.pdf')
def sized(x):
    if not isinstance(x,str) or not x or any(c not in '0123456789' for c in x):return False
    s=x.lstrip('0') or '0'
    return s!='0' and (len(s)<8 or len(s)==8 and s<='12582912')
def select(requests):
    for r in requests:
        if not isinstance(r,dict):continue
        a=r.get('analysis',{});a=a if isinstance(a,dict) else {};flags=a.get('checks',{});flags=flags if isinstance(flags,dict) else {}
        if type(r.get('index'))!=int or r['index']<2 or not all(flags.get(k) is True for k in ['latin_catalogue_title','Bandini_cue','explicit_two']) or not isinstance(a.get('pdf_like_files'),list) or not a['pdf_like_files']:continue
        f=a['pdf_like_files'][0]
        if not isinstance(f,dict) or not isinstance(f.get('raw'),dict) or type(f.get('index'))!=int:return dict(ready=False,reason='FIRST_FILE_NOT_READY')
        entry=f['raw'];identity=r.get('identifier')
        ok=safe(identity) and filename(entry.get('name')) and sized(entry.get('size')) and isinstance(entry.get('md5'),str) and re.fullmatch('[a-fA-F0-9]{32}',entry['md5']) is not None and isinstance(entry.get('sha1'),str) and re.fullmatch('[a-fA-F0-9]{40}',entry['sha1']) is not None
        if not ok:return dict(ready=False,reason='FIRST_FILE_NOT_READY')
        return dict(ready=True,reason='FIRST_LITERAL_TWO_HINT_PDF',request_index=r['index'],identifier=identity,file_index=f['index'],filename=entry['name'],entry=entry)
    return dict(ready=False,reason='NO_LITERAL_CANDIDATE')
def initial(s):
    if not s.get('ready') or not safe(s.get('identifier')) or not filename(s.get('filename')):raise ValueError('source')
    return f"https://archive.org/download/{s['identifier']}/{s['filename']}"
def accepted(r,u):
    if r.get('url')!=u or r.get('resolved_url')!=u or r.get('error') is not None:return False
    enc=r.get('content_encoding','identity');s=r.get('stream')
    if not isinstance(enc,str) or enc.lower() not in ['','identity'] or not isinstance(s,dict):return False
    return all(s.get(k) is True for k in ['complete','eof_seen']) and s.get('termination')=='eof' and s.get('exception') is None and s.get('automatic_retry') is False and s.get('unclassified_error_fragments_appended_to_entity') is False and (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None)
def decision(r,b,s,u):
    done=bool(accepted(r,u));stop=r.get('status') in [401,403,429]
    for token in [b'captcha',b'clientchallenge',b'javascript required',b'javascript-required',b'javascript is required']:
        if token in b[:65536].lower():stop=True
    pdf=bool(done and not stop and source_entity_ready(r,b,s['entry']) and b.rstrip(b' \t\r\n\v\f').endswith(b'%%EOF'))
    target=delivery_location(r,s['identifier'],s['filename']) if done and not stop and not pdf else None
    if target is not None and chr(92) in target:target=None
    return dict(PDF_entity_ready=pdf,redirect_target=target,complete_transfer=done,access_or_challenge_stop=bool(stop),sha256=hashlib.sha256(b).hexdigest())
def observation(o,r):
    if not isinstance(o,dict) or any(o.get(k)!=r[k] for k in ['PDF_page','path','sha256']) or o.get('reading_status') not in ['READABLE','PARTIAL','BLANK','UNREADABLE']:return False
    if o.get('printed_page_label') is not None and not isinstance(o.get('printed_page_label'),str):return False
    for name in ['observations','inferences','unknowns']:
        if not isinstance(o.get(name),list) or any(not isinstance(x,str) for x in o[name]):return False
    if not isinstance(o.get('visible_literals'),list):return False
    return all(isinstance(x,dict) and isinstance(x.get('text'),str) and len(x['text'])>0 and x.get('confidence') in ['HIGH','MEDIUM','LOW'] and isinstance(x.get('role'),str) for x in o['visible_literals'])
