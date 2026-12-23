"""Manual base64 and CSV-state interpretation; no producer/base64/csv imports."""
import json,hashlib
URL='https://api.github.com/repos/danielgaskell/voynich/git/blobs/'

def decode_exact_blob(raw,pin):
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
 return payload,dict(reported_blob_SHA1=data['sha'],reported_URL=data['url'],reported_size=data['size'],decoded_bytes=len(payload),decoded_SHA256=hashlib.sha256(payload).hexdigest(),Git_blob_ID_verified=True,ASCII_base64_whitespace_removed=removed)

def normalize(raw,pin,ids):
 from tools.E981_zip_B import inspect_zip
 payload,identity=decode_exact_blob(raw,pin);directory=inspect_zip(payload,ids);return dict(**identity,**directory)

def inspect_packet(path):
 from tools import E981_io as env
 from tools.E981_packet import load
 from tools.E981_headers_B import decide
 packet,folder=load(path);header=decide(packet['response_status'],packet['header_pairs'])
 if header!=packet['header_decision']:raise ValueError('headers')
 values={k:packet[k]for k in ['source_status','response_status','url','logical_open_calls','complete_entity_bytes','complete_entity_SHA256','partial_entity_bytes','partial_entity_SHA256','error_type']};values['header_decision']=header
 if packet['source_status']!='COMPLETE_ENTITY'or packet['response_url']!=packet['url']or header['status']!='HEADER_READY':return dict(**values,zip_directory=None,prediction_pass=None,P1='UNASSESSED_PINNED_ARCHIVE_SOURCE')
 if env.local(path).is_relative_to(env.R/(env.BASE+'/qualification')):expected=env.read((folder/'owned_pin.json').relative_to(env.R).as_posix())
 else:
  s=env.read('data/metadata/E981_source_spec.json');expected={'blob_SHA1':s['pinned_blob_SHA1'],'bytes':s['pinned_decoded_bytes']}
 if env.local(path).is_relative_to(env.R/(env.BASE+'/qualification')):ids=env.read((folder/'owned_metadata_ids.json').relative_to(env.R).as_posix())['ids']
 else:
  idspec=env.read('data/metadata/E981_source_spec.json');ids=env.read(idspec['metadata_id_path'])['ids'];assert len(ids)==45
 table=normalize((folder/'entity.bin').read_bytes(),expected,ids);return dict(**values,zip_directory=table,prediction_pass=table['prediction_pass'],P1=table['P1'])
