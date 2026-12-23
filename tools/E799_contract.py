import hashlib,re
from tools.E784_contract import entity_ready,redirect_target,expected_pixels
PAGES=list(range(1,9));CAP=12582912
def safe_id(x):return type(x) is str and x not in ['.','..'] and re.fullmatch('[A-Za-z0-9._-]{1,100}',x,re.ASCII) is not None
def file_ok(x):return type(x) is str and re.fullmatch('[A-Za-z0-9._-]{1,100}',x,re.ASCII) is not None and x.endswith('.pdf')
def size_ok(x):
    if type(x) is not str or re.fullmatch('[0-9]+',x,re.ASCII) is None:return False
    d=x.lstrip('0') or '0';return d!='0' and (len(d)<8 or len(d)==8 and d<=str(CAP))
def select(requests):
    for r in requests:
        if type(r) is not dict:continue
        a=r.get('analysis',{});a=a if type(a) is dict else {};c=a.get('checks',{});c=c if type(c) is dict else {}
        if type(r.get('index')) is int and r['index']>=2 and c.get('latin_catalogue_title') is True and c.get('Bandini_cue') is True and c.get('explicit_two') is True and type(a.get('pdf_like_files')) is list and a['pdf_like_files']:
            f=a['pdf_like_files'][0]
            if type(f) is not dict or type(f.get('raw')) is not dict or type(f.get('index')) is not int:return dict(ready=False,reason='FIRST_FILE_NOT_READY')
            e=f['raw'];identity=r.get('identifier')
            valid=safe_id(identity) and file_ok(e.get('name')) and size_ok(e.get('size')) and type(e.get('md5')) is str and re.fullmatch('[0-9a-fA-F]{32}',e['md5']) is not None and type(e.get('sha1')) is str and re.fullmatch('[0-9a-fA-F]{40}',e['sha1']) is not None
            if not valid:return dict(ready=False,reason='FIRST_FILE_NOT_READY')
            return dict(ready=True,reason='FIRST_LITERAL_TWO_HINT_PDF',request_index=r['index'],identifier=identity,file_index=f['index'],filename=e['name'],entry=e)
    return dict(ready=False,reason='NO_LITERAL_CANDIDATE')
def initial_url(s):
    if not s.get('ready') or not safe_id(s.get('identifier')) or not file_ok(s.get('filename')):raise ValueError('source')
    return 'https://archive.org/download/'+s['identifier']+'/'+s['filename']
def complete(r,u):
    s=r.get('stream');enc=r.get('content_encoding','identity')
    return r.get('url')==r.get('resolved_url')==u and r.get('error') is None and type(enc) is str and enc.casefold() in ('','identity') and type(s) is dict and s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and s.get('automatic_retry') is False and s.get('unclassified_error_fragments_appended_to_entity') is False and (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None)
def blocked(r,b):return r.get('status') in [401,403,429] or any(k in b[:65536].lower() for k in [b'captcha',b'clientchallenge',b'javascript required',b'javascript-required',b'javascript is required'])
def decision(r,b,s,u):
    done=bool(complete(r,u));stop=bool(blocked(r,b));pdf=bool(done and not stop and entity_ready(r,b,s['entry']) and b.rstrip(b' \t\r\n\v\f').endswith(b'%%EOF'))
    target=redirect_target(r,s['identifier'],s['filename']) if done and not stop and not pdf else None
    if target is not None and '\\' in target:target=None
    return dict(PDF_entity_ready=pdf,redirect_target=target,complete_transfer=done,access_or_challenge_stop=stop,sha256=hashlib.sha256(b).hexdigest())
def observation_valid(o,record):
    if type(o) is not dict or o.get('PDF_page')!=record['PDF_page'] or o.get('path')!=record['path'] or o.get('sha256')!=record['sha256'] or o.get('reading_status') not in ['READABLE','PARTIAL','BLANK','UNREADABLE']:return False
    if o.get('printed_page_label') is not None and type(o.get('printed_page_label')) is not str:return False
    if any(type(o.get(k)) is not list or any(type(x) is not str for x in o[k]) for k in ['observations','inferences','unknowns']):return False
    ls=o.get('visible_literals');return type(ls) is list and all(type(x) is dict and type(x.get('text')) is str and bool(x['text']) and x.get('confidence') in ['HIGH','MEDIUM','LOW'] and type(x.get('role')) is str for x in ls)
