from html.parser import HTMLParser
import html,re,ipaddress,hashlib
from urllib.parse import urlsplit,urljoin
from tools.E937_seed import URL,CAP
class Tape(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.events=[]
 def push(self,v):
  if len(self.events)>=100000:raise ValueError('event cap')
  self.events.append(v)
 def handle_starttag(self,t,a):self.push(('start',t,(self.get_starttag_text(),a)))
 def handle_endtag(self,t):self.push(('end',t,None))
 def handle_data(self,s):self.push(('data',None,s))
 def handle_startendtag(self,t,a):self.handle_starttag(t,a);self.handle_endtag(t)
def resolve(href):
 if href is None or href.strip()==''or any(c in html.unescape(href)for c in ['?','#']):return None
 try:
  uri=urljoin(URL,html.unescape(href))
  v=urlsplit(uri);host=v.hostname
  if not uri.isascii()or len(uri)>2048 or v.scheme not in ('http','https')or host is None or '.'not in host or v.username is not None or v.password is not None or v.port is not None or v.query!=''or v.fragment!='':return None
  for part in host.split('.'):
   if re.fullmatch('[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?',part)is None:return None
  try:ipaddress.ip_address(host);return None
  except ValueError:return uri
 except(ValueError,TypeError):return None
def normalize(raw):
 if type(raw)!=bytes or len(raw)>CAP:raise ValueError('source cap')
 parser=Tape();parser.feed(raw.decode('utf-8-sig','strict'));parser.close();skip=[];active=[];anchors=[];segments=[];size=0
 for op,tag,payload in parser.events:
  if op=='start'and tag in ('script','style'):skip.append(tag);continue
  if skip:
   if op=='end'and tag==skip[-1]:skip.pop()
   continue
  value=payload if op=='data'else'\n';size+=len(value.encode('utf8'))*(1+len(active))
  if size>8388608:raise ValueError('text cap')
  segments.append(value)
  for n in active:anchors[n]['label']+=value
  if op=='start'and tag=='a':
   if len(anchors)==512:raise ValueError('anchor cap')
   starttag,attributes=payload;attrs=[v for k,v in attributes if k=='href'];matches=list(re.finditer(r'\bhref\s*=\s*(?:"([^"]*)"|\x27([^\x27]*)\x27|([^\s>]+))',starttag,re.I));literal=None
   if len(attrs)==len(matches)==1:
    text=''.join(v for v in matches[0].groups()if v is not None)
    if html.unescape(text)==attrs[0]:literal=text
   anchors.append(dict(index=len(anchors),complete=False,label='',raw_href=literal));active.append(len(anchors)-1)
  elif op=='end'and tag=='a'and active:anchors[active.pop()]['complete']=True
 full=' '.join(''.join(segments).split());public=[]
 for row in anchors:
  row['label']=' '.join(row['label'].split())
  if len(row['label'])>256 or(row['raw_href']is not None and len(row['raw_href'])>2048):raise ValueError('anchor cap')
  row['public_static_URL']=resolve(row['raw_href'])if row['complete']else None
  if row['public_static_URL']is not None:public.append(dict(index=row['index'],label=row['label'],literal_href=row['raw_href'],derived_URL=row['public_static_URL']))
 window=full[:8000]
 return dict(text_window=window,full_text_scalars=len(full),window_scalars=len(window),unread_remainder_scalars=len(full)-len(window),
  full_text_UTF8_SHA256=hashlib.sha256(full.encode('utf8')).hexdigest(),window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),
  unread_remainder_UTF8_SHA256=hashlib.sha256(full[8000:].encode('utf8')).hexdigest(),anchors=anchors,public_complete_anchor_count=len(public),
  displayed_links=public if len(public)<=20 else'WHOLE_LINK_LIST_OMITTED_COUNT_LIMIT',source_order_not_DOM_or_raw_orthography=True,shared_HTMLParser=True)
