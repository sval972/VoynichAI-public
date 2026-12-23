"""Literal primary metadata candidate policy; no source calls."""
from urllib.parse import urlsplit
import re
ROOTS=('persee.fr','utoronto.ca','jhu.edu','mgh-bibliothek.de','bl.uk','ox.ac.uk')
def decision(c):
    if type(c) is not dict or any(type(c.get(k)) is not str or not c[k] for k in ['title','excerpt','url']):return dict(domain=None,role=None,eligible=False,status='INELIGIBLE_FIELDS')
    try:p=urlsplit(c['url']);host=(p.hostname or '').casefold()
    except ValueError:return dict(domain=None,role=None,eligible=False,status='INELIGIBLE_URL')
    root=next((r for r in ROOTS if host==r or host.endswith('.'+r)),None)
    if p.scheme not in ['http','https'] or p.username or p.password or root is None:return dict(domain=root,role=None,eligible=False,status='INELIGIBLE_URL')
    path=p.path.rstrip('/')
    old=(root=='persee.fr' and path=='/doc/scrip_0036-9772_2008_num_62_1_3985') or (root=='bl.uk' and path=='/catalog/040-002106719') or (root=='mgh-bibliothek.de' and path=='/dokumente/a/a147733.pdf')
    if old:return dict(domain=root,role=None,eligible=False,status='EXCLUDED_PRIOR_ROUTE')
    title=c['title'].casefold();text=(c['title']+' '+c['excerpt']).casefold();roles=[]
    if root in ROOTS[:4] and 'did john of tilbury write an ars notaria' in title and 'haines' in text and re.search(r'(?<!\d)2008(?!\d)',text):roles.append('HAINES')
    if root=='bl.uk' and '12 c vi' in text and 'royal' in text and ('notaria' in text or 'notoria' in text):roles.append('ROYAL')
    if root=='ox.ac.uk' and 'corpus' in text and 'christi' in text and re.search(r'(?<!\d)233(?!\d)',text) and ('notaria' in text or 'notoria' in text):roles.append('OXFORD')
    if len(roles)!=1:return dict(domain=root,role=None,eligible=False,status='INELIGIBLE_OR_AMBIGUOUS_ROLE')
    return dict(domain=root,role=roles[0],eligible=True,status='PRIMARY_METADATA_LEAD_ONLY')
def first(cs):
    selected=[];roles=set()
    for i,c in enumerate(cs):
        d=decision(c)
        if d['eligible'] and d['role'] not in roles:selected.append(i);roles.add(d['role'])
    return selected
def validate_calls(calls,search_args):
    if type(calls) is not list or not 1<=len(calls)<=4 or calls[0].get('kind')!='search' or calls[0].get('args')!=search_args:raise ValueError('fixed search then <=3records')
    for c in calls[1:]:
        a=c.get('args',{})
        if c.get('kind')!='record' or set(a)!={'open','response_length'} or a['response_length']!='long' or type(a['open']) is not list or len(a['open'])!=1 or set(a['open'][0])!={'ref_id'} or type(a['open'][0]['ref_id']) is not str:raise ValueError('record-only call')
    return True
