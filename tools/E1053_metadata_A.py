import hashlib,re
from html.parser import HTMLParser
class Cap(ValueError):
 def __init__(self,status):self.status=status
def select(values,p):
 if not values:return False,'MISSING_HREF',None
 if len(values)!=1:return False,'AMBIGUOUS_HREF',None
 href=values[0]
 if type(href)is not str:return False,'NONSTRING_HREF',None
 if href.startswith(p['absolute_prefix']):suffix=href[len(p['absolute_prefix']):];url=href
 elif href.startswith(p['relative_prefix']):suffix=href[len(p['relative_prefix']):];url='https://arxiv.org'+href
 else:return False,'ROUTE_OR_VERSION',None
 if re.fullmatch('[A-Za-z0-9][A-Za-z0-9._~+/-]{0,239}',suffix)is None or any(x in ['', '.', '..']for x in suffix.split('/')):return False,'UNSUPPORTED_NAME',None
 return True,'VERSION_BOUND_ANCILLARY_POINTER_ONLY',url
class Collector(HTMLParser):
 def __init__(self,text,p):
  super().__init__(convert_charrefs=True);self.text=text;self.p=p;self.rows=[];self.attributes=0;self.starts=[0]+[i+1 for i,c in enumerate(text)if c=='\n']
 def handle_starttag(self,tag,attrs):
  if tag!='a':return
  if len(self.rows)>=self.p['anchor_cap']:raise Cap('CENSORED_ANCHORS')
  if len(attrs)>self.p['per_anchor_attribute_cap']or self.attributes+len(attrs)>self.p['total_attribute_cap']:raise Cap('CENSORED_ATTRIBUTES')
  self.attributes+=len(attrs);line,col=self.getpos();start=self.starts[line-1]+col;raw=self.get_starttag_text();assert self.text[start:start+len(raw)]==raw;values=[v for k,v in attrs if k=='href'];eligible,reason,url=select(values,self.p)
  self.rows.append(dict(ordinal=len(self.rows),span=[start,start+len(raw)],raw_starttag=raw,attributes=[[k,v]for k,v in attrs],href_values=values,eligible=eligible,reason=reason,resolved_URL=url))
 def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs)
def project(raw,p):
 if type(raw)is not bytes:raise ValueError('raw type')
 f=dict(status='CENSORED_RAW',raw_bytes=len(raw),raw_SHA256=hashlib.sha256(raw).hexdigest(),source_scalars=None,anchor_count=None,attribute_count=None,eligible_occurrence_count=None,unique_candidate_URLs=None,selected_URL=None,prediction_pass=None,anchors=None)
 if len(raw)>p['raw_cap']:return f
 try:text=raw.decode('utf8','strict')
 except UnicodeError:f['status']='REFUSED_UTF8';return f
 f['source_scalars']=len(text);collector=Collector(text,p)
 try:
  collector.feed(text);collector.close();candidates=[];eligible=0
  for row in collector.rows:
   if row['eligible']:
    eligible+=1
    if row['resolved_URL']not in candidates:candidates.append(row['resolved_URL'])
  if eligible>p['occurrence_cap']or len(candidates)>p['candidate_cap']:raise Cap('CENSORED_CANDIDATES')
 except Cap as error:f['status']=error.status;return f
 f.update(status='COMPLETE',anchor_count=len(collector.rows),attribute_count=collector.attributes,eligible_occurrence_count=eligible,unique_candidate_URLs=candidates,selected_URL=candidates[0]if candidates else None,prediction_pass=bool(candidates),anchors=collector.rows);return f
