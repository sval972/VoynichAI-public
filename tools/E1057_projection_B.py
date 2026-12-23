"""Expat event witness; no ElementTree or shared projection/date logic."""
import re,datetime,xml.parsers.expat as ex
NS='http://www.w3.org/2005/Atom|'

def inspect(raw,s):
 decoded=raw.decode('utf-8',errors='strict')
 folded=decoded.upper()
 if '\x00'in decoded or re.search(r'<!\s*(DOCTYPE|ENTITY)\b',folded):raise ValueError('forbidden XML')
 parser=ex.ParserCreate(namespace_separator='|');stack=[];selected={};authors=[];current_author=None;entries=0;count=0;active=None;chunks=[];nested=False
 def declaration(version,encoding,standalone):
  if encoding is not None and encoding.lower()not in ('utf-8','utf8'):raise ValueError('encoding')
 def start(name,attrs):
  nonlocal entries,count,current_author,active,chunks,nested
  stack.append(name);count+=1
  if len(stack)>s['XML_depth_cap']or count>s['XML_element_cap']:raise ValueError('bounds')
  if len(stack)==1 and name!=NS+'feed':raise ValueError('root')
  if name==NS+'feed'and len(stack)!=1:raise ValueError('feed')
  if name==NS+'entry':
   if len(stack)!=2 or stack[0]!=NS+'feed':raise ValueError('entry')
   entries+=1
   if entries>1:raise ValueError('multiple')
  if active is not None:nested=True
  if stack==[NS+'feed',NS+'entry',NS+'author']:
   current_author={};authors.append(current_author)
  target=None
  if len(stack)==3 and stack[:2]==[NS+'feed',NS+'entry']and name in [NS+x for x in ['id','title','published','updated']]:target=(selected,name[len(NS):])
  if stack==[NS+'feed',NS+'entry',NS+'author',NS+'name']:target=(current_author,'name')
  if target is not None:
   container,key=target
   if key in container:raise ValueError('duplicate')
   container[key]=None;active=(container,key,len(stack));chunks=[];nested=False
 def chars(value):
  if active is not None:chunks.append(value)
 def end(name):
  nonlocal active,chunks
  if active is not None and len(stack)==active[2]:
   if nested:raise ValueError('nested scalar')
   active[0][active[1]]=''.join(chunks);active=None;chunks=[]
  assert stack.pop()==name
 parser.StartElementHandler=start;parser.EndElementHandler=end;parser.CharacterDataHandler=chars;parser.XmlDeclHandler=declaration
 parser.Parse(raw,True)
 if stack or count==0:raise ValueError('incomplete')
 if entries==0:return dict(status='EMPTY_FEED',entry_count=0,primary=False,fields=None,identity=None,dates=None)
 def nonempty(v,limit):
  if type(v)is not str or len(v)>limit or not any(not c.isspace()for c in v):raise ValueError('field')
  return v
 rid=nonempty(selected.get('id'),s['ID_scalar_cap'])
 if any(rid.startswith(p)for p in ['https://arxiv.org/api/errors','http://arxiv.org/api/errors']):return dict(status='SERVICE_ERROR',entry_count=1,primary=None,fields=None,identity=None,dates=None)
 if re.fullmatch('https?://arxiv[.]org/abs/[0-9]{4}[.][0-9]{4,5}v[1-9][0-9]*',rid)is None:raise ValueError('identifier')
 title=nonempty(selected.get('title'),s['title_scalar_cap'])
 if not 0<len(authors)<=s['author_count_cap']:raise ValueError('author count')
 names=[nonempty(a.get('name'),s['author_scalar_cap'])for a in authors];date_fields={}
 for key in ('published','updated'):
  value=nonempty(selected.get(key),20)
  if len(value)!=20 or value[4]!='-'or value[7]!='-'or value[10]!='T'or value[13]!=':'or value[16]!=':'or value[19]!='Z':raise ValueError('date shape')
  groups=[value[:4],value[5:7],value[8:10],value[11:13],value[14:16],value[17:19]]
  if any(not x or any(c<'0'or c>'9'for c in x)for x in groups):raise ValueError('date digits')
  datetime.datetime(*map(int,groups),tzinfo=datetime.timezone.utc);date_fields[key]=dict(UTC=value,day_equals_prior=value[:10]==s['prior_displayed_calendar_day'])
 def fold(value):
  words=[];word=[]
  for ch in value:
   if ch.isspace():
    if word:words.append(''.join(word));word=[]
   else:word.append(ch)
  if word:words.append(''.join(word))
  return ' '.join(words).casefold()
 flags=dict(ID=any(rid==x for x in s['expected_IDs']),title=fold(title)==fold(s['expected_title']),authors=len(names)==1 and fold(names[0])==fold(s['expected_author']))
 return dict(status='NORMAL_RECORD',entry_count=1,primary=flags['ID']and flags['title']and flags['authors'],fields=dict(id=rid,title=title,authors=names,published=date_fields['published']['UTC'],updated=date_fields['updated']['UTC']),identity=flags,dates=date_fields)
