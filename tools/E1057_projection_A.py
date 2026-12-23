"""ElementTree witness; selected fields only, private parsed text."""
import re,datetime,xml.etree.ElementTree as ET
ATOM='{http://www.w3.org/2005/Atom}'

def inspect(raw,s):
 text=raw.decode('utf8','strict')
 if '\x00'in text or re.search(r'<!\s*(?:DOCTYPE|ENTITY)\b',text,re.I):raise ValueError('XML contract')
 decl=re.match(r'\ufeff?<\?xml\s+([^?]*)\?>',text)
 if decl:
  enc=re.findall(r'''encoding\s*=\s*['"]([^'"]+)['"]''',decl[1],re.I)
  if any(x.lower()not in ['utf8','utf-8']for x in enc):raise ValueError('encoding')
 root=ET.fromstring(raw);stack=[(root,1,None)];count=0
 while stack:
  node,depth,parent=stack.pop();count+=1
  if depth>s['XML_depth_cap']or count>s['XML_element_cap']:raise ValueError('XML bounds')
  if node.tag==ATOM+'feed'and parent is not None:raise ValueError('nested feed')
  if node.tag==ATOM+'entry'and parent is not root:raise ValueError('entry position')
  stack.extend((c,depth+1,node)for c in node)
 if root.tag!=ATOM+'feed':raise ValueError('root')
 entries=root.findall(ATOM+'entry')
 if len(entries)>1:raise ValueError('entries')
 if not entries:return dict(status='EMPTY_FEED',entry_count=0,primary=False,fields=None,identity=None,dates=None)
 e=entries[0]
 def scalar(parent,name,cap):
  vals=parent.findall(ATOM+name)
  if len(vals)!=1 or len(vals[0])or vals[0].text is None:raise ValueError('scalar')
  v=vals[0].text
  if not v.strip()or len(v)>cap:raise ValueError('scalar bound')
  return v
 ident=scalar(e,'id',s['ID_scalar_cap'])
 if ident.startswith(('http://arxiv.org/api/errors','https://arxiv.org/api/errors')):
  return dict(status='SERVICE_ERROR',entry_count=1,primary=None,fields=None,identity=None,dates=None)
 if not re.fullmatch(r'https?://arxiv\.org/abs/[0-9]{4}\.[0-9]{4,5}v[1-9][0-9]*',ident):raise ValueError('ID')
 title=scalar(e,'title',s['title_scalar_cap']);authors=e.findall(ATOM+'author')
 if not 1<=len(authors)<=s['author_count_cap']:raise ValueError('authors')
 names=[scalar(a,'name',s['author_scalar_cap'])for a in authors]
 dates={}
 for k in ['published','updated']:
  v=scalar(e,k,20)
  if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z',v):raise ValueError('date shape')
  datetime.datetime.strptime(v,'%Y-%m-%dT%H:%M:%SZ');dates[k]=dict(UTC=v,day_equals_prior=v[:10]==s['prior_displayed_calendar_day'])
 norm=lambda x:' '.join(x.split()).casefold()
 flags=dict(ID=ident in s['expected_IDs'],title=norm(title)==norm(s['expected_title']),authors=[norm(x)for x in names]==[norm(s['expected_author'])])
 return dict(status='NORMAL_RECORD',entry_count=1,primary=all(flags.values()),fields=dict(id=ident,title=title,authors=names,published=dates['published']['UTC'],updated=dates['updated']['UTC']),identity=flags,dates=dates)
