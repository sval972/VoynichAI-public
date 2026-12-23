"""Inert1875 metadata and explicit archive routes; never constructs a download."""
from html.parser import HTMLParser
from urllib.parse import urlsplit,urljoin,unquote
import re
from src.corpus.inert_html_document import decode_document

ITEM='dasschriftwesen06wattgoog'
RECORD='OL6923028M'
REDIRECTS={301,302,303,307,308}
def norm(s):return ' '.join(s.casefold().split())
class Inventory(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True);self.lines=[0]+[m.end() for m in re.finditer('\n',text)]
        self.title=[];self.intitle=False;self.ignore=[];self.text=[];self.anchors=[];self.active=None;self.identities=[]
    def handle_starttag(self,t,a):
        line,col=self.getpos();start=self.lines[line-1]+col;tag=self.get_starttag_text();attrs=dict(a)
        record=dict(start=start,end=start+len(tag),raw=tag,attributes=a)
        if t=='title':self.intitle=True
        if t in ['script','style']:self.ignore.append(t)
        if t=='a':
            self.anchors.append(dict(ordinal=len(self.anchors),label='',**record));self.active=self.anchors[-1]
        if (t=='link' and 'canonical' in attrs.get('rel','').casefold().split()) or (t=='meta' and attrs.get('property','').casefold()=='og:url'):
            self.identities.append(dict(kind=t,value=attrs.get('href' if t=='link' else 'content',''),**record))
    def handle_endtag(self,t):
        if t=='title':self.intitle=False
        if t=='a':self.active=None
        if t in self.ignore:self.ignore.remove(t)
    def handle_data(self,d):
        if self.intitle:self.title.append(d)
        if not self.ignore:
            self.text.append(d)
            if self.active is not None:self.active['label']+=d

def archive_route(url,initial=False):
    try:
        u=urlsplit(url);host=u.hostname or '';path=unquote(u.path)
        valid=(bool(url) and not any(c.isspace() for c in url) and u.scheme=='https'
               and (host=='archive.org' or host.endswith('.archive.org')) and u.username is None and u.password is None
               and u.port in [None,443] and not u.fragment and '..' not in path.split('/')
               and ITEM in path.split('/') and path.casefold().endswith('.pdf'))
        if initial:valid=valid and u.path.startswith('/download/'+ITEM+'/')
        return bool(valid)
    except ValueError:return False

def route_key(url):
    u=urlsplit(url);return (u.scheme.casefold(),u.hostname,u.port or 443,u.path or'/',u.query)

def redirect_choice(status,headers,current_url,visited,followed):
    values=[v for k,v in headers if k.casefold()=='location']
    if status not in REDIRECTS:return dict(ready=False,reason='NOT_REDIRECT',url=None)
    if followed>=2:return dict(ready=False,reason='REDIRECT_CAP',url=None)
    if len(values)!=1 or not values[0]:return dict(ready=False,reason='LOCATION_ABSENT_OR_AMBIGUOUS',url=None)
    target=urljoin(current_url,values[0])
    if not archive_route(target):return dict(ready=False,reason='DISALLOWED_LOCATION',url=None,literal=values[0])
    if route_key(target) in [route_key(v) for v in visited]:return dict(ready=False,reason='REDIRECT_LOOP',url=None,literal=values[0])
    return dict(ready=True,reason=None,url=target,literal=values[0],header_index=next(i for i,(k,v) in enumerate(headers) if k.casefold()=='location'))

def admit_record(body,charset,metadata_url):
    decoded=decode_document(body,charset);p=Inventory(decoded['text']);p.feed(decoded['text']);p.close()
    title=' '.join(''.join(p.title).split());text=norm(' '.join(p.text));fail=[]
    if 'das schriftwesen im mittelalter' not in norm(title) or not any(x in norm(title) for x in ['open library','openlibrary']):fail.append('TITLE_IDENTITY')
    identities=[]
    for row in p.identities:
        try:
            u=urlsplit(urljoin(metadata_url,row['value']));identities.append(u.scheme=='https' and u.hostname=='openlibrary.org' and re.match(r'^/books/'+RECORD+r'(?:/|$)',u.path) is not None and u.username is None and u.password is None and u.port in [None,443])
        except ValueError:identities.append(False)
    if not identities or not all(identities):fail.append('RECORD_CANONICAL_IDENTITY')
    if 'wilhelm wattenbach' not in text:fail.append('AUTHOR_IDENTITY')
    dates=re.findall(r'\bpublish date\s+(\d{4})\b',text)
    if not dates or set(dates)!={'1875'}:fail.append('PUBLICATION_IDENTITY')
    if re.search(r'\b2\.\s*verm\.\s*aufl\.',text) is None:fail.append('EDITION_IDENTITY')
    if any(x in text+' '+norm(title) for x in ['client challenge','verify you are human','checking your browser','access denied']):fail.append('CHALLENGE_TEXT')
    candidates=[a for a in p.anchors if norm(a['label'])=='pdf'];lead=None;reason='IDENTITY_NOT_READY' if fail else None
    if not fail:
        if not candidates:reason='NO_LITERAL_PDF_ANCHOR'
        else:
            first=candidates[0];hrefs=[v for k,v in first['attributes'] if k=='href']
            if len(hrefs)!=1 or not hrefs[0]:reason='FIRST_PDF_AMBIGUOUS_OR_MISSING_HREF'
            else:
                target=urljoin(metadata_url,hrefs[0])
                if not archive_route(target,initial=True):reason='FIRST_PDF_ROUTE_DISALLOWED'
                else:lead=dict(url=target,literal_href=hrefs[0],source_anchor=first)
    return dict(decoded=decoded,title=title,derived_text_nodes=p.text,identity_tags=p.identities,anchors=p.anchors,
                target_publish_dates=dates,identity_qualified=not fail,identity_failures=fail,PDF_lead=lead,PDF_lead_reason=reason,
                source_execution=False,all_labels_and_fields_comparison_only=True,body_scope='Metadata only; no original edition/completeness/grammar proof')
