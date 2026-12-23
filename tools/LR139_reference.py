"""Separate navigation predicates; never imports LR139 producer."""
from urllib.parse import urlparse
def valid_root(r):
    if type(r)!=int or r<0 or r>1:raise ValueError('root')
def reference_destination(value,r,visited=()):
    valid_root(r)
    if not isinstance(value,str) or len(value)==0:return 'UNKNOWN'
    try:p=urlparse(value);host=(p.hostname or '').lower()
    except ValueError:return 'UNKNOWN'
    if len(p.scheme)==0:return 'UNKNOWN'
    if p.scheme not in ['https','http'] or p.username is not None or p.password is not None:return 'OFF_ROOT'
    def beneath(name):
        a=host.split('.');b=name.split('.');return len(a)>=len(b) and a[-len(b):]==b
    if any(beneath(x) for x in ['archive.org','jstor.org','slub-dresden.de','persee.fr','bl.uk','dmlbs.ox.ac.uk']):return 'CLOSED_ROUTE'
    if not beneath('ox.ac.uk' if r==0 else 'bmlonline.it'):return 'OFF_ROOT'
    for old in visited:
        if value.partition('#')[0]==old.partition('#')[0]:return 'REVISIT'
    return 'INSTITUTIONAL'
def reference_decision(link,r,used=()):
    valid_root(r)
    if not isinstance(link,dict) or not isinstance(link.get('label'),str) or len(link['label'])==0 or type(link.get('id'))!=int or link['id']<0 or not isinstance(link.get('source_ref'),str) or not link['source_ref'] or (link.get('url') is not None and not isinstance(link['url'],str)):return dict(eligible=False,status='INELIGIBLE_LINK_FIELDS',target=None)
    label=link['label'].casefold();target=reference_destination(link.get('url'),r)
    skipped=['login','log in','sign in','accessibility','privacy','cookie','facebook','instagram','twitter','youtube','contact']
    allowed=['catalog','manuscript','manoscritt','plute','teca','browse','search','ricerca','digital bodleian','biblioteca digitale','digital library']
    if any(label.find(x)>=0 for x in skipped):s='SKIPPED_LABEL'
    elif not any(label.find(x)>=0 for x in allowed):s='LABEL_NOT_QUALIFIED'
    elif any(link['source_ref']==x[0] and link['id']==x[1] for x in used):s='USED_NUMBERED_LINK'
    elif target not in ['UNKNOWN','INSTITUTIONAL']:s='KNOWN_TARGET_NOT_ALLOWED'
    else:s='OBSERVED_NAVIGATION_LEAD_ONLY'
    return dict(eligible=s=='OBSERVED_NAVIGATION_LEAD_ONLY',status=s,target=target)
def reference_first(links,r,used=()):
    for i in range(len(links)):
        if reference_decision(links[i],r,used)['eligible']:return i
    return None
