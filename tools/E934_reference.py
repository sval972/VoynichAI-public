"""B: explicit typed task stack, manual base64/PNG integer/CRC reconstruction."""
import json,hashlib,datetime,math
def tag(v):
 types={type(None):'NULL',bool:'BOOLEAN',int:'NUMBER',float:'NUMBER',str:'STRING',list:'ARRAY',dict:'OBJECT'}
 return types.get(type(v),'UNSUPPORTED')
def descriptor(obj):
 yes=type(obj)==dict and 'detail'in obj;v=obj['detail']if yes else None
 return dict(present=yes,kind=tag(v)if yes else None,value=v if type(v)==str and len(v)<=128 else None)
def base64manual(s):
 if type(s)!=str or len(s)%4:raise ValueError('base64type/length')
 alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';table={c:i for i,c in enumerate(alphabet)}
 padding=2 if s.endswith('==')else 1 if s.endswith('=')else 0;n=len(s)//4*3-padding
 if n<0 or n>524288:raise ValueError('payload cap')
 output=bytearray()
 for start in range(0,len(s),4):
  part=s[start:start+4];last=start+4==len(s)
  if part[0]not in table or part[1]not in table:raise ValueError('alphabet')
  a=table[part[0]];b=table[part[1]]
  if part[2]=='=':
   if not last or part[3]!='='or b%16:raise ValueError('padding')
   c=d=0
  else:
   if part[2]not in table:raise ValueError('alphabet')
   c=table[part[2]]
   if part[3]=='=':
    if not last or c%4:raise ValueError('padding')
    d=0
   else:
    if part[3]not in table:raise ValueError('alphabet')
    d=table[part[3]]
  word=a*262144+b*4096+c*64+d
  output.extend([(word>>16)&255,(word>>8)&255,word&255])
 return bytes(output[:n])
CRC=[]
for i in range(256):
 v=i
 for _ in range(8):v=(v>>1)^0xedb88320 if v&1 else v>>1
 CRC.append(v)
def crc(data):
 v=0xffffffff
 for b in data:v=CRC[(v^b)&255]^(v>>8)
 return v^0xffffffff
def pngscan(raw):
 if len(raw)>524288 or raw[:8]!=bytes([137,80,78,71,13,10,26,10]):raise ValueError('PNG')
 at=8;types=[];size=None;had=False;closed=False
 while at<len(raw):
  if at+12>len(raw):raise ValueError('chunkheader')
  count=int.from_bytes(raw[at:at+4],'big');name=raw[at+4:at+8];after=at+count+12
  if after>len(raw)or len(name)!=4 or any(not(65<=x<=90 or 97<=x<=122)for x in name)or not 65<=name[2]<=90:raise ValueError('extent/type')
  body=raw[at+8:at+8+count]
  if crc(name+body)!=int.from_bytes(raw[at+8+count:after],'big'):raise ValueError('CRC')
  if name==b'IHDR':
   if types or count!=13:raise ValueError('firstheader')
   w=int.from_bytes(body[:4],'big');h=int.from_bytes(body[4:8],'big')
   if w<1 or w>10000 or h<1 or h>10000 or list(body[8:])!=[8,2,0,0,0]:raise ValueError('IHDRvalues')
   size=[w,h]
  elif name==b'IDAT':
   if size is None or closed:raise ValueError('IDATorder')
   had=True
  elif name==b'IEND':
   if count!=0 or had is False or after!=len(raw):raise ValueError('end')
  elif name==b'PLTE':
   if size is None or had or types.count(b'PLTE')!=0 or count==0 or count%3!=0 or count>768:raise ValueError('palette')
  elif name[0]&32==0:raise ValueError('critical')
  if had and name!=b'IDAT':closed=True
  types.append(name);at=after
 if len(types)==0 or types[-1]!=b'IEND':raise ValueError('missingend')
 return dict(bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),dimensions=size)
def unique_pairs(items):
 result={}
 for k,v in items:
  if k in result:raise ValueError('duplicate')
  result[k]=v
 return result
def project(envelope,expected_call,wanted):
 if type(wanted)!=dict or sorted(wanted)!=sorted(['path','bytes','SHA256','dimensions']):raise ValueError('sourcekeys')
 if type(wanted['path'])!=str or type(wanted['bytes'])!=int or wanted['bytes']<1 or wanted['bytes']>524288 or type(wanted['SHA256'])!=str or len(wanted['SHA256'])!=64 or any(x not in '0123456789abcdef'for x in wanted['SHA256']):raise ValueError('sourcevalues')
 if type(wanted['dimensions'])!=list or len(wanted['dimensions'])!=2 or any(type(x)!=int or x<1 or x>10000 for x in wanted['dimensions']):raise ValueError('sourcedimensions')
 if type(envelope)!=dict or type(envelope.get('index'))!=int or envelope['index']!=0 or envelope.get('call_args')!=expected_call or type(envelope.get('tool_raised'))!=bool:raise ValueError('envelope')
 dates=[]
 for field in ('started_utc','finished_utc'):
  if type(envelope.get(field))!=str:raise ValueError('time')
  value=datetime.datetime.fromisoformat(envelope[field].replace('Z','+00:00'))
  if value.tzinfo is None or value.utcoffset()!=datetime.timedelta(0):raise ValueError('zone')
  dates.append(value)
 if dates[0]>dates[1]or len(json.dumps(envelope,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf8'))>1048576:raise ValueError('time/cap')
 total=0
 def inspect(value,depth):
  nonlocal total
  todo=[(value,depth)]
  while todo:
   v,d=todo.pop();total+=1
   if total>10000 or d>16 or tag(v)=='UNSUPPORTED':raise ValueError('tree')
   if type(v)==str and(len(v.encode('utf8'))>1048576 or any(55296<=ord(ch)<=57343 for ch in v)):raise ValueError('string')
   if type(v)==float and not math.isfinite(v):raise ValueError('finite')
   if type(v)==dict:
    for k,b in reversed(list(v.items())):
     if type(k)!=str:raise ValueError('key')
     todo.append((b,d+1));todo.append((k,d+1))
   elif type(v)==list:
    for item in reversed(v):todo.append((item,d+1))
 raw=envelope['return_value'];inspect(envelope,0);items=[]
 def candidate(path,form,container,value,mime=None):
  row=dict(path=path,representation=form,declared_MIME=mime if type(mime)==str and len(mime)<=128 else None,declared_MIME_kind=tag(mime),returned_detail=descriptor(container),encoded_value_kind=tag(value),status='REFUSED_PAYLOAD',bytes=None,SHA256=None,dimensions=None)
  try:
   if type(value)!=str:raise ValueError('payloadtype')
   if form!='IMAGE_CONTENT':
    if value[:5]=='data:':
     stop=len(value)
     for char in [';',',']:
      p=value.find(char,5)
      if p!=-1:stop=min(stop,p)
     name=value[5:stop]
     if len(name)<=128:row['declared_MIME']=name;row['declared_MIME_kind']='STRING'
    prefix='data:image/png;base64,'
    if value[:len(prefix)]!=prefix:raise ValueError('dataURL')
    encoded=value[len(prefix):];row['declared_MIME']='image/png';row['declared_MIME_kind']='STRING'
   else:
    if mime!='image/png':raise ValueError('MIME')
    encoded=value
   decoded=base64manual(encoded);row.update(pngscan(decoded));row['status']='VALID_SUPPORTED_PNG'
  except(ValueError,TypeError,UnicodeError):pass
  items.append(row)
 def parse(text,depth):
  try:obj=json.loads(text,object_pairs_hook=unique_pairs,parse_constant=lambda _:(_ for _ in()).throw(ValueError('finite')))
  except(ValueError,TypeError):return None
  inspect(obj,depth);return obj
 # Tasks explicitly spell the finite supported paths, not an arbitrary tree search.
 tasks=[(raw,'$',1,True)]
 while tasks:
  obj,path,level,text_allowed=tasks.pop()
  if type(obj)==str:
   if obj[:5]=='data:':candidate(path,'DATA_URL',None,obj)
   elif text_allowed:
    result=parse(obj,level+1)
    if result is not None:tasks.append((result,path+'<JSON>',level+1,False))
   continue
  if type(obj)!=dict:continue
  if 'image_url'in obj:candidate(path+'.image_url','IMAGE_URL',obj,obj['image_url'])
  structured=obj.get('structuredContent')
  if type(structured)==dict and 'image_url'in structured:candidate(path+'.structuredContent.image_url','IMAGE_URL',structured,structured['image_url'])
  content=obj.get('content')
  if type(content)!=list:continue
  for index in range(len(content)):
   block=content[index]
   if type(block)!=dict:continue
   here=path+'.content['+str(index)+']'
   if block.get('type')=='image':candidate(here+'.data','IMAGE_CONTENT',block,block.get('data'),block.get('mimeType'))
   elif text_allowed and block.get('type')=='text'and type(block.get('text'))==str:
    text=block['text']
    if text[:5]=='data:':candidate(here+'.text','DATA_URL',block,text)
    else:
     parsed=parse(text,level+3)
     if type(parsed)==dict and 'image_url'in parsed:candidate(here+'.text<JSON>.image_url','IMAGE_URL',parsed,parsed['image_url'])
 payloads=[]
 for row in items:
  if row['status']=='VALID_SUPPORTED_PNG':
   value=dict(bytes=row['bytes'],SHA256=row['SHA256'],dimensions=row['dimensions'])
   if value not in payloads:payloads.append(value)
 all_ok=len(items)>0 and all(row['status']=='VALID_SUPPORTED_PNG'for row in items);pred=None;stage='NOT_READY_REPRESENTATION';selected=None
 if envelope['tool_raised']:stage='SOURCE_TOOL_EXCEPTION'
 elif all_ok and len(payloads)==1:
  selected=0;pred=payloads[0]['bytes']==wanted['bytes']and payloads[0]['SHA256']==wanted['SHA256']and payloads[0]['dimensions']==wanted['dimensions'];stage='OWNED_PNG_PAYLOAD_MATCH_ONLY'if pred else'OWNED_PNG_PAYLOAD_DIFFERS'
 return dict(P1=stage,prediction_pass=pred,root_kind=tag(raw),root_fields=[dict(key=k,kind=tag(v))for k,v in raw.items()]if type(raw)==dict else[],root_returned_detail=descriptor(raw),requested_detail=expected_call['detail'],candidates=items,unique_payloads=payloads,selected_payload_index=selected,all_candidates_supported=all_ok,JSON_nodes_checked=total,raw_return_fully_retained=True,image_emitted_to_observer=False,no_native_source_or_semantic_inference=True)
