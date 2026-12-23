"""B: event tape then block reconstruction; shared HTMLParser dependency explicit."""
from html.parser import HTMLParser
import html,re,ipaddress
from urllib.parse import urljoin,urlsplit,parse_qsl
CAP=2**21
class Tape(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.events=[]
 def handle_starttag(self,t,a):self.events.append(('start',t,(self.get_starttag_text(),a)))
 def handle_endtag(self,t):self.events.append(('end',t,None))
 def handle_startendtag(self,t,a):self.handle_starttag(t,a);self.handle_endtag(t)
 def handle_data(self,s):self.events.append(('data',None,s))
def collect(raw):
 if type(raw)!=bytes or len(raw)>CAP:raise ValueError('cap')
 s=raw.decode('utf-8-sig','strict')
 if any(ord(c)>=0xD800 and ord(c)<=0xDFFF for c in s):raise ValueError('Unicode')
 tape=Tape();tape.feed(s);tape.close();records=[];open_ids=[];ignored=[];attached=0
 for op,tag,value in tape.events:
  if op=='start'and tag in ('script','style'):ignored.append(tag);continue
  if ignored:
   if op=='end'and tag==ignored[-1]:ignored.pop()
   continue
  if op=='start'and tag in ('title','h1','h2','h3','p','li','a'):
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
 for row in records:row['text']=' '.join(row['parsed_text'].split())
 return records
