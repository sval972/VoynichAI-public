"""Separate parser/host/choice implementation; imports no producer."""
from urllib.parse import urlparse
import re
def reference_parse(s,ref):
    out=[];start=0;prefix='\ue200cite\ue202';endmark='\ue201'
    while True:
        a=s.find(prefix,start)
        if a<0:break
        b=s.find(endmark,a+len(prefix))
        if b<0:break
        b+=1;content=s[a+len(prefix):b-1];parts=content.split('\u2020');start=b
        if not re.fullmatch('[0-9]+',parts[0]):continue
        valid=len(parts) in (2,3) and all(x!='' and '\ue200' not in x and '\ue202' not in x for x in parts[1:])
        out.append(dict(id=int(parts[0]),source_ref=ref,label=parts[1] if valid else None,displayed_domain=parts[2] if valid and len(parts)==3 else None,url=None,format=('LABEL_AND_DOMAIN' if len(parts)==3 else 'LABEL_ONLY') if valid else 'UNSUPPORTED',start=a,end=b,literal=s[a:b]))
    return out
def reference_target(l,allowed='tecabml.contentdm.oclc.org'):
    address=l.get('url');display=l.get('displayed_domain');urlhost=None;shown=None
    if address is not None:
        if not isinstance(address,str) or len(address)==0:return 'INVALID'
        try:p=urlparse(address)
        except ValueError:return 'INVALID'
        if p.scheme not in ['https','http'] or p.username is not None or p.password is not None or p.hostname is None:return 'INVALID'
        urlhost=p.hostname.lower();path=p.path.lower()
        if any(path.endswith(x) for x in ['.pdf','.jpg','.jpeg','.png','.jp2','.tif','.tiff','.gif','.webp','.xml','.json']) or path.find('/iiif/')>=0 or path.find('/manifest')>=0:return 'ASSET'
    if display is not None:
        if not isinstance(display,str) or len(display)==0 or any(ch not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-' for ch in display):return 'INVALID'
        shown=display.lower()
    if urlhost is not None and shown is not None and urlhost!=shown:return 'CONFLICT'
    host=urlhost if urlhost is not None else shown
    if host is None:return 'UNKNOWN'
    return 'ALLOWED' if host==allowed else 'OFF_HOST'
def reference_decision(l,used=()):
    if not isinstance(l,dict) or l.get('format') not in ['LABEL_ONLY','LABEL_AND_DOMAIN'] or not isinstance(l.get('label'),str) or not l['label'] or type(l.get('id'))!=int or l['id']<0 or not isinstance(l.get('source_ref'),str) or not l['source_ref']:return dict(eligible=False,status='UNSUPPORTED_LINK',target=None)
    label=l['label'].casefold();where=reference_target(l)
    skip=['login','log in','sign in','privacy','cookie','accessibility','contact','terms','pdf','image','manifest','iiif','facebook','instagram','youtube','twitter']
    good=['browse','collection','collezion','plute','catalog','ricerca','search','about']
    if any(label.find(x)>=0 for x in skip):status='SKIPPED_LABEL'
    elif not any(label.find(x)>=0 for x in good):status='LABEL_NOT_QUALIFIED'
    elif any(l['source_ref']==p[0] and l['id']==p[1] for p in used):status='USED_LINK'
    elif where not in ['UNKNOWN','ALLOWED']:status='TARGET_NOT_ALLOWED'
    else:status='NAVIGATION_LEAD_ONLY'
    return dict(eligible=status=='NAVIGATION_LEAD_ONLY',status=status,target=where)
def reference_first(links,used=()):
    for i,l in enumerate(links):
        if reference_decision(l,used)['eligible']:return i
    return None
def reference_resolved(url,visited=()):
    if url is None:return 'UNKNOWN'
    result=reference_target(dict(url=url))
    if result=='ALLOWED' and any(url.partition('#')[0]==s.partition('#')[0] for s in visited):return 'REVISIT'
    return result
def reference_choice(n):
    if type(n.get('depth'))!=int or n['depth'] not in [0,1,2] or type(n.get('metadata_ready'))!=bool or type(n.get('access_stop'))!=bool:raise ValueError('context')
    if n['depth']==2 or n['destination_status']!='ALLOWED' or not n['metadata_ready'] or n['access_stop']:return None
    return reference_first(n['links'],n['used'])
