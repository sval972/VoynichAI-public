"""B: event tape then block reconstruction; shared HTMLParser dependency explicit."""
from html.parser import HTMLParser
import html,re,ipaddress
from urllib.parse import urljoin,urlsplit,parse_qsl
from tools.E915_seed import URL,CAP
class Tape(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.events=[]
 def handle_starttag(self,t,a):self.events.append(('start',t,(self.get_starttag_text(),a)))
 def handle_endtag(self,t):self.events.append(('end',t,None))
 def handle_startendtag(self,t,a):self.handle_starttag(t,a);self.handle_endtag(t)
 def handle_data(self,s):self.events.append(('data',None,s))
def base_normalize(raw):
 if type(raw)!=bytes or len(raw)>CAP:raise ValueError('cap')
 s=raw.decode('utf-8-sig','strict')
 if any(ord(c)>=0xD800 and ord(c)<=0xDFFF for c in s):raise ValueError('Unicode')
 tape=Tape();tape.feed(s);tape.close();records=[];open_ids=[];ignored=[];attached=0
 for op,tag,value in tape.events:
  if op=='start'and tag in ('script','style'):ignored.append(tag);continue
  if ignored:
   if op=='end'and tag==ignored[-1]:ignored.pop()
   continue
  if op=='start'and tag in ('title','h1','h2','h3','h4','p','li','a'):
   if len(records)==4096 or len(open_ids)==64:raise ValueError('block budget')
   href=None
   if tag=='a':
    starttag,attrs=value;matches=list(re.finditer(r'\bhref\s*=\s*(?:"([^"]*)"|\x27([^\x27]*)\x27|([^\s>]+))',starttag,re.IGNORECASE));attributes=[v for k,v in attrs if k=='href']
    if len(matches)==1 and len(attributes)==1:
     literal=''.join(x for x in matches[0].groups()if x is not None)
     if html.unescape(literal)==attributes[0]:href=literal
   records.append(dict(index=len(records),kind=tag,complete=False,parsed_text='',text='',raw_href=href));open_ids.append(len(records)-1)
  elif op=='end':
   choices=[n for n in open_ids if records[n]['kind']==tag]
   if choices:records[choices[-1]]['complete']=True;open_ids.remove(choices[-1])
  elif op=='data':
   for n in open_ids:
    records[n]['parsed_text']+=value;attached+=len(value.encode('utf8'))
    if attached>8388608 or len(records[n]['parsed_text'])>16384:raise ValueError('text budget')
 identity=[];annotations=[];locators=[]
 for row in records:
  row['text']=' '.join(row['parsed_text'].split());body=row['text'];low=body.lower();n=row['index']
  if row['kind']in ('title','h1','h2','h3','h4')and row['complete']and re.search('DIVA(?:-| )?HisDB',body,flags=re.IGNORECASE|re.ASCII):identity.append(n)
  if row['kind']in ('p','li'):
   yes=row['complete']and len(low)<=1024 and any(w in low for w in ('ground truth','ground-truth','annotation','annotated'))and any(w in low for w in ('pixel','region','ink','binar'))
   annotations.append(dict(block_index=n,eligible=bool(yes)))
  if row['kind']!='a':continue
  href=row['raw_href'];url=None
  if not row['complete']or len(body)>256 or href is None or len(href)>2048:reason='INCOMPLETE_OR_LINK_FIELD_CAP'
  elif all(t not in low for t in ('download','release','ground truth','ground-truth','annotation','repository','github','zenodo')):reason='LINK_TEXT_NOT_RELEASE_LEAD'
  elif href.strip()==''or href.strip()[0]=='#':reason='EMPTY_OR_FRAGMENT_ONLY'
  else:
   url=urljoin(URL,html.unescape(href));reason='UNSAFE_OR_UNQUALIFIED_HTTPS_LOCATOR'
   try:
    parsed=urlsplit(url);hostname=parsed.hostname
    allowed=parsed.scheme=='https'and hostname is not None and hostname.isascii()and hostname.count('.')>=1 and parsed.username is None and parsed.password is None and parsed.port in (None,443)
    if allowed:
     for label in hostname.split('.'):
      if re.fullmatch('[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?',label)is None:allowed=False
     try:ipaddress.ip_address(hostname);allowed=False
     except ValueError:pass
    if any(any(part in key.lower()for part in ('token','auth','key','signature','session','password'))for key,val in parse_qsl(parsed.query,keep_blank_values=True)):allowed=False
    if allowed:reason='ELIGIBLE_STATIC_RELEASE_LEAD_ONLY'
   except (ValueError,TypeError):pass
  locators.append(dict(block_index=n,eligible=reason=='ELIGIBLE_STATIC_RELEASE_LEAD_ONLY',reason=reason,raw_href=href,resolved_URL=url))
 eligible=[x for x in locators if x['eligible']]
 return dict(blocks=records,identity_block_indices=identity,annotation_candidates=annotations,release_candidates=locators,
  selected_release=eligible[0]if eligible else None,prediction_pass=bool(identity)and any(x['eligible']for x in annotations)and bool(eligible),
  shared_HTMLParser_not_independent_HTML_engine=True,derived_text_not_raw_orthography=True,
  source_claims_not_verified_masks_letters_rights_or_native_evidence=True)

from tools.E915_named_reference import analyze
def normalize(raw):
 m=base_normalize(raw)
 m["secondary_generic_prediction_ignored"]=m["prediction_pass"]
 m.update(analyze(m))
 m["prediction_pass"]=m["named_prediction_pass"]
 return m
