"""Standard-library blob identity/base64/CSV interpretation; no reference imports."""
import json,hashlib,base64,csv,io
API='https://api.github.com/repos/chirila/Voynich-public/git/blobs/'

def normalize(raw,pin):
 if type(raw)is not bytes or len(raw)>131072:raise ValueError('entity cap')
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
 if type(pin)is not dict or set(pin)!={'blob_SHA1','bytes'}or type(pin['blob_SHA1'])is not str or len(pin['blob_SHA1'])!=40 or any(c not in '0123456789abcdef'for c in pin['blob_SHA1'])or type(pin['bytes'])is not int or not 0<=pin['bytes']<=131072:raise ValueError('pin')
 if type(x)is not dict or set(x)!={'sha','node_id','size','url','content','encoding'}or x['sha']!=pin['blob_SHA1']or x['url']!=API+pin['blob_SHA1']or type(x['size'])is not int or x['size']!=pin['bytes']or type(x['node_id'])is not str or not 1<=len(x['node_id'])<=512 or x['encoding']!='base64'or type(x['content'])is not str:raise ValueError('blob schema/pin')
 compact=''.join(c for c in x['content']if c not in ' \t\r\n');payload=base64.b64decode(compact.encode('ascii'),validate=True)
 if base64.b64encode(payload).decode('ascii')!=compact or len(payload)!=x['size']:raise ValueError('canonical base64/size')
 object_id=hashlib.sha1(b'blob '+str(len(payload)).encode('ascii')+b'\0'+payload).hexdigest()
 if object_id!=pin['blob_SHA1']:raise ValueError('Git blob hash')
 identity=dict(reported_blob_SHA1=x['sha'],reported_URL=x['url'],reported_size=x['size'],decoded_bytes=len(payload),decoded_SHA256=hashlib.sha256(payload).hexdigest(),Git_blob_ID_verified=True,ASCII_base64_whitespace_removed=len(x['content'])-len(compact))
 try:text=payload.decode('utf8')
 except UnicodeError:return dict(**identity,UTF8_valid=False,NUL_present=None,format_pass=False,format=None)
 c=text.count('\r\n');parts=text.split('\n')
 metrics=dict(scalars=len(text),BOM_present=text.startswith('\ufeff'),CRLF=c,LF=text.count('\n')-c,CR=text.count('\r')-c,HT=text.count('\t'),LF_segments=len(parts),empty_LF_segments=sum(x==''for x in parts),nonempty_LF_segments=sum(x!=''for x in parts),terminal_LF=text.endswith('\n'))
 return dict(**identity,UTF8_valid=True,NUL_present='\0'in text,format_pass='\0'not in text,format=metrics)

def inspect_problem(spec,diagnostic_path):
 from tools import E987_io as env
 from tools.E987_packet import load
 from tools.E987_headers_A import decide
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
