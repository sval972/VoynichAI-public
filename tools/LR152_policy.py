import re
from urllib.parse import urlsplit
from tools.LR144_policy import tool_text,stop,span
from tools.LR143_policy import parse as old_parse
HOSTS=['arxiv.org','tandfonline.com','www.tandfonline.com','zenodo.org','osf.io','aclanthology.org','journals.plos.org','doi.org']
ARGS=dict(search_query=[dict(q='"Voynich manuscript" "2026" research mechanism'),dict(q='"Voynich manuscript" "2025" cipher')],response_length='long')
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
 text=(c['title']+' '+c['url']+' '+c['excerpt']).casefold()
 known=any(k.casefold() in text for k in ['2608.17096','10.1080/01611194.2025.2566408','2010.14697','W11-1511','Q16-1006']) or ('greshko' in text and 'naibbe' in text)
 return host(c['url']) is not None and 'voynich' in c['title'].casefold() and re.search(r'\b202[56]\b',text) is not None and not known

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
 P1='PRIMARY_RESEARCH_SEARCH_LEAD_ONLY' if selected else 'NOT_READY' if x['status']=='KNOWN_COMBINED_NO_RESULTS' or (good and not eligible) else 'UNKNOWN'
 return dict(parser=x,selected=selected,P1=P1,P2='SOURCE_NOT_ADMITTED',P3='MECHANISM_OR_NATIVE_TEST_NOT_READY')
