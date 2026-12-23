"""Manual base64 and CSV-state interpretation; no producer/base64/csv imports."""
import json,hashlib
URL='https://api.github.com/repos/chirila/Voynich-public/git/blobs/'

def normalize(raw,pin):
 if type(raw)!=bytes or len(raw)>131072:raise ValueError('cap')
 def object_pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError('duplicate')
   d[k]=v
  return d
 def nonfinite(v):raise ValueError('nonfinite')
 data=json.loads(raw.decode('utf8'),object_pairs_hook=object_pairs,parse_constant=nonfinite)
 pending=[data]
 while pending:
  v=pending.pop()
  if type(v)==str:
   if any(55296<=ord(c)<=57343 for c in v):raise ValueError('Unicode')
  elif type(v)==list:pending.extend(v)
  elif type(v)==dict:pending.extend(v.keys());pending.extend(v.values())
 if type(pin)!=dict or sorted(pin)!=['blob_SHA1','bytes']or type(pin['blob_SHA1'])!=str or len(pin['blob_SHA1'])!=40 or any(c not in '0123456789abcdef'for c in pin['blob_SHA1'])or type(pin['bytes'])!=int or pin['bytes']<0 or pin['bytes']>131072:raise ValueError('pin')
 if type(data)!=dict or sorted(data)!=['content','encoding','node_id','sha','size','url']or data['sha']!=pin['blob_SHA1']or type(data['size'])!=int or data['size']!=pin['bytes']or data['url']!=URL+pin['blob_SHA1']or type(data['node_id'])!=str or len(data['node_id'])not in range(1,513)or data['encoding']!='base64'or type(data['content'])!=str:raise ValueError('blob')
 alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
 compact='';removed=0
 for c in data['content']:
  if c in (' ','\t','\r','\n'):removed+=1
  else:compact+=c
 if len(compact)%4:raise ValueError('base64 length')
 output=bytearray()
 for start in range(0,len(compact),4):
  q=compact[start:start+4];padding=0
  while padding<4 and q[3-padding]=='=':padding+=1
  if padding>2 or padding and start+4!=len(compact):raise ValueError('padding')
  values=[]
  for i,c in enumerate(q):
   if i>=4-padding:
    if c!='=':raise ValueError('padding position')
    values.append(0)
   else:
    if c not in alphabet:raise ValueError('alphabet')
    values.append(alphabet.index(c))
  if padding==2 and values[1]%16 or padding==1 and values[2]%4:raise ValueError('noncanonical padding bits')
  n=values[0]*262144+values[1]*4096+values[2]*64+values[3];output.append(n//65536)
  if padding<2:output.append((n//256)%256)
  if padding<1:output.append(n%256)
 payload=bytes(output)
 if len(payload)!=pin['bytes']:raise ValueError('byte count')
 prefix=('blob '+str(len(payload))).encode('ascii')+bytes([0])
 if hashlib.sha1(prefix+payload).hexdigest()!=pin['blob_SHA1']:raise ValueError('Git identity')
 identity=dict(reported_blob_SHA1=data['sha'],reported_URL=data['url'],reported_size=data['size'],decoded_bytes=len(payload),decoded_SHA256=hashlib.sha256(payload).hexdigest(),Git_blob_ID_verified=True,ASCII_base64_whitespace_removed=removed)
 try:text=payload.decode('utf8')
 except UnicodeError:return dict(**identity,UTF8_valid=False,NUL_present=None,format_pass=False,format=None)
 crlf=lf=cr=ht=0;j=0
 while j<len(text):
  if text[j]=='\r':
   if j+1<len(text)and text[j+1]=='\n':crlf+=1;j+=2;continue
   cr+=1
  elif text[j]=='\n':lf+=1
  elif text[j]=='\t':ht+=1
  j+=1
 empties=0;segment_length=0
 for ch in text:
  if ch=='\n':empties+=int(segment_length==0);segment_length=0
  else:segment_length+=1
 empties+=int(segment_length==0);total=crlf+lf+1
 metrics=dict(scalars=len(text),BOM_present=text[:1]=='\ufeff',CRLF=crlf,LF=lf,CR=cr,HT=ht,LF_segments=total,empty_LF_segments=empties,nonempty_LF_segments=total-empties,terminal_LF=text[-1:]=='\n')
 return dict(**identity,UTF8_valid=True,NUL_present=any(ch=='\0'for ch in text),format_pass=all(ch!='\0'for ch in text),format=metrics)

def inspect_problem(spec,diagnostic_path):
 from tools import E987_io as env
 from tools.E987_packet import load
 from tools.E987_headers_B import decide
 from tools.E987_source_bindings import validate_spec
 validate_spec(spec)
 rows=[]
 for index,pin in enumerate(spec['sources']):
  path=spec['private_root']+'/'+str(index)+'/packet.json';p,root=load(path,pin['url']);d=decide(p['response_status'],p['header_pairs'])
  if d!=p['header_decision']:raise ValueError('header decision disagreement')
  meta={k:p[k]for k in ['source_status','response_status','url','logical_open_calls','complete_entity_bytes','complete_entity_SHA256','partial_entity_bytes','partial_entity_SHA256','error_type','close_error_type']};meta.update(role=pin['role'],repository_path=pin['repository_path'],header_decision=d,identity=None,content_contract='SOURCE_UNASSESSED')
  if p['source_status']=='COMPLETE_ENTITY'and p['response_url']==pin['url']and d['status']=='HEADER_READY':
   try:n=normalize((root/'entity.bin').read_bytes(),dict(blob_SHA1=pin['blob_SHA1'],bytes=pin['bytes']))
   except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError):meta['content_contract']='CONTENT_CONTRACT_REFUSAL'
   else:meta.update(identity=n,content_contract='EXACT_OBJECT_FORMAT_PASS'if n['format_pass']else'EXACT_OBJECT_FORMAT_FAIL')
  rows.append(meta)
 values=[None if v['identity']is None else v['identity']['format_pass']for v in rows]
 pred=None if any(v is None for v in values)else all(values)
 result=dict(sources=rows,prediction_pass=pred,P1='PAIR_SOURCE_UNASSESSED'if pred is None else'PAIR_EXACT_UTF8_NO_NUL'if pred else'PAIR_EXACT_OBJECT_FORMAT_FAIL',candidate_roles_and_native_membership_not_verified=True,no_body_display_or_physical_control_admission=True)
 env.write(diagnostic_path,dict(metadata_only=True,result=result));return result
