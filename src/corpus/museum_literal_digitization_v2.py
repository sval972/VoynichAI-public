"""Static metadata/first-anchor policy; no network, execution or image decoding."""
from html.parser import HTMLParser
from html import unescape
from urllib.parse import urljoin,urlsplit
import ipaddress,re
CITATION='A. Mentz, Die hellenistische Tachygraphie, APF 8, 1927, 37.'
BLOCKS={'p','div','br','li','td','tr','h1','h2','h3','h4','section','article'}
def normalize(s):return ' '.join(s.split())
def qualified_url(base,href):
    if not href or any(c.isspace() or ord(c)<32 or c in '<>"`' for c in href):return None
    try:
        resolved=urljoin(base,href);u=urlsplit(resolved)
        if u.scheme!='https' or not u.hostname or u.username is not None or u.password is not None or u.port not in [None,443]:return None
        host=u.hostname.casefold()
        try:
            if not ipaddress.ip_address(host).is_global:return None
        except ValueError:
            if '.' not in host or host.endswith(('.localhost','.local','.internal')) or host=='localhost':return None
            if not all(re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?',part) for part in host.split('.')):return None
        return resolved
    except ValueError:return None
class Inventory(HTMLParser):
    def __init__(self,source):
        super().__init__(convert_charrefs=True)
        self.source=source;self.starts=[0]+[i+1 for i,c in enumerate(source) if c=='\n']
        self.skip=[];self.text=[];self.headings=[];self.heading=None;self.anchor=None;self.anchors=[]
    def source_offset(self):
        line,column=self.getpos();return self.starts[line-1]+column
    def finish_anchor(self,end,closed):
        a=self.anchor
        if a is None:return
        a['end']=end;a['closed']=closed;a['label']=normalize(''.join(a.pop('parts')))
        a['start_byte']=len(self.source[:a['start']].encode('utf-8'));a['end_byte']=len(self.source[:end].encode('utf-8'))
        self.anchors.append(a);self.anchor=None
    def handle_starttag(self,tag,attrs):
        if tag in ['script','style','template']:self.skip.append(tag);return
        if self.skip:return
        if tag in BLOCKS:self.text.append(' ')
        if tag in ['h1','h2']:self.heading=[]
        if tag=='a':
            if self.anchor is not None:self.anchor['ambiguous']=True;self.finish_anchor(self.source_offset(),False)
            raw=self.get_starttag_text();start=self.source_offset()
            values=[v for k,v in attrs if k=='href']
            pattern=r'''(?is)(?<![\w:-])href\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))'''
            matches=list(re.finditer(pattern,raw));rawhref=None;span=None
            if len(matches)==1:
                m=matches[0];group=next(i for i in [1,2,3] if m.group(i) is not None)
                rawhref=m.group(group);span=[start+m.start(group),start+m.end(group)]
            self.anchor=dict(start=start,raw_start_tag=raw,raw_href=rawhref,href_span=span,
                href=values[0] if len(values)==1 else None,ambiguous=len(values)!=1 or len(matches)!=1,parts=[])
    def handle_endtag(self,tag):
        if self.skip:
            if tag==self.skip[-1]:self.skip.pop()
            return
        if tag in ['h1','h2'] and self.heading is not None:
            self.headings.append(normalize(''.join(self.heading)));self.heading=None
        if tag=='a' and self.anchor is not None:
            end=self.source.find('>',self.source_offset())+1;self.finish_anchor(end,True)
        if tag in BLOCKS:self.text.append(' ')
    def handle_data(self,data):
        if self.skip:return
        self.text.append(data)
        if self.heading is not None:self.heading.append(data)
        if self.anchor is not None:self.anchor['parts'].append(data)
def inspect_metadata(body,base):
    try:source=body.decode('utf-8',errors='strict')
    except UnicodeDecodeError as error:return dict(UTF8_ok=False,identity_ready=False,pointer_ready=False,error=str(error),selected=None)
    p=Inventory(source);p.feed(source);p.close()
    if p.anchor is not None:p.finish_anchor(len(source),False)
    headings=[h for h in p.headings if re.match(r'^P\.\s*\d',h)]
    target=lambda h:bool(re.match(r'^P\. 5464 Text 2(?=[:\s]|$)',h))
    identity=bool(headings and all(target(h) for h in headings) and CITATION in normalize(''.join(p.text)))
    candidates=[a for a in p.anchors if a['label']=='472 dpi']
    selected=candidates[0] if candidates else None
    pointer=False
    if selected is not None:
        selected=dict(selected)
        if selected['raw_href'] is not None and unescape(selected['raw_href'])!=selected['href']:selected['ambiguous']=True
        selected['resolved_url']=qualified_url(base,selected['href'])
        pointer=bool(identity and selected['closed'] and not selected['ambiguous'] and selected['resolved_url'])
    return dict(UTF8_ok=True,identity_ready=identity,pointer_ready=pointer,object_headings=headings,
        citation_present=CITATION in normalize(''.join(p.text)),anchor_count=len(p.anchors),matching_label_count=len(candidates),
        selected=selected,static_text_only=True,CSS_visibility_or_network_DNS_not_verified=True)
