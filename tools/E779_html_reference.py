"""Separate entity predicates and HTMLParser collector/selection, no producer import."""
from html.parser import HTMLParser
from urllib.parse import urlparse
import re
EXPECTED='https://www.jstor.org/stable/4471313'
def reference_entity(r,body):
    conditions=[r.get('url')==EXPECTED,r.get('resolved_url')==EXPECTED,r.get('status')==200,r.get('error') is None,r.get('content_type')=='text/html',r.get('content_encoding','identity').lower() in ('','identity'),0<len(body)<=8*1024*1024]
    stream=r.get('stream',{}) or {}
    conditions.extend([stream.get('complete') is True,stream.get('eof_seen') is True,stream.get('termination')=='eof',stream.get('exception') is None,stream.get('declared_length_matches') is not False,stream.get('automatic_retry') is False,stream.get('unclassified_error_fragments_appended_to_entity') is False])
    if not all(conditions):return False
    prefix=body[:512].lower().lstrip(bytes([239,187,191,32,9,13,10]));valid=prefix.startswith(b'<!doctype html') or prefix.startswith(b'<html')
    if not valid:return False
    # Independent bounded title scan (not the producer's title regexp).
    low=body.lower();cursor=0
    while True:
        start=low.find(b'<title',cursor)
        if start<0:break
        right=start+6
        if right<len(low) and low[right:right+1] not in [b'>',b' ',b'\t',b'\r',b'\n',b'/']:cursor=right;continue
        a=low.find(b'>',right);end=low.find(b'</title',a+1)
        if a<0 or end<0:break
        text=low[a+1:end]
        for forbidden in [b'just a moment',b'access denied',b'attention required',b'verify you are human',b'bot check',b'captcha']:
            if text.find(forbidden)>=0:return False
        cursor=end+7
    return True
def reference_url(value):
    try:p=urlparse(value)
    except ValueError:return False
    h=(p.hostname or '').lower().split('.')
    if p.scheme not in ('http','https') or p.username is not None or p.password is not None or len(h)<2 or h[-2:]!=['jstor','org'] or any(ord(c)<32 or c.isspace() for c in value):return False
    if any(p.path.lower().find(t)>=0 for t in ('/login','/terms','/publisher','/about')):return False
    return p.path.split('/') in [['','stable','4471313'],['','stable','pdf','4471313.pdf']]
class Collector(HTMLParser):
    def __init__(self,source):
        super().__init__(convert_charrefs=True);self.text=source;self.records=[];self.open_record=None;self.problems=[]
    def position(self):
        line,col=self.getpos();offset=0
        for i in range(1,line):offset=self.text.index('\n',offset)+1
        return offset+col
    def handle_starttag(self,tag,attributes):
        if tag in ('meta','link','a'):
            begin=self.position();literal=self.get_starttag_text();keys=[k for k,v in attributes]
            row={'tag':tag,'start':begin,'end':begin+len(literal),'raw':literal,'attributes':[list(x) for x in attributes],'duplicate_attributes':any(keys.count(k)>1 for k in keys),'label':'','closed':tag!='a'}
            self.records.append(row)
            if tag=='a':
                if self.open_record is not None:self.problems.append('NESTED_ANCHOR')
                self.open_record=row
    def handle_data(self,text):
        if self.open_record is not None:self.open_record['label']+=text
    def handle_endtag(self,tag):
        if tag=='a' and self.open_record is not None:
            begin=self.position();end=self.text.index('>',begin)+1;row=self.open_record;row['end']=end;row['raw']=self.text[row['start']:end];row['closed']=True;self.open_record=None
    def result(self):
        self.close()
        if self.open_record is not None:self.problems.append('UNCLOSED_ANCHOR')
        for row in self.records:
            row['byte_start']=len(self.text[0:row['start']].encode('utf8'));row['byte_end']=len(self.text[0:row['end']].encode('utf8'))
        return self.records,self.problems
def reference_inspect(body,charset='utf-8'):
    encoding=(charset or 'utf-8').lower()
    if encoding not in ('utf-8','utf8','ascii','us-ascii'):return dict(status='UNSUPPORTED_DECLARED_CHARSET',entries=[],issues=[],identity=False,pointers=[])
    try:source=body.decode('ascii' if encoding in ('ascii','us-ascii') else 'utf8')
    except UnicodeDecodeError:return dict(status='TEXT_DECODE_FAILURE',entries=[],issues=[],identity=False,pointers=[])
    c=Collector(source);c.feed(source);entries,issues=c.result();fields=[];canon=False
    for row in entries:
        if row['duplicate_attributes']:continue
        attrs={k:v for k,v in row['attributes']}
        if row['tag']=='meta':fields.append(((attrs.get('name') or attrs.get('property') or '').lower(),attrs.get('content') or ''))
        if row['tag']=='link' and 'canonical' in (attrs.get('rel') or '').lower().split() and attrs.get('href')==EXPECTED:canon=True
    vals=lambda name:[v for k,v in fields if k==name]
    identity=canon or (any(v.strip().lower()=='ars notaria' for v in vals('citation_title')) and any('rose' in re.findall(r'\w+',v.lower()) for v in vals('citation_author')) and any(v.strip().lower()=='hermes' for v in vals('citation_journal_title')) and any('1874' in re.findall(r'\d+',v) for v in vals('citation_date')+vals('citation_publication_date')))
    selected=[]
    for index,row in enumerate(entries):
        if row['duplicate_attributes']:continue
        a=dict(row['attributes']);url=None;role=None
        if row['tag']=='meta' and (a.get('name') or a.get('property') or '').lower()=='citation_pdf_url':url=a.get('content');role='citation_pdf_url'
        if row['tag']=='a' and row['closed']:
            words=' '.join((row['label'],a.get('aria-label') or '',a.get('title') or '')).lower();tokens=re.findall(r'\w+',words)
            labelled=any(t in tokens for t in ['pdf','fulltext','viewer']) or any(re.search(pattern,words) for pattern in [r'full\s+text',r'view\s+article',r'read\s+article',r'read\s+online'])
            if labelled:url=a.get('href');role='labelled_work_anchor'
        if url and reference_url(url):selected.append(dict(entry_index=index,decoded_attribute=url,role=role,source_start=row['start'],source_end=row['end'],source_literal=row['raw']))
    if not identity or issues:selected=[]
    return dict(status='LITERAL_METADATA_INSPECTED',entries=entries,issues=issues,identity=bool(identity),identity_role='matching_citation_metadata_or_unchanged_canonical_context',pointers=selected)
