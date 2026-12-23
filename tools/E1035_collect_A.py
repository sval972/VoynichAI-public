"""A: active streaming block collection and metadata selection, not HTML execution."""
from html.parser import HTMLParser
from html import unescape
from urllib.parse import urljoin,urlsplit,parse_qsl
import re,ipaddress
CAP=2**21
TAGS={'title','h1','h2','h3','p','li','a'}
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
def collect(raw):
 if type(raw)is not bytes or len(raw)>CAP:raise ValueError('HTML bytes cap')
 text=raw.decode('utf-8-sig','strict')
 if any(0xD800<=ord(c)<=0xDFFF for c in text):raise ValueError('Unicode scalar')
 p=Collector();p.feed(text);p.close();return p.result()
