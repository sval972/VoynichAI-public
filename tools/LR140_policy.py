"""Qualified managed-link decoding and bounded delegated-host lead rules."""
import re
from urllib.parse import urlsplit
HOST='tecabml.contentdm.oclc.org'
ALLOW=('browse','collection','collezion','plute','catalog','ricerca','search','about')
SKIP=('login','log in','sign in','privacy','cookie','accessibility','contact','terms','pdf','image','manifest','iiif','facebook','instagram','youtube','twitter')
EXT=('.pdf','.jpg','.jpeg','.png','.jp2','.tif','.tiff','.gif','.webp','.xml','.json')
def parse_links(text,source_ref):
    out=[]
    for m in re.finditer('\ue200cite\ue202([^\ue201]*)\ue201',text):
        pieces=m[1].split('\u2020')
        if not re.fullmatch('[0-9]+',pieces[0]):continue
        parts=pieces[1:];good=len(parts) in (1,2) and all(parts) and all('\ue200' not in x and '\ue202' not in x for x in parts)
        out.append(dict(id=int(pieces[0]),source_ref=source_ref,label=parts[0] if good else None,displayed_domain=parts[1] if good and len(parts)==2 else None,url=None,format=('LABEL_AND_DOMAIN' if len(parts)==2 else 'LABEL_ONLY') if good else 'UNSUPPORTED',start=m.start(),end=m.end(),literal=m[0]))
    return out
def hosts(link):
    url=link.get('url');display=link.get('displayed_domain');u=None;d=None
    if url is not None:
        if type(url) is not str or not url:return 'INVALID',None,None
        try:p=urlsplit(url)
        except ValueError:return 'INVALID',None,None
        if p.scheme not in ('http','https') or p.username is not None or p.password is not None or not p.hostname:return 'INVALID',None,None
        u=p.hostname.casefold();path=p.path.casefold()
        if path.endswith(EXT) or '/iiif/' in path or '/manifest' in path:return 'ASSET',u,None
    if display is not None:
        if type(display) is not str or not re.fullmatch(r'[A-Za-z0-9.-]+',display,re.ASCII):return 'INVALID',u,None
        d=display.casefold()
    if u is not None and d is not None and u!=d:return 'CONFLICT',u,d
    return 'KNOWN' if u is not None or d is not None else 'UNKNOWN',u,d
def target(link,allowed=HOST):
    state,u,d=hosts(link)
    if state!='KNOWN':return state
    return 'ALLOWED' if (u or d)==allowed else 'OFF_HOST'
def decision(link,used=()):
    if type(link) is not dict or link.get('format') not in ('LABEL_ONLY','LABEL_AND_DOMAIN') or type(link.get('label')) is not str or not link['label'] or type(link.get('id')) is not int or link['id']<0 or type(link.get('source_ref')) is not str or not link['source_ref']:return dict(eligible=False,status='UNSUPPORTED_LINK',target=None)
    label=link['label'].casefold();where=target(link)
    if any(x in label for x in SKIP):status='SKIPPED_LABEL'
    elif not any(x in label for x in ALLOW):status='LABEL_NOT_QUALIFIED'
    elif [link['source_ref'],link['id']] in [list(x) for x in used]:status='USED_LINK'
    elif where not in ('ALLOWED','UNKNOWN'):status='TARGET_NOT_ALLOWED'
    else:status='NAVIGATION_LEAD_ONLY'
    return dict(eligible=status=='NAVIGATION_LEAD_ONLY',status=status,target=where)
def first(links,used=()):return next((i for i,l in enumerate(links) if decision(l,used)['eligible']),None)
def resolved(url,visited=()):
    if url is None:return 'UNKNOWN'
    value=target(dict(url=url))
    if value=='ALLOWED' and url.split('#',1)[0] in [x.split('#',1)[0] for x in visited]:return 'REVISIT'
    return value
def choice(n):
    if type(n.get('depth')) is not int or not 0<=n['depth']<=2 or type(n.get('metadata_ready')) is not bool or type(n.get('access_stop')) is not bool:raise ValueError('node context')
    return first(n['links'],n['used']) if n['depth']<2 and n['destination_status']=='ALLOWED' and n['metadata_ready'] and not n['access_stop'] else None
def validate_plan(initial,expected,children):
    if initial!=expected or type(children) is not list or len(children)>2:raise ValueError('closed initial/cap')
    for i,c in enumerate(children,1):
        if type(c['depth']) is not int or c['depth']!=i:raise ValueError('depth')
        a=c['args']
        if set(a)!={'click','response_length'} or a['response_length']!='long' or type(a['click']) is not list or len(a['click'])!=1:raise ValueError('observed click only')
        v=a['click'][0]
        if type(v) is not dict or set(v)!={'ref_id','id'} or type(v['id']) is not int or v['id']<0 or type(v['ref_id']) is not str or not v['ref_id']:raise ValueError('link fields')
    return True
