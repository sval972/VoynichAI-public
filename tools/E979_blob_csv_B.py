"""Manual base64 and CSV-state interpretation; no producer/base64/csv imports."""
import json,hashlib
URL='https://api.github.com/repos/danielgaskell/voynich/git/blobs/'

def normalize(raw,pin):
 if type(raw)!=bytes or len(raw)>1048576:raise ValueError('cap')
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
 if type(pin)!=dict or sorted(pin)!=['blob_SHA1','bytes']or type(pin['blob_SHA1'])!=str or len(pin['blob_SHA1'])!=40 or any(c not in '0123456789abcdef'for c in pin['blob_SHA1'])or type(pin['bytes'])!=int or pin['bytes']<0 or pin['bytes']>1048576:raise ValueError('pin')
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
 text=payload.decode('utf8')
 if text[:1]=='\ufeff'or any(c=='\0'for c in text):raise ValueError('BOM/NUL')
 rows=[];row=[];field=[];state='start';started=False;i=0
 def finish_record():
  nonlocal row,field,state,started
  if started:row.append(''.join(field))
  rows.append(row);row=[];field=[];state='start';started=False
 while i<len(text):
  c=text[i]
  if state=='quoted':
   if c=='"':state='after'
   else:field.append(c)
   i+=1;continue
  if state=='after'and c=='"':field.append('"');state='quoted';i+=1;continue
  if c in ('\r','\n'):
   finish_record();i+=2 if c=='\r'and i+1<len(text)and text[i+1]=='\n'else 1;continue
  if c==',':row.append(''.join(field));field=[];state='start';started=True;i+=1;continue
  if state=='after':raise ValueError('postquote syntax')
  if state=='start'and c=='"':state='quoted';started=True
  else:field.append(c);state='plain';started=True
  i+=1
 if state=='quoted':raise ValueError('unclosed quote')
 if started:finish_record()
 if len(rows)<1 or len(rows)>256:raise ValueError('record count')
 header=rows[0];width=len(header)
 if width<2 or width>16 or len(set(header))!=width or any(not c for c in header):raise ValueError('header')
 count=blank=0
 for pos,row in enumerate(rows):
  if len(row)>16 or row and len(row)!=width or any(len(c)>256 for c in row):raise ValueError('shape')
  if pos:
   if row:count+=1
   else:blank+=1
 crlf=lf=cr=0;j=0
 while j<len(text):
  if text[j]=='\r':
   if j+1<len(text)and text[j+1]=='\n':crlf+=1;j+=2;continue
   cr+=1
  elif text[j]=='\n':lf+=1
  j+=1
 return dict(reported_blob_SHA1=data['sha'],reported_URL=data['url'],reported_size=data['size'],decoded_bytes=len(payload),decoded_SHA256=hashlib.sha256(payload).hexdigest(),Git_blob_ID_verified=True,ASCII_base64_whitespace_removed=removed,header=header,records=rows[1:],data_record_count=count,blank_record_count=blank,column_count=width,raw_line_endings=dict(CRLF=crlf,LF=lf,CR=cr),field_case_whitespace_and_record_order_preserved=True,no_participant_independence_or_semantics_inferred=True,prediction_pass=count>=2,P1='PINNED_MULTIRECORD_METADATA_TABLE_ONLY'if count>=2 else'PINNED_METADATA_INSUFFICIENT_RECORDS')

def inspect_packet(path):
 from tools import E979_io as env
 from tools.E979_packet import load
 from tools.E979_headers_B import decide
 packet,folder=load(path);header=decide(packet['response_status'],packet['header_pairs'])
 if header!=packet['header_decision']:raise ValueError('headers')
 values={k:packet[k]for k in ['source_status','response_status','url','logical_open_calls','complete_entity_bytes','complete_entity_SHA256','partial_entity_bytes','partial_entity_SHA256','error_type']};values['header_decision']=header
 if packet['source_status']!='COMPLETE_ENTITY'or packet['response_url']!=packet['url']or header['status']!='HEADER_READY':return dict(**values,metadata_table=None,prediction_pass=None,P1='UNASSESSED_PINNED_METADATA_SOURCE')
 if env.local(path).is_relative_to(env.R/(env.BASE+'/qualification')):expected=env.read((folder/'owned_pin.json').relative_to(env.R).as_posix())
 else:
  s=env.read('data/metadata/E979_source_spec.json');expected={'blob_SHA1':s['pinned_blob_SHA1'],'bytes':s['pinned_decoded_bytes']}
 table=normalize((folder/'entity.bin').read_bytes(),expected);return dict(**values,metadata_table=table,prediction_pass=table['prediction_pass'],P1=table['P1'])
