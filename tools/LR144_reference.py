import re
from urllib.parse import urlparse
from tools.LR143_reference import text as old_text,parse as old_parse,blocked as old_blocked,anchor
def text(v):
    if isinstance(v,dict) and v.get('isError') is True:return None,'PROVIDER_ERROR'
    return old_text(v)
def url(u):
    if not isinstance(u,str) or chr(92) in u or any(ord(c)<=32 or ord(c)==127 for c in u):return False
    try:p=urlparse(u);h=p.hostname
    except ValueError:return False
    try:port=p.port
    except ValueError:return False
    return p.scheme=='https' and h in ('searcharchives.bl.uk','bl.uk','www.bl.uk') and p.username is None and p.password is None and port in (None,443) and not p.path.lower().endswith('.pdf')
def decide(c):
    if not isinstance(c,dict) or any(not isinstance(c.get(k),str) or not c[k] for k in ['title','url','excerpt']):return dict(eligible=False,reason='FIELDS_NOT_READY')
    if not url(c['url']):return dict(eligible=False,reason='URL_NOT_READY')
    identity=bool(re.search(r'\barundel\s+(?:ms[.]?\s+)?165\b',c['title'],flags=re.IGNORECASE));s=(c['title']+' '+c['excerpt']).lower();context=any(s.find(x)>=0 for x in ('shorthand','ars notaria','ars notoria','salutatione premissa'))
    ok=identity and context;return dict(eligible=ok,reason='METADATA_LEAD_ONLY' if ok else 'TITLE_OR_CONTEXT_NOT_READY')
def blocked(s):
    if old_blocked(s):return True
    return bool(re.search(r'failed to fetch|internal error|(?:output|response)[^\n]{0,30}truncat',s,re.IGNORECASE))
def parse(s):
    x=old_parse(s);ids=[]
    for i,c in enumerate(x['candidates']):
        c['decision']=decide(c)
        if c['decision']['eligible']:ids.append(i)
    x['selected']=ids[:1] if x['status']=='COMPLETE_HEADERS' and not blocked(s) else []
    return x
def validate(calls,args,urls):
    if not isinstance(calls,list) or len(calls)<1 or len(calls)>2 or len(urls)>1 or len(calls)>len(urls)+1:raise ValueError('limits')
    expected=[dict(kind='search',args=args)]
    if urls:expected.append(dict(kind='record',args={'open':[{'ref_id':urls[0]}],'response_length':'long'}))
    for i,c in enumerate(calls):
        if c.get('kind')!=expected[i]['kind'] or c.get('args')!=expected[i]['args']:raise ValueError('plan')
    return True
def gates(selection,source,d=None):
    p1=p2='NOT_READY'
    if d is not None and not blocked(source) and selection['selected'] and not d['shared_stop'] and d['readable']:
        if d['explicit_Arundel165_identifier'] and d['relevant_treatise']:
            p1='RECORD_METADATA_ONLY'
            if d['record_specific_public_pointer']:p2='LITERAL_PUBLIC_POINTER_ONLY'
        else:p1='UNKNOWN'
    return dict(P1=p1,P2=p2)
