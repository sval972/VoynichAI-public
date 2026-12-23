"""Frozen literal lead policy; actual witness identity is a later metadata gate."""
from urllib.parse import urlsplit
ROOTS=('bmlonline.it','unifi.it')
LOCATORS=('xxx 29','xxx.29','30.29','30. 29','30,29','30, 29')
def decision(c):
    if type(c) is not dict or any(type(c.get(k)) is not str or not c[k] for k in ('title','excerpt','url')):return dict(domain=None,role=None,eligible=False,status='INELIGIBLE_FIELDS')
    try:p=urlsplit(c['url']);host=(p.hostname or '').casefold()
    except ValueError:return dict(domain=None,role=None,eligible=False,status='INELIGIBLE_URL')
    root=next((x for x in ROOTS if host==x or host.endswith('.'+x)),None)
    if root is None or p.scheme not in ('http','https') or p.username is not None or p.password is not None:return dict(domain=root,role=None,eligible=False,status='INELIGIBLE_URL')
    title=c['title'].casefold();text=(c['title']+' '+c['excerpt']).casefold()
    good=any(x in title for x in LOCATORS) and ('notaria' in text or 'notoria' in text)
    return dict(domain=root,role='FLORENTINE_LEAD' if good else None,eligible=good,status='LOCATOR_METADATA_LEAD_ONLY' if good else 'INELIGIBLE_TITLE_OR_TREATISE')
def first(cs):
    selected=[];seen=set()
    for i,c in enumerate(cs):
        d=decision(c)
        if d['eligible'] and d['domain'] not in seen:selected.append(i);seen.add(d['domain'])
    return selected
def validate_calls(calls,args):
    if type(calls) is not list or not 1<=len(calls)<=3 or calls[0].get('kind')!='search' or calls[0].get('args')!=args:raise ValueError('fixed search and <=2 records')
    for c in calls[1:]:
        a=c.get('args',{})
        if c.get('kind')!='record' or set(a)!={'open','response_length'} or a['response_length']!='long' or type(a['open']) is not list or len(a['open'])!=1 or type(a['open'][0]) is not dict or set(a['open'][0])!={'ref_id'} or type(a['open'][0]['ref_id']) is not str:raise ValueError('record open only')
    return True
