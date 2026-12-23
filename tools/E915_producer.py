"""A: active streaming block collection and metadata selection, not HTML execution."""
from html.parser import HTMLParser
from html import unescape
from urllib.parse import urljoin,urlsplit,parse_qsl
import re,ipaddress
from tools.E915_seed import URL,CAP
TAGS={'title','h1','h2','h3','h4','p','li','a'}
def href_literal(raw,attrs):
 values=[v for k,v in attrs if k=='href']
 if len(values)!=1:return None
 found=re.findall(r'\bhref\s*=\s*(?:"([^"]*)"|\x27([^\x27]*)\x27|([^\s>]+))',raw,re.I)
 value=next((v for v in found[0]if v!=''),'')if len(found)==1 else None
 return value if value is not None and unescape(value)==values[0]else None
class Collector(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.rows=[];self.active=[];self.skip=[];self.total=0
 def handle_starttag(self,tag,attrs):
  if tag in ['script','style']:self.skip.append(tag);return
  if self.skip:return
  if tag in TAGS:
   if len(self.rows)>=4096 or len(self.active)>=64:raise ValueError('HTML block cap')
   n=len(self.rows);raw=self.get_starttag_text();self.rows.append(dict(index=n,kind=tag,complete=False,parsed_text='',text='',raw_href=href_literal(raw,attrs)if tag=='a'else None));self.active.append(n)
 def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs);self.handle_endtag(tag)
 def handle_data(self,data):
  if self.skip:return
  for n in self.active:
   self.total+=len(data.encode('utf8'));self.rows[n]['parsed_text']+=data
   if self.total>8*2**20 or len(self.rows[n]['parsed_text'])>16384:raise ValueError('HTML text cap')
 def handle_endtag(self,tag):
  if self.skip:
   if tag==self.skip[-1]:self.skip.pop()
   return
  for n in reversed(self.active):
   if self.rows[n]['kind']==tag:self.rows[n]['complete']=True;self.active.remove(n);break
 def result(self):
  for row in self.rows:row['text']=' '.join(row['parsed_text'].split())
  return self.rows
def link(row):
 raw=row['raw_href'];text=row['text'].lower();resolved=None
 if not row['complete']or len(row['text'])>256 or raw is None or len(raw)>2048:why='INCOMPLETE_OR_LINK_FIELD_CAP'
 elif not any(t in text for t in ['download','release','ground truth','ground-truth','annotation','repository','github','zenodo']):why='LINK_TEXT_NOT_RELEASE_LEAD'
 elif not raw.strip()or raw.strip().startswith('#'):why='EMPTY_OR_FRAGMENT_ONLY'
 else:
  resolved=urljoin(URL,unescape(raw));why='UNSAFE_OR_UNQUALIFIED_HTTPS_LOCATOR'
  try:
   v=urlsplit(resolved);host=v.hostname;port=v.port
   normal=v.scheme=='https'and host is not None and host.isascii()and '.'in host and v.username is None and v.password is None and port in [None,443]
   normal=normal and all(re.fullmatch(r'[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?',p)for p in host.split('.'))
   if normal:
    try:ipaddress.ip_address(host);normal=False
    except ValueError:pass
   normal=normal and not any(any(t in k.lower()for t in ['token','auth','key','signature','session','password'])for k,_ in parse_qsl(v.query,keep_blank_values=True))
   if normal:why='ELIGIBLE_STATIC_RELEASE_LEAD_ONLY'
  except (ValueError,TypeError):pass
 return dict(block_index=row['index'],eligible=why=='ELIGIBLE_STATIC_RELEASE_LEAD_ONLY',reason=why,raw_href=raw,resolved_URL=resolved)
def base_normalize(raw):
 if type(raw)is not bytes or len(raw)>CAP:raise ValueError('HTML bytes cap')
 text=raw.decode('utf-8-sig',errors='strict')
 if any(0xD800<=ord(c)<=0xDFFF for c in text):raise ValueError('scalar')
 p=Collector();p.feed(text);p.close();blocks=p.result();ident=[];annotations=[];links=[]
 for row in blocks:
  if row['kind']in ['title','h1','h2','h3','h4']and row['complete']and re.search(r'DIVA[- ]?HisDB',row['text'],re.I|re.ASCII):ident.append(row['index'])
  if row['kind']in ['p','li']:
   s=row['text'].lower();okay=row['complete']and len(s)<=1024 and any(t in s for t in ['ground truth','ground-truth','annotation','annotated'])and any(t in s for t in ['pixel','region','ink','binar'])
   annotations.append(dict(block_index=row['index'],eligible=bool(okay)))
  if row['kind']=='a':links.append(link(row))
 eligible=[x for x in links if x['eligible']]
 return dict(blocks=blocks,identity_block_indices=ident,annotation_candidates=annotations,release_candidates=links,
  selected_release=eligible[0]if eligible else None,
  prediction_pass=bool(ident)and any(x['eligible']for x in annotations)and bool(eligible),
  shared_HTMLParser_not_independent_HTML_engine=True,derived_text_not_raw_orthography=True,
  source_claims_not_verified_masks_letters_rights_or_native_evidence=True)

from tools.E915_named import analyze
def normalize(raw):
 m=base_normalize(raw)
 m["secondary_generic_prediction_ignored"]=m["prediction_pass"]
 m.update(analyze(m))
 m["prediction_pass"]=m["named_prediction_pass"]
 return m
