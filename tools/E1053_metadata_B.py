import hashlib,string
from html.parser import HTMLParser
class Limit(ValueError):
 def __init__(self,kind):self.kind=kind
def select(values,p):
 if len(values)==0:return False,'MISSING_HREF',None
 if len(values)>1:return False,'AMBIGUOUS_HREF',None
 value=values[0]
 if type(value)!=str:return False,'NONSTRING_HREF',None
 if value[:len(p['relative_prefix'])]==p['relative_prefix']:name=value[len(p['relative_prefix']):];url='https://arxiv.org'+value
 elif value[:len(p['absolute_prefix'])]==p['absolute_prefix']:name=value[len(p['absolute_prefix']):];url=value
 else:return False,'ROUTE_OR_VERSION',None
 alnum=set(string.ascii_letters+string.digits);allowed=alnum|set('._~+/-')
 if not 1<=len(name)<=240 or name[0]not in alnum or any(c not in allowed for c in name):return False,'UNSUPPORTED_NAME',None
 parts=name.split('/')
 for segment in parts:
  if segment==''or segment=='.'or segment=='..':return False,'UNSUPPORTED_NAME',None
 return True,'VERSION_BOUND_ANCILLARY_POINTER_ONLY',url
class Tape(HTMLParser):
 def __init__(self,p):super().__init__(convert_charrefs=True);self.p=p;self.events=[];self.total=0
 def handle_starttag(self,tag,attributes):
  if tag=='a':
   if len(self.events)==self.p['anchor_cap']:raise Limit('CENSORED_ANCHORS')
   self.total+=len(attributes)
   if len(attributes)>self.p['per_anchor_attribute_cap']or self.total>self.p['total_attribute_cap']:raise Limit('CENSORED_ATTRIBUTES')
   self.events.append((self.getpos(),self.get_starttag_text(),list(attributes)))
 def handle_startendtag(self,tag,attributes):self.handle_starttag(tag,attributes)
def project(raw,p):
 if type(raw)!=bytes:raise ValueError('raw type')
 f=dict(status='CENSORED_RAW',raw_bytes=len(raw),raw_SHA256=hashlib.sha256(raw).hexdigest(),source_scalars=None,anchor_count=None,attribute_count=None,eligible_occurrence_count=None,unique_candidate_URLs=None,selected_URL=None,prediction_pass=None,anchors=None)
 if len(raw)>p['raw_cap']:return f
 try:text=str(raw,encoding='utf-8',errors='strict')
 except UnicodeError:f['status']='REFUSED_UTF8';return f
 f['source_scalars']=len(text);tape=Tape(p)
 try:tape.feed(text);tape.close()
 except Limit as error:f['status']=error.kind;return f
 rows=[];candidates=[];occurrences=0;lines=text.split('\n')
 for pos,tag,attributes in tape.events:
  line,column=pos;start=sum(len(x)+1 for x in lines[:line-1])+column;assert text[start:start+len(tag)]==tag;values=[]
  for key,value in attributes:
   if key=='href':values.append(value)
  yes,reason,url=select(values,p);rows.append(dict(ordinal=len(rows),span=[start,start+len(tag)],raw_starttag=tag,attributes=[list(a)for a in attributes],href_values=values,eligible=yes,reason=reason,resolved_URL=url))
  if yes:
   occurrences+=1
   if url not in candidates:candidates.append(url)
 if occurrences>p['occurrence_cap']or len(candidates)>p['candidate_cap']:f['status']='CENSORED_CANDIDATES';return f
 f.update(status='COMPLETE',anchor_count=len(rows),attribute_count=tape.total,eligible_occurrence_count=occurrences,unique_candidate_URLs=candidates,selected_URL=candidates[0]if candidates else None,prediction_pass=len(candidates)>0,anchors=rows);return f
