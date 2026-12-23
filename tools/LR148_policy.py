from urllib.parse import urlsplit
from tools.LR144_policy import tool_text,stop,span
from tools.LR143_policy import parse as old_parse
HOSTS=['books.google.com','archive.org','catalog.hathitrust.org','searcharchives.bl.uk','digital.bodleian.ox.ac.uk','bodleian.ox.ac.uk','collections.folger.edu','e-rara.ch','www.e-rara.ch','discovery.libraryhub.jisc.ac.uk','loc.gov','www.loc.gov','wellcomecollection.org']
ARGS=dict(search_query=[dict(q='"John Willis" "Art of Stenographie" "1602"'),dict(q='"John Willis" "Stenographie" digitized')],response_length='long')
def plan(a):
 if a!=ARGS:raise ValueError('one exact combined search only')
 return True
def host(u):
 if type(u) is not str or any(ord(c)<=32 or ord(c)==127 for c in u) or '\\' in u:return None
 try:
  p=urlsplit(u)
  return p.hostname if p.scheme=='https' and p.hostname in HOSTS and p.port in [None,443] and p.username is None and p.password is None else None
 except ValueError:return None
def decide(c):
 if type(c) is not dict or any(type(c.get(k)) is not str or not c[k] for k in ['title','url','excerpt']):return False
 return host(c['url']) is not None and 'stenograph' in c['title'].casefold() and 'willis' in (c['title']+' '+c['excerpt']).casefold()
def parse(s):
 x=old_parse(s)
 for c in x['candidates']:c['decision']=dict(automatic_fields_eligible=decide(c))
 x['selected']=[]
 return x
def assess(s,d):
 x=parse(s);rows=x['candidates'];assert type(d['partial']) is bool and type(d['contexts']) is list and len(d['contexts'])==len(rows)
 eligible=[]
 for i,(c,v) in enumerate(zip(rows,d['contexts'])):
  assert v['index']==i and v['state'] in ['EXPLICIT_WORK_RECORD','CITATION_ONLY','UNKNOWN'] and type(v['anchors']) is list and v['anchors']
  for a in v['anchors']:
   assert span(s,a['literal'],a['start'])==a and c['start']<=a['start']<a['end']<=c['end']
  if decide(c) and v['state']=='EXPLICIT_WORK_RECORD' and all(rows[j]['url']!=c['url'] for j in eligible):eligible.append(i)
 good=x['status']=='COMPLETE_HEADERS' and not stop(s) and not d['partial']
 selected=eligible[:2] if good else []
 P1='PRIMARY_CATALOGUE_SEARCH_LEAD_ONLY' if selected else 'NOT_READY' if x['status']=='KNOWN_COMBINED_NO_RESULTS' or (good and not eligible) else 'UNKNOWN'
 return dict(parser=x,selected=selected,P1=P1,P2='SOURCE_NOT_ADMITTED',P3='OPERATIVE_RULES_NOT_READY')
