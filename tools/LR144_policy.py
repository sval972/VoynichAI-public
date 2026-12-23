import re
from urllib.parse import urlsplit
from tools.LR143_policy import tool_text as old_text,parse as old_parse,shared_stop as old_stop,span
HOSTS=['searcharchives.bl.uk','bl.uk','www.bl.uk']
def tool_text(v):return (None,'PROVIDER_ERROR') if isinstance(v,dict) and v.get('isError') is True else old_text(v)
def safe_url(u):
    if type(u) is not str or any(ord(c)<33 or ord(c)==127 for c in u) or '\\' in u:return False
    try:p=urlsplit(u);return p.scheme=='https' and p.hostname in HOSTS and p.username is None and p.password is None and p.port in [None,443] and not p.path.casefold().endswith('.pdf')
    except ValueError:return False
def decide(c):
    if type(c) is not dict or any(type(c.get(k)) is not str or not c[k] for k in ['title','url','excerpt']):return dict(eligible=False,reason='FIELDS_NOT_READY')
    if not safe_url(c['url']):return dict(eligible=False,reason='URL_NOT_READY')
    exact=re.search(r'\barundel\s+(?:ms\.?\s+)?165\b',c['title'],re.I) is not None
    s=(c['title']+' '+c['excerpt']).casefold();context=any(x in s for x in ['shorthand','ars notaria','ars notoria','salutatione premissa'])
    return dict(eligible=bool(exact and context),reason='METADATA_LEAD_ONLY' if exact and context else 'TITLE_OR_CONTEXT_NOT_READY')
def stop(s):return old_stop(s) or re.search(r'failed to fetch|internal error|(?:output|response)[^\n]{0,30}truncat',s or '',re.I) is not None
def parse(s):
    raw=old_parse(s)
    for c in raw['candidates']:c['decision']=decide(c)
    raw['selected']=[]
    if raw['status']=='COMPLETE_HEADERS' and not stop(s):
        raw['selected']=[i for i,c in enumerate(raw['candidates']) if c['decision']['eligible']][:1]
    return raw
def validate(calls,args,urls):
    if type(calls) is not list or not 1<=len(calls)<=2 or len(calls)-1>len(urls) or len(urls)>1:raise ValueError('budget')
    for i,c in enumerate(calls):
        expected=args if i==0 else dict(open=[dict(ref_id=urls[0])],response_length='long')
        if c.get('kind')!=('search' if i==0 else 'record') or c.get('args')!=expected:raise ValueError('call')
    return True
def gates(selection,search_text,decision=None):
    if decision is None:return dict(P1='NOT_READY',P2='NOT_READY')
    if stop(search_text) or not selection['selected'] or decision['shared_stop'] or not decision['readable']:return dict(P1='NOT_READY',P2='NOT_READY')
    ready=decision['explicit_Arundel165_identifier'] and decision['relevant_treatise']
    return dict(P1='RECORD_METADATA_ONLY' if ready else 'UNKNOWN',P2='LITERAL_PUBLIC_POINTER_ONLY' if ready and decision['record_specific_public_pointer'] else 'NOT_READY')
