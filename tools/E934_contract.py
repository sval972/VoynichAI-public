"""A: explicit field traversal, standard strict base64 and struct/CRC PNG walk."""
import json,base64,hashlib,struct,zlib,datetime,math
def kind(x):return {dict:'OBJECT',list:'ARRAY',str:'STRING',bool:'BOOLEAN',int:'NUMBER',float:'NUMBER',type(None):'NULL'}.get(type(x),'UNSUPPORTED')
def detail(x):
 present=type(x)is dict and 'detail'in x;v=x.get('detail')if present else None
 return dict(present=present,kind=kind(v)if present else None,value=v if type(v)is str and len(v)<=128 else None)
def png(b):
 if len(b)>512*1024 or b[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('PNGsignature/cap')
 p=8;names=[];dimensions=None;seen=False;ended=False
 while p<len(b):
  if p+12>len(b):raise ValueError('chunk EOF')
  n=struct.unpack('>I',b[p:p+4])[0];t=b[p+4:p+8];end=p+12+n
  if end>len(b)or not all(65<=c<=90 or 97<=c<=122 for c in t)or t[2]&32:raise ValueError('chunk length/type')
  data=b[p+8:p+8+n];crc=struct.unpack('>I',b[p+8+n:end])[0]
  if zlib.crc32(t+data)&0xffffffff!=crc:raise ValueError('CRC')
  if t==b'IHDR':
   if names or n!=13:raise ValueError('IHDRorder')
   w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',data)
   if not(0<w<=10000 and 0<h<=10000)or [depth,color,comp,filt,inter]!=[8,2,0,0,0]:raise ValueError('IHDRvalues')
   dimensions=[w,h]
  elif t==b'IDAT':
   if dimensions is None or ended:raise ValueError('IDATorder')
   seen=True
  elif t==b'IEND':
   if n or not seen or end!=len(b):raise ValueError('IEND')
  elif t==b'PLTE':
   if dimensions is None or seen or b'PLTE'in names or n==0 or n%3 or n>768:raise ValueError('PLTE')
  elif not t[0]&32:raise ValueError('unknowncritical')
  if seen and t!=b'IDAT':ended=True
  names.append(t);p=end
 if not names or names[-1]!=b'IEND':raise ValueError('missingIEND')
 return dict(bytes=len(b),SHA256=hashlib.sha256(b).hexdigest(),dimensions=dimensions)
def project(e,call,expected):
 if type(expected)is not dict or set(expected)!=set(['path','bytes','SHA256','dimensions'])or type(expected['path'])is not str or type(expected['bytes'])is not int or not 0<expected['bytes']<=512*1024 or type(expected['SHA256'])is not str or len(expected['SHA256'])!=64 or any(c not in '0123456789abcdef'for c in expected['SHA256'])or type(expected['dimensions'])is not list or len(expected['dimensions'])!=2 or any(type(n)is not int or not 0<n<=10000 for n in expected['dimensions']):raise ValueError('expected source')
 if type(e)is not dict or type(e.get('index'))is not int or e['index']!=0 or e.get('call_args')!=call or type(e.get('tool_raised'))is not bool:raise ValueError('envelope')
 stamps=[]
 for key in ['started_utc','finished_utc']:
  if type(e.get(key))is not str:raise ValueError('time')
  d=datetime.datetime.fromisoformat(e[key].replace('Z','+00:00'))
  if d.tzinfo is None or d.utcoffset()!=datetime.timedelta(0):raise ValueError('UTC')
  stamps.append(d)
 if stamps[1]<stamps[0]or len(json.dumps(e,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode())>2**20:raise ValueError('chronology/cap')
 nodes=0
 def tree(x,depth):
  nonlocal nodes
  nodes+=1
  if nodes>10000 or depth>16 or kind(x)=='UNSUPPORTED':raise ValueError('tree')
  if type(x)is str and(len(x.encode('utf8'))>2**20 or any(0xd800<=ord(c)<=0xdfff for c in x)):raise ValueError('string')
  if type(x)is float and not math.isfinite(x):raise ValueError('nonfinite')
  if type(x)is dict:
   for k,v in x.items():
    if type(k)is not str:raise ValueError('key')
    tree(k,depth+1);tree(v,depth+1)
  elif type(x)is list:
   for v in x:tree(v,depth+1)
 value=e['return_value'];tree(e,0);candidates=[]
 def add(path,representation,container,value,mime=None):
  row=dict(path=path,representation=representation,declared_MIME=mime if type(mime)is str and len(mime)<=128 else None,declared_MIME_kind=kind(mime),returned_detail=detail(container),encoded_value_kind=kind(value),status='REFUSED_PAYLOAD',bytes=None,SHA256=None,dimensions=None)
  try:
   if type(value)is not str:raise ValueError('payloadtype')
   if representation in ['DATA_URL','IMAGE_URL']:
    if value.startswith('data:'):
     rawmime=value[5:].split(';',1)[0].split(',',1)[0]
     if len(rawmime)<=128:row['declared_MIME']=rawmime;row['declared_MIME_kind']='STRING'
    if not value.startswith('data:image/png;base64,'):raise ValueError('unsupporteddataURL')
    encoded=value[22:];row['declared_MIME']='image/png';row['declared_MIME_kind']='STRING'
   else:
    if mime!='image/png':raise ValueError('unsupportedMIME')
    encoded=value
   b=base64.b64decode(encoded,validate=True)
   if base64.b64encode(b).decode()!=encoded:raise ValueError('noncanonical')
   row.update(png(b));row['status']='VALID_SUPPORTED_PNG'
  except(ValueError,TypeError,UnicodeError):pass
  candidates.append(row)
 def decoded(s,depth):
  try:
   x=json.loads(s,object_pairs_hook=lambda pairs:_pairs(pairs),parse_constant=lambda _:(_ for _ in()).throw(ValueError('nonfinite')))
  except(ValueError,TypeError):return None
  tree(x,depth);return x
 def collect(x,path,depth,allow_text):
  if type(x)is str:
   if x.startswith('data:'):add(path,'DATA_URL',None,x)
   elif allow_text:
    y=decoded(x,depth+1)
    if y is not None:collect(y,path+'<JSON>',depth+1,False)
   return
  if type(x)is not dict:return
  if 'image_url'in x:add(path+'.image_url','IMAGE_URL',x,x['image_url'])
  s=x.get('structuredContent')
  if type(s)is dict and 'image_url'in s:add(path+'.structuredContent.image_url','IMAGE_URL',s,s['image_url'])
  if type(x.get('content'))is list:
   for i,block in enumerate(x['content']):
    if type(block)is not dict:continue
    at=path+'.content['+str(i)+']'
    if block.get('type')=='image':add(at+'.data','IMAGE_CONTENT',block,block.get('data'),block.get('mimeType'))
    elif allow_text and block.get('type')=='text'and type(block.get('text'))is str:
     text=block['text']
     if text.startswith('data:'):add(at+'.text','DATA_URL',block,text)
     else:
      y=decoded(text,depth+3)
      if type(y)is dict and 'image_url'in y:add(at+'.text<JSON>.image_url','IMAGE_URL',y,y['image_url'])
 collect(value,'$',1,True)
 unique=[]
 for row in candidates:
  if row['status']=='VALID_SUPPORTED_PNG':
   item={k:row[k]for k in ['bytes','SHA256','dimensions']}
   if item not in unique:unique.append(item)
 supported=bool(candidates)and all(r['status']=='VALID_SUPPORTED_PNG'for r in candidates)
 pred=None;stage='NOT_READY_REPRESENTATION';selected=None
 if e['tool_raised']:stage='SOURCE_TOOL_EXCEPTION'
 elif supported and len(unique)==1:
  selected=0;pred=all(unique[0][k]==expected[k]for k in ['bytes','SHA256','dimensions']);stage='OWNED_PNG_PAYLOAD_MATCH_ONLY'if pred else'OWNED_PNG_PAYLOAD_DIFFERS'
 return dict(P1=stage,prediction_pass=pred,root_kind=kind(value),root_fields=[dict(key=k,kind=kind(v))for k,v in value.items()]if type(value)is dict else[],root_returned_detail=detail(value),requested_detail=call['detail'],candidates=candidates,unique_payloads=unique,selected_payload_index=selected,all_candidates_supported=supported,JSON_nodes_checked=nodes,raw_return_fully_retained=True,image_emitted_to_observer=False,no_native_source_or_semantic_inference=True)
def _pairs(items):
 d={}
 for k,v in items:
  if k in d:raise ValueError('duplicate')
  d[k]=v
 return d
