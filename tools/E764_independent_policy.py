"""Separate inert metadata/route reference. No producer/helper imports."""
from html.parser import HTMLParser
from urllib.parse import urlsplit,urljoin,unquote
import re,codecs
ITEM='dasschriftwesen06wattgoog'
def normal(s):return ' '.join(s.casefold().split())
def permitted(url,initial=False):
    try:
        u=urlsplit(url);p=unquote(u.path)
        host=u.hostname or ''
        ok=u.scheme=='https' and (host=='archive.org' or host.endswith('.archive.org')) and u.username is None and u.password is None and u.port in [None,443] and not u.fragment
        ok=ok and not any(c.isspace() for c in url) and ITEM in p.split('/') and '..' not in p.split('/') and p.lower().endswith('.pdf')
        return bool(ok and (not initial or u.path.startswith('/download/'+ITEM+'/')))
    except ValueError:return False
def key(url):
    u=urlsplit(url);return (u.scheme.lower(),u.hostname,443 if u.port is None else u.port,u.path or '/',u.query)
def redirect(status,headers,current,visited,followed):
    vals=[v for k,v in headers if k.lower()=='location']
    if status not in [301,302,303,307,308]:return dict(ready=False,reason='NOT_REDIRECT',url=None)
    if followed>=2:return dict(ready=False,reason='REDIRECT_CAP',url=None)
    if len(vals)!=1 or not vals[0]:return dict(ready=False,reason='LOCATION_ABSENT_OR_AMBIGUOUS',url=None)
    u=urljoin(current,vals[0])
    if not permitted(u):return dict(ready=False,reason='DISALLOWED_LOCATION',url=None,literal=vals[0])
    if any(key(u)==key(v) for v in visited):return dict(ready=False,reason='REDIRECT_LOOP',url=None,literal=vals[0])
    return dict(ready=True,reason=None,url=u,literal=vals[0],header_index=next(i for i,(k,v) in enumerate(headers) if k.lower()=='location'))
def inspect_record(raw,charset,url):
    declarations=[charset] if charset else []
    for tag in re.findall(rb'<meta\b[^>]*>',raw,re.I):
        m=re.search(rb'charset\s*=\s*[\"\']?\s*([A-Za-z0-9._-]+)',tag,re.I)
        if m:declarations.append(m[1].decode('ascii'))
    for tag in re.findall(rb'<\?xml\b[^>]*\?>',raw,re.I):
        m=re.search(rb'encoding\s*=\s*[\"\']([A-Za-z0-9._-]+)[\"\']',tag,re.I)
        if m:declarations.append(m[1].decode('ascii'))
    encodings={codecs.lookup(v).name for v in declarations};assert len(encodings)<=1
    encoding=next(iter(encodings)) if encodings else 'utf-8';text=raw.decode(encoding,errors='strict')
    class Read(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True);self.offsets=[0]+[m.end() for m in re.finditer('\n',text)];self.title=[];self.in_title=False;self.skip=[];self.nodes=[];self.links=[];self.current=None;self.identities=[]
        def handle_starttag(self,t,a):
            line,col=self.getpos();start=self.offsets[line-1]+col;rawtag=self.get_starttag_text();attrs=dict(a)
            rec=dict(start=start,end=start+len(rawtag),raw=rawtag,attributes=[list(v) for v in a])
            if t=='title':self.in_title=True
            if t in ['script','style']:self.skip.append(t)
            if t=='a':self.links.append(dict(ordinal=len(self.links),label='',**rec));self.current=self.links[-1]
            if (t=='link' and 'canonical' in attrs.get('rel','').lower().split()) or (t=='meta' and attrs.get('property','').lower()=='og:url'):self.identities.append(dict(kind=t,value=attrs.get('href' if t=='link' else 'content',''),**rec))
        def handle_endtag(self,t):
            if t=='title':self.in_title=False
            if t=='a':self.current=None
            if t in self.skip:self.skip.remove(t)
        def handle_data(self,d):
            if self.in_title:self.title.append(d)
            if not self.skip:
                self.nodes.append(d)
                if self.current is not None:self.current['label']+=d
    p=Read();p.feed(text);p.close();title=' '.join(''.join(p.title).split());body=normal(' '.join(p.nodes));ids=[]
    for v in p.identities:
        try:
            u=urlsplit(urljoin(url,v['value']));ids.append(u.scheme=='https' and u.hostname=='openlibrary.org' and re.match(r'^/books/OL6923028M(?:/|$)',u.path) is not None and u.username is None and u.password is None and u.port in [None,443])
        except ValueError:ids.append(False)
    dates=re.findall(r'\bpublish date\s+(\d{4})\b',body)
    identity=bool('das schriftwesen im mittelalter' in normal(title) and any(s in normal(title) for s in ['open library','openlibrary']) and ids and all(ids) and 'wilhelm wattenbach' in body and dates and set(dates)=={'1875'} and re.search(r'\b2\.\s*verm\.\s*aufl\.',body) is not None and not any(s in body+' '+normal(title) for s in ['client challenge','verify you are human','checking your browser','access denied']))
    candidates=[a for a in p.links if normal(a['label'])=='pdf'];lead=None
    if identity and candidates:
        hrefs=[v for k,v in candidates[0]['attributes'] if k=='href']
        if len(hrefs)==1 and hrefs[0]:
            target=urljoin(url,hrefs[0])
            if permitted(target,True):lead=dict(url=target,literal_href=hrefs[0],source_anchor=candidates[0])
    return dict(text=text,encoding=encoding,title=title,nodes=p.nodes,anchors=p.links,identity_tags=p.identities,dates=dates,identity=identity,lead=lead)
