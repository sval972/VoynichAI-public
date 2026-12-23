"""Standard-library blob identity/base64/CSV interpretation; no reference imports."""
import json,hashlib,base64,csv,io
API='https://api.github.com/repos/danielgaskell/voynich/git/blobs/'

def decode_exact_blob(raw,pin):
 if type(raw)is not bytes or len(raw)>2**20:raise ValueError('entity cap')
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError('duplicate JSON key')
   d[k]=v
  return d
 def bad(v):raise ValueError('nonfinite')
 x=json.loads(raw.decode('utf8'),object_pairs_hook=pairs,parse_constant=bad)
 def unicode_ok(v):
  if type(v)is str:
   if any(0xd800<=ord(c)<=0xdfff for c in v):raise ValueError('surrogate')
  elif type(v)is list:
   for q in v:unicode_ok(q)
  elif type(v)is dict:
   for k,q in v.items():unicode_ok(k);unicode_ok(q)
 unicode_ok(x)
 if type(pin)is not dict or set(pin)!={'blob_SHA1','bytes'}or type(pin['blob_SHA1'])is not str or len(pin['blob_SHA1'])!=40 or any(c not in '0123456789abcdef'for c in pin['blob_SHA1'])or type(pin['bytes'])is not int or not 0<=pin['bytes']<=2**20:raise ValueError('pin')
 if type(x)is not dict or set(x)!={'sha','node_id','size','url','content','encoding'}or x['sha']!=pin['blob_SHA1']or x['url']!=API+pin['blob_SHA1']or type(x['size'])is not int or x['size']!=pin['bytes']or type(x['node_id'])is not str or not 1<=len(x['node_id'])<=512 or x['encoding']!='base64'or type(x['content'])is not str:raise ValueError('blob schema/pin')
 compact=''.join(c for c in x['content']if c not in ' \t\r\n');payload=base64.b64decode(compact.encode('ascii'),validate=True)
 if base64.b64encode(payload).decode('ascii')!=compact or len(payload)!=x['size']:raise ValueError('canonical base64/size')
 object_id=hashlib.sha1(b'blob '+str(len(payload)).encode('ascii')+b'\0'+payload).hexdigest()
 if object_id!=pin['blob_SHA1']:raise ValueError('Git blob hash')
 return payload,dict(reported_blob_SHA1=x['sha'],reported_URL=x['url'],reported_size=x['size'],decoded_bytes=len(payload),decoded_SHA256=hashlib.sha256(payload).hexdigest(),Git_blob_ID_verified=True,ASCII_base64_whitespace_removed=len(x['content'])-len(compact))

def normalize(raw,pin,ids):
 from tools.E981_zip_A import inspect_zip
 payload,identity=decode_exact_blob(raw,pin);directory=inspect_zip(payload,ids);return dict(**identity,**directory)

def inspect_packet(path):
 from tools import E981_io as env
 from tools.E981_packet import load
 from tools.E981_headers_A import decide
 p,root=load(path);d=decide(p['response_status'],p['header_pairs'])
 if d!=p['header_decision']:raise ValueError('header decision')
 base={k:p[k]for k in ['source_status','response_status','url','logical_open_calls','complete_entity_bytes','complete_entity_SHA256','partial_entity_bytes','partial_entity_SHA256','error_type']};base['header_decision']=d
 if p['source_status']!='COMPLETE_ENTITY'or p['response_url']!=p['url']or d['status']!='HEADER_READY':return dict(**base,zip_directory=None,prediction_pass=None,P1='UNASSESSED_PINNED_ARCHIVE_SOURCE')
 if env.local(path).is_relative_to(env.R/(env.BASE+'/qualification')):pin=env.read((root/'owned_pin.json').relative_to(env.R).as_posix())
 else:
  spec=env.read('data/metadata/E981_source_spec.json');pin=dict(blob_SHA1=spec['pinned_blob_SHA1'],bytes=spec['pinned_decoded_bytes'])
 if env.local(path).is_relative_to(env.R/(env.BASE+'/qualification')):ids=env.read((root/'owned_metadata_ids.json').relative_to(env.R).as_posix())['ids']
 else:
  idspec=env.read('data/metadata/E981_source_spec.json');ids=env.read(idspec['metadata_id_path'])['ids'];assert len(ids)==45
 n=normalize((root/'entity.bin').read_bytes(),pin,ids);return dict(**base,zip_directory=n,prediction_pass=n['prediction_pass'],P1=n['P1'])
