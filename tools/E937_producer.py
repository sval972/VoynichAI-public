from html.parser import HTMLParser
from html import unescape
from urllib.parse import urljoin,urlsplit
import re,ipaddress,hashlib
from tools.E937_seed import URL,CAP
def literal(raw,attrs):
 values=[v for k,v in attrs if k=='href'];found=re.findall(r'\bhref\s*=\s*(?:"([^"]*)"|\x27([^\x27]*)\x27|([^\s>]+))',raw,re.I)
 if len(values)!=1 or len(found)!=1:return None
 v=next((x for x in found[0]if x!=''),'');return v if unescape(v)==values[0]else None
def locator(raw):
 if raw is None or not raw.strip()or '?'in unescape(raw)or'#'in unescape(raw):return None
 try:
  full=urljoin(URL,unescape(raw));v=urlsplit(full)
  if len(full)>2048 or not full.isascii()or v.scheme not in ['http','https']or v.hostname is None or v.username is not None or v.password is not None or v.port is not None or v.query or v.fragment:return None
  if '.'not in v.hostname or any(not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?',x)for x in v.hostname.split('.')):return None
  try:ipaddress.ip_address(v.hostname);return None
  except ValueError:pass
  return full
 except(ValueError,TypeError):return None
class Collect(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.parts=[];self.anchors=[];self.active=[];self.skip=[];self.events=0;self.bytes=0
 def count(self):
  self.events+=1
  if self.events>100000:raise ValueError('event cap')
 def add(self,text):
  self.bytes+=len(text.encode('utf8'))*(1+len(self.active))
  if self.bytes>8*2**20:raise ValueError('text cap')
  self.parts.append(text)
  for n in self.active:self.anchors[n]['label']+=text
 def handle_starttag(self,tag,attrs):
  self.count()
  if tag in ['script','style']:self.skip.append(tag);return
  if self.skip:return
  self.add('\n')
  if tag=='a':
   if len(self.anchors)>=512:raise ValueError('anchor cap')
   self.anchors.append(dict(index=len(self.anchors),complete=False,label='',raw_href=literal(self.get_starttag_text(),attrs)));self.active.append(len(self.anchors)-1)
 def handle_endtag(self,tag):
  self.count()
  if self.skip:
   if tag==self.skip[-1]:self.skip.pop()
   return
  self.add('\n')
  if tag=='a'and self.active:self.anchors[self.active.pop()]['complete']=True
 def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs);self.handle_endtag(tag)
 def handle_data(self,text):
  self.count()
  if not self.skip:self.add(text)
def normalize(raw):
 if type(raw)is not bytes or len(raw)>CAP:raise ValueError('source cap')
 text=raw.decode('utf-8-sig','strict');p=Collect();p.feed(text);p.close();full=' '.join(''.join(p.parts).split());links=[]
 for row in p.anchors:
  row['label']=' '.join(row['label'].split())
  if len(row['label'])>256 or(row['raw_href']is not None and len(row['raw_href'])>2048):raise ValueError('anchor fields cap')
  resolved=locator(row['raw_href'])if row['complete']else None;links.append({**row,'public_static_URL':resolved})
 public=[dict(index=x['index'],label=x['label'],literal_href=x['raw_href'],derived_URL=x['public_static_URL'])for x in links if x['public_static_URL']is not None]
 window=full[:8000]
 return dict(text_window=window,full_text_scalars=len(full),window_scalars=len(window),unread_remainder_scalars=len(full)-len(window),
  full_text_UTF8_SHA256=hashlib.sha256(full.encode('utf8')).hexdigest(),window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),
  unread_remainder_UTF8_SHA256=hashlib.sha256(full[8000:].encode('utf8')).hexdigest(),anchors=links,public_complete_anchor_count=len(public),
  displayed_links=public if len(public)<=20 else'WHOLE_LINK_LIST_OMITTED_COUNT_LIMIT',source_order_not_DOM_or_raw_orthography=True,shared_HTMLParser=True)
