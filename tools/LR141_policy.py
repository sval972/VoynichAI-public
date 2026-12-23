"""Literal first-two official documentation leads, not API availability proof."""
from urllib.parse import urlsplit
def decision(c):
    if type(c) is not dict or any(type(c.get(k)) is not str or not c[k] for k in ('title','excerpt','url')):return dict(domain=None,role=None,eligible=False,status='INELIGIBLE_FIELDS')
    try:p=urlsplit(c['url']);h=(p.hostname or '').casefold()
    except ValueError:return dict(domain=None,role=None,eligible=False,status='INELIGIBLE_URL')
    domain=h if h in ('help.oclc.org','www.oclc.org','oclc.org') else None
    if domain is None or p.scheme not in ('http','https') or p.username is not None or p.password is not None:return dict(domain=domain,role=None,eligible=False,status='INELIGIBLE_URL')
    t=c['title'].casefold();s=(c['title']+' '+c['excerpt']).casefold()
    good='contentdm' in t and any(x in t for x in ('api','web service','webservice','dmgetcollectionlist')) and any(x in s for x in ('api','web service','dmgetcollectionlist'))
    return dict(domain=domain,role='PROVIDER_DOCUMENTATION_LEAD' if good else None,eligible=good,status='DOCUMENTATION_LEAD_ONLY' if good else 'INELIGIBLE_TITLE_OR_CONTEXT')
def first(cs):
    out=[];seen=set()
    for i,c in enumerate(cs):
        if decision(c)['eligible'] and c['url'] not in seen:
            seen.add(c['url'])
            if len(out)<2:out.append(i)
    return out
def validate_calls(calls,args):
    if type(calls) is not list or not 1<=len(calls)<=3 or calls[0].get('kind')!='search' or calls[0].get('args')!=args:raise ValueError('fixed search then <=2records')
    for c in calls[1:]:
        a=c.get('args',{})
        if c.get('kind')!='record' or set(a)!={'open','response_length'} or a['response_length']!='long' or type(a['open']) is not list or len(a['open'])!=1 or type(a['open'][0]) is not dict or set(a['open'][0])!={'ref_id'} or type(a['open'][0]['ref_id']) is not str:raise ValueError('record open only')
    return True
