"""Strict inert article-identity and literal citation PDF pointer admission."""
from html.parser import HTMLParser
from urllib.parse import urlsplit
import re
from src.corpus.inert_html_document import decode_document

def normalized(s):return ' '.join(s.casefold().split())

class Inventory(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True);self.text=text;self.lines=[0]
        for m in re.finditer('\n',text):self.lines.append(m.end())
        self.metas=[];self.anchors=[];self.title=[];self.intitle=False;self.ignored=[];self.nodes=[];self.open_anchor=None
    def handle_starttag(self,tag,attrs):
        row,col=self.getpos();start=self.lines[row-1]+col;raw=self.get_starttag_text();a=dict(attrs)
        record=dict(start=start,end=start+len(raw),raw=raw,attributes=attrs)
        if tag=='meta':self.metas.append(dict(ordinal=len(self.metas),**record))
        if tag=='a' and 'href' in a:
            self.anchors.append(dict(ordinal=len(self.anchors),href=a['href'],label='',**record));self.open_anchor=self.anchors[-1]
        if tag=='title':self.intitle=True
        if tag in ['script','style']:self.ignored.append(tag)
    def handle_endtag(self,tag):
        if tag=='title':self.intitle=False
        if tag=='a':self.open_anchor=None
        if tag in self.ignored:self.ignored.remove(tag)
    def handle_data(self,data):
        if self.intitle:self.title.append(data)
        if not self.ignored:
            self.nodes.append(data)
            if self.open_anchor is not None:self.open_anchor['label']+=data

def admit_metadata(body,charset,metadata_url):
    decoded=decode_document(body,charset);p=Inventory(decoded['text']);p.feed(decoded['text']);p.close()
    title=' '.join(''.join(p.title).split());meta={}
    for m in p.metas:
        a=dict(m['attributes']);name=normalized(a.get('name',''))
        if name:meta.setdefault(name,[]).append(a.get('content',''))
    failures=[];nt=normalized(title)
    if not ('ars notaria' in nt and 'jstor' in nt):failures.append('TITLE_IDENTITY')
    wanted={'citation_title':{'ars notaria'},'citation_author':{'valentin rose','rose, valentin','rose,valentin'},
            'citation_journal_title':{'hermes'},'citation_firstpage':{'303'},'citation_lastpage':{'326'}}
    for key,allowed in wanted.items():
        values=meta.get(key,[])
        if not values or any(normalized(v) not in allowed for v in values):failures.append('FIELD_'+key)
    dates=meta.get('citation_date',[])+meta.get('citation_publication_date',[])
    if not dates or any(re.fullmatch(r'1874(?:[-/]\d{1,2}(?:[-/]\d{1,2})?)?',v.strip()) is None for v in dates):failures.append('DATE_IDENTITY')
    visible=normalized(' '.join(p.nodes))
    if any(s in visible for s in ['verify you are human','checking your browser','access denied','enable javascript and cookies to continue']):failures.append('CHALLENGE_TEXT')
    pdf_records=[m for m in p.metas if normalized(dict(m['attributes']).get('name',''))=='citation_pdf_url']
    values=list(dict.fromkeys(dict(m['attributes']).get('content','') for m in pdf_records))
    lead=None;lead_reason='IDENTITY_NOT_READY' if failures else None
    if not failures:
        if len(values)!=1 or not values[0]:lead_reason='ABSENT_OR_AMBIGUOUS_LITERAL_PDF'
        else:
            value=values[0]
            try:
                u=urlsplit(value);host=u.hostname or '';port=u.port
                allowed=u.scheme=='https' and (host=='jstor.org' or host.endswith('.jstor.org')) and u.username is None and u.password is None and port in [None,443] and not u.fragment and value!=metadata_url
            except ValueError:allowed=False
            if allowed:lead=dict(url=value,source_meta=pdf_records[0],identical_occurrences=len(pdf_records))
            else:lead_reason='DISALLOWED_LITERAL_PDF_URL'
    return dict(decoded=decoded,title=title,metas=p.metas,anchors=p.anchors,citation_fields=meta,
                identity_qualified=not failures,identity_failures=failures,PDF_lead=lead,PDF_lead_reason=lead_reason,
                source_execution=False,unfetched_assets=True,identity_scope='Rose1874 article metadata only; no medieval attribution/rules/translation')
