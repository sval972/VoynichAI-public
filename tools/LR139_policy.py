"""Catalogue-navigation lead rules, not object or witness identity."""
from urllib.parse import urlsplit
TOKENS=('catalog','manuscript','manoscritt','plute','teca','browse','search','ricerca','digital bodleian','biblioteca digitale','digital library')
SKIP=('login','log in','sign in','accessibility','privacy','cookie','facebook','instagram','twitter','youtube','contact')
def root_valid(root):
    if type(root) is not int or root not in (0,1):raise ValueError('root')
def destination(url,root,visited=()):
    root_valid(root)
    if url is None or url=='':return 'UNKNOWN'
    if type(url) is not str:return 'UNKNOWN'
    try:p=urlsplit(url);h=(p.hostname or '').casefold()
    except ValueError:return 'UNKNOWN'
    if not p.scheme:return 'UNKNOWN'
    if p.scheme not in ('http','https') or p.username is not None or p.password is not None:return 'OFF_ROOT'
    closed=('archive.org','jstor.org','slub-dresden.de','persee.fr','bl.uk','dmlbs.ox.ac.uk')
    if any(h==x or h.endswith('.'+x) for x in closed):return 'CLOSED_ROUTE'
    expected=('ox.ac.uk','bmlonline.it')[root]
    if not (h==expected or h.endswith('.'+expected)):return 'OFF_ROOT'
    if url.split('#',1)[0] in [x.split('#',1)[0] for x in visited]:return 'REVISIT'
    return 'INSTITUTIONAL'
def decision(link,root,used=()):
    root_valid(root)
    if type(link) is not dict or type(link.get('label')) is not str or not link['label'] or type(link.get('id')) is not int or link['id']<0 or type(link.get('source_ref')) is not str or not link['source_ref'] or (link.get('url') is not None and type(link['url']) is not str):return dict(eligible=False,status='INELIGIBLE_LINK_FIELDS',target=None)
    label=link['label'].casefold();target=destination(link.get('url'),root)
    if any(x in label for x in SKIP):reason='SKIPPED_LABEL'
    elif not any(x in label for x in TOKENS):reason='LABEL_NOT_QUALIFIED'
    elif [link['source_ref'],link['id']] in [list(x) for x in used]:reason='USED_NUMBERED_LINK'
    elif target in ('OFF_ROOT','CLOSED_ROUTE','REVISIT'):reason='KNOWN_TARGET_NOT_ALLOWED'
    else:reason='OBSERVED_NAVIGATION_LEAD_ONLY'
    return dict(eligible=reason=='OBSERVED_NAVIGATION_LEAD_ONLY',status=reason,target=target)
def first(links,root,used=()):
    return next((i for i,l in enumerate(links) if decision(l,root,used)['eligible']),None)
def validate_plan(initial,args,children):
    if initial!=args or type(children) is not list or len(children)>4:raise ValueError('initial/cap')
    counts=[0,0];last=0
    for c in children:
        root_valid(c['root']);r=c['root'];counts[r]+=1
        if r<last or counts[r]>2 or c['depth']!=counts[r] or type(c['depth']) is not int:raise ValueError('order/depth')
        last=r;a=c['args']
        if set(a)!={'click','response_length'} or a['response_length']!='long' or type(a['click']) is not list or len(a['click'])!=1:raise ValueError('click only')
        q=a['click'][0]
        if set(q)!={'ref_id','id'} or type(q['id']) is not int or q['id']<0 or type(q['ref_id']) is not str or not q['ref_id']:raise ValueError('observed link')
    return True
