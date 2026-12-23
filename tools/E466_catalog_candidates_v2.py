from html.parser import HTMLParser
import re,urllib.parse
class CatalogRows(HTMLParser):
    def __init__(self):super().__init__();self.active=False;self.uldepth=0;self.row=None;self.spans=[];self.rows=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='ul':
            if not self.active and a.get('class')=='ul_documents':self.active=True;self.uldepth=1
            elif self.active:self.uldepth+=1
        if not self.active:return
        if tag=='li':
            if self.row is not None:raise ValueError('Nested document rows unsupported')
            self.row=dict(item_id_text='',origin_text='',hrefs=[])
        if self.row is not None:
            if tag=='span':self.spans.append(a.get('class',''))
            if tag=='a' and a.get('href'):self.row['hrefs'].append(a['href'])
    def handle_endtag(self,tag):
        if not self.active:return
        if tag=='span' and self.spans:self.spans.pop()
        if tag=='li' and self.row is not None:self.rows.append(self.row);self.row=None;self.spans=[]
        if tag=='ul':
            self.uldepth-=1
            if not self.uldepth:self.active=False
    def handle_data(self,text):
        if self.row is None:return
        if 'item-id' in self.spans:self.row['item_id_text']+=text
        if 'item-origin' in self.spans:self.row['origin_text']+=text
def interval(text):
    date=text.strip();qualifier=None
    for prefix in ['ca. ','circa ']:
        if date.startswith(prefix):date=date[len(prefix):];qualifier=prefix.strip()
    if re.fullmatch(r'\d{4}',date):return dict(status='parsed',interval=[int(date),int(date)],qualifier=qualifier)
    match=re.fullmatch(r'(\d{4})[-–](\d{4})',date) or re.fullmatch(r'between (\d{4}) and (\d{4})',date)
    if match:
        a,b=map(int,match.groups())
        if a<=b:return dict(status='parsed',interval=[a,b],qualifier=qualifier)
    match=re.fullmatch(r'(\d{1,2})(?:st|nd|rd|th) century',date)
    if match:
        n=int(match.group(1))
        if n>=1:return dict(status='parsed',interval=[(n-1)*100+1,n*100],qualifier=qualifier)
    return dict(status='UNKNOWN_DATE_FORMAT',interval=None,qualifier=qualifier)
def ledger(html):
    parser=CatalogRows();parser.feed(html);out=[];seen=set()
    for ordinal,r in enumerate(parser.rows):
        if not r['item_id_text']:raise ValueError('Missing item identifier')
        seen.add(r['item_id_text']);origin=r['origin_text'];trim=origin[1:-1] if origin.startswith('(') and origin.endswith(')') else origin;parts=trim.split(', ',2);place=parts[0] if parts else '';date=parts[1] if len(parts)>=2 else '';d=interval(date);geographic=bool(re.search(r'\b(?:India|Nepal)\b',place,re.I));inside=d['interval'] is not None and 1250<=d['interval'][0]<=d['interval'][1]<=1650;eligible=geographic and inside;status='PERIOD_PLACE_CANDIDATE' if eligible else ('UNKNOWN_DATE' if geographic and d['interval'] is None else 'EXCLUDED_PLACE_OR_PERIOD');links=[urllib.parse.urljoin('https://openn.library.upenn.edu/html/0001.html',v) for v in r['hrefs']];tei=[v for v in links if v.endswith('_TEI.xml')];browse=[v for v in links if '/Data/0001/html/' in v and v.endswith('.html')];assert len(tei)==len(browse)==1;out.append(dict(source_ordinal=ordinal,item_id_text=r['item_id_text'],origin_text=origin,place_field=place,date_field=date,date_parse=d,geographic_candidate=geographic,eligible=eligible,status=status,browse_url=browse[0],tei_url=tei[0]))
    return out
