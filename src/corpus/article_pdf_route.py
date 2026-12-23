"""Literal source-bound PDF route selection; never guesses or executes a route."""
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
import html,json,re

ARTICLE='scrip_0036-9772_2008_num_62_1_3985'
DOI='10.3406/scrip.2008.3985'
TITLE='Did John of Tilbury write an Ars notaria?'

def qualify_route(base,literal):
    if any(t in literal for t in ['{','}','<','>','+','${','\\']):return None,'template_or_nonliteral'
    try:url=urljoin(base,literal);parsed=urlsplit(url);port=parsed.port
    except ValueError:return None,'malformed_URL'
    if parsed.scheme!='https' or parsed.hostname not in ('persee.fr','www.persee.fr'):return None,'off_host_or_scheme'
    if parsed.username is not None or parsed.password is not None or port not in (None,443):return None,'credentials_or_port'
    if parsed.query or parsed.fragment:return None,'query_or_fragment'
    if not parsed.path.lower().endswith('.pdf'):return None,'not_PDF_path'
    if ARTICLE not in parsed.path:return None,'wrong_article'
    return url,'eligible'

class MetadataParser(HTMLParser):
    def __init__(self,text,base):
        super().__init__(convert_charrefs=True)
        self.source=text;self.base=base;self.starts=[0]+[m.end() for m in re.finditer('\n',text)]
        self.candidates=[];self.titles=[];self.in_title=False;self.title_parts=[];self.meta=[]
    def current_position(self):
        line,col=self.getpos();return self.starts[line-1]+col
    def record(self,priority,kind,key,value):
        raw=self.get_starttag_text();position=self.current_position()
        matches=list(re.finditer(r'\b'+re.escape(key)+r'\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s>]+))',raw,re.I|re.S))
        if len(matches)!=1:return
        match=matches[0];group=next(i for i in (1,2,3) if match[i] is not None)
        literal=match[group]
        if html.unescape(literal)!=value:return
        start=position+match.start(group);url,reason=qualify_route(self.base,value)
        self.candidates.append(dict(priority=priority,kind=kind,start=start,end=start+len(literal),
                                    raw_literal=literal,decoded_literal=value,resolved_url=url,reason=reason))
    def handle_starttag(self,tag,attrs):
        values=dict(attrs)
        if tag=='title':self.in_title=True;self.title_parts=[]
        if tag=='meta':
            name=(values.get('name') or values.get('property') or '').lower();value=values.get('content') or ''
            if name in {'citation_title','citation_author','citation_doi','citation_journal_title',
                        'citation_publication_date','citation_pdf_url','citation_id','og:title',
                        'dc.title','dc.identifier','dc.date','dc.creator','dc.rights','license'}:
                self.meta.append(dict(name=name,content=value))
            if name in ('citation_title','og:title','dc.title'):self.titles.append(value)
            if name=='citation_pdf_url':self.record(1,'citation_pdf_url','content',value)
        if tag=='link' and values.get('rel','').lower()=='alternate' and values.get('type','').lower()=='application/pdf':
            self.record(2,'alternate_pdf','href',values.get('href') or '')
        if tag=='a' and 'pdf' in (values.get('href') or '').lower():self.record(3,'PDF_anchor','href',values.get('href') or '')
    def handle_endtag(self,tag):
        if tag=='title' and self.in_title:self.titles.append(''.join(self.title_parts));self.in_title=False
    def handle_data(self,data):
        if self.in_title:self.title_parts.append(data)

def select_pdf_route(text,base):
    parser=MetadataParser(text,base);parser.feed(text);parser.close()
    candidates=parser.candidates
    # Only complete literal quoted metadata values, never concatenated templates.
    for match in re.finditer(r'"(?:[^"\\]|\\.)*"',text):
        try:value=json.loads(match[0])
        except json.JSONDecodeError:continue
        if '.pdf' not in value.lower():continue
        before=text[:match.start()].rstrip();after=text[match.end():].lstrip()
        if before.endswith('+') or after.startswith('+'):
            continue
        start=match.start()+1;raw=match[0][1:-1];url,reason=qualify_route(base,html.unescape(value))
        candidates.append(dict(priority=4,kind='complete_literal_metadata',start=start,end=match.end()-1,
                               raw_literal=raw,decoded_literal=html.unescape(value),resolved_url=url,reason=reason))
    ordered=sorted(candidates,key=lambda r:(r['priority'],r['start']))
    chosen=next((r for r in ordered if r['resolved_url'] is not None),None)
    titles=[' '.join(t.split()).casefold() for t in parser.titles]
    identity=(ARTICLE in text and DOI in text and any(TITLE.casefold() in t for t in titles))
    return dict(identity_qualified=identity,titles=parser.titles,metadata=parser.meta,candidates=ordered,
                selected=chosen if identity else None,source_execution=False,
                identity_policy='Exact article ID/DOI and title in recognized title metadata')
