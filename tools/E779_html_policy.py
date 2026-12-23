"""Conservative HTML entity and literal source metadata, no source execution."""
from html.parser import HTMLParser
from urllib.parse import urlsplit
import re
URL='https://www.jstor.org/stable/4471313'
CAP=8388608
def entity_ready(r,body):
    s=r.get('stream') or {}
    if not (r.get('url')==r.get('resolved_url')==URL and r.get('status')==200 and r.get('error') is None and r.get('content_type')=='text/html' and r.get('content_encoding','identity').casefold() in ['','identity'] and 0<len(body)<=CAP):return False
    if not (s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and s.get('declared_length_matches') is not False and s.get('automatic_retry') is False and s.get('unclassified_error_fragments_appended_to_entity') is False):return False
    head=body[:512].lower().lstrip(b'\xef\xbb\xbf \t\r\n')
    if not(head.startswith(b'<!doctype html') or head.startswith(b'<html')):return False
    titles=re.findall(rb'<title\b[^>]*>(.*?)</title\s*>',body.lower(),re.S)
    if any(any(x in t for x in [b'just a moment',b'access denied',b'attention required',b'verify you are human',b'bot check',b'captcha']) for t in titles):return False
    return True
def work_url(value):
    try:p=urlsplit(value)
    except ValueError:return False
    h=(p.hostname or '').casefold()
    if p.scheme not in ['https','http'] or p.username is not None or p.password is not None or not(h=='jstor.org' or h.endswith('.jstor.org')) or any(c.isspace() or ord(c)<32 for c in value):return False
    if any(x in p.path.casefold() for x in ['/login','/terms','/publisher','/about']):return False
    return p.path in ['/stable/4471313','/stable/pdf/4471313.pdf']
class Inventory(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True);self.source=text;self.starts=[0]+[i+1 for i,c in enumerate(text) if c=='\n'];self.entries=[];self.active=None;self.issues=[]
    def source_offset(self):
        line,col=self.getpos();return self.starts[line-1]+col
    def handle_starttag(self,tag,attrs):
        if tag not in ['meta','link','a']:return
        start=self.source_offset();raw=self.get_starttag_text();names=[a for a,b in attrs]
        e=dict(tag=tag,start=start,end=start+len(raw),raw=raw,attributes=[list(x) for x in attrs],duplicate_attributes=len(names)!=len(set(names)),label='',closed=tag!='a')
        self.entries.append(e)
        if tag=='a':
            if self.active is not None:self.issues.append('NESTED_ANCHOR')
            self.active=len(self.entries)-1
    def handle_data(self,data):
        if self.active is not None:self.entries[self.active]['label']+=data
    def handle_endtag(self,tag):
        if tag=='a' and self.active is not None:
            e=self.entries[self.active];end=self.source.find('>',self.source_offset())+1
            if end>self.source_offset():e.update(end=end,raw=self.source[e['start']:end],closed=True)
            self.active=None
    def finish(self):
        self.close()
        if self.active is not None:self.issues.append('UNCLOSED_ANCHOR')
        for e in self.entries:
            e['byte_start']=len(self.source[:e['start']].encode('utf-8'));e['byte_end']=len(self.source[:e['end']].encode('utf-8'))
        return self.entries,self.issues
def inspect_html(body,charset='utf-8'):
    if charset and charset.casefold() not in ['utf-8','utf8','us-ascii','ascii']:return dict(status='UNSUPPORTED_DECLARED_CHARSET',entries=[],issues=[],identity=False,pointers=[])
    try:text=body.decode('ascii' if charset and charset.casefold() in ['ascii','us-ascii'] else 'utf-8')
    except UnicodeDecodeError:return dict(status='TEXT_DECODE_FAILURE',entries=[],issues=[],identity=False,pointers=[])
    parser=Inventory(text);parser.feed(text);entries,issues=parser.finish();meta={};canonical=False
    for e in entries:
        if e['duplicate_attributes']:continue
        a=dict(e['attributes'])
        if e['tag']=='meta':
            key=(a.get('name') or a.get('property') or '').casefold();meta.setdefault(key,[]).append(a.get('content') or '')
        if e['tag']=='link' and 'canonical' in (a.get('rel') or '').casefold().split() and a.get('href')==URL:canonical=True
    identity=canonical or (any(v.strip().casefold()=='ars notaria' for v in meta.get('citation_title',[])) and any(re.search(r'\brose\b',v,re.I) for v in meta.get('citation_author',[])) and any(v.strip().casefold()=='hermes' for v in meta.get('citation_journal_title',[])) and any(re.search(r'(?<!\d)1874(?!\d)',v) for v in meta.get('citation_publication_date',[])+meta.get('citation_date',[])))
    pointers=[]
    for index,e in enumerate(entries):
        if e['duplicate_attributes']:continue
        a=dict(e['attributes']);value=None;role=None
        if e['tag']=='meta' and (a.get('name') or a.get('property') or '').casefold()=='citation_pdf_url':value=a.get('content');role='citation_pdf_url'
        elif e['tag']=='a' and e['closed']:
            label=' '.join([e['label'],a.get('aria-label') or '',a.get('title') or '']).casefold()
            if re.search(r'\b(pdf|fulltext|viewer)\b|full\s+text|view\s+article|read\s+article|read\s+online',label):value=a.get('href');role='labelled_work_anchor'
        if value and work_url(value):pointers.append(dict(entry_index=index,decoded_attribute=value,role=role,source_start=e['start'],source_end=e['end'],source_literal=e['raw']))
    if not identity or issues:pointers=[]
    return dict(status='LITERAL_METADATA_INSPECTED',entries=entries,issues=issues,identity=bool(identity),identity_role='matching_citation_metadata_or_unchanged_canonical_context',pointers=pointers)
