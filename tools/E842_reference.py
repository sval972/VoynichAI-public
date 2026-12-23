"""Explicit byte-map reference, no producer imports and no codec lookup."""
from pathlib import Path
import hashlib,json,math
C1=[0x20ac,0xdc81,0x201a,0x192,0x201e,0x2026,0x2020,0x2021,0x2c6,0x2030,0x160,0x2039,0x152,0xdc8d,0x17d,0xdc8f,0xdc90,0x2018,0x2019,0x201c,0x201d,0x2022,0x2013,0x2014,0x2dc,0x2122,0x161,0x203a,0x153,0xdc9d,0x17e,0x178]
TABLE=[chr(n) for n in range(128)]+[chr(n) for n in C1]+[chr(n) for n in range(160,256)]
KEYS=('view_status','printed_page_labels','visible_literals','observations','inferences','unknowns')
def decode_legacy(raw):return ''.join(TABLE[n] for n in raw)
def parse(text,scalar=False):
 def assemble(pairs):
  keys=[p[0] for p in pairs]
  if len(keys)!=len(set(keys)):raise ValueError('repeated key')
  return dict(pairs)
 def reject(v):raise ValueError('constant')
 value=json.loads(text,object_pairs_hook=assemble,parse_constant=reject)
 stack=[value]
 while stack:
  node=stack.pop()
  if isinstance(node,dict):stack.extend(node.keys());stack.extend(node.values())
  elif isinstance(node,list):stack.extend(node)
  elif type(node) is float and not math.isfinite(node):raise ValueError('overflow')
  elif scalar and isinstance(node,str) and any(0xd800<=ord(c)<0xe000 for c in node):raise ValueError('surrogate in intended value')
 return value
def differences(x,y,prefix=''):
 if type(x)!=type(y):return [prefix]
 if isinstance(x,dict):
  if set(x)!=set(y):return [prefix]
  result=[]
  for k in x:result.extend(differences(x[k],y[k],prefix+'/'+k.replace('~','~0').replace('/','~1')))
  return result
 if isinstance(x,list):
  if len(x)!=len(y):return [prefix]
  result=[]
  for j in range(len(x)):result.extend(differences(x[j],y[j],prefix+'/'+str(j)))
  return result
 return [] if x==y else [prefix]
def pair(root,row):
 data={}
 for key in ['draft','observation','intent']:
  p=(root/row[key+'_path']).resolve();assert p.is_relative_to(root.resolve());raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==row[key+'_sha256'];data[key]=raw
 intended=parse(data['draft'].decode('utf8','strict'),True);modeled=parse(decode_legacy(data['draft']));old=parse(data['observation'].decode('utf8'));intent=parse(data['intent'].decode('utf8'))
 assert isinstance(intended,dict) and set(intended)==set(KEYS)|{'PDF_page'} and type(intended['PDF_page']) is int and intended['PDF_page']==old['PDF_page']==intent['PDF_page']==row['PDF_page']
 for k in ['PDF_page','path','sha256','pixels']:assert old[k]==intent[k]
 assert old['view_status']=='COMPLETE'
 before={k:old[k] for k in KEYS};after={k:intended[k] for k in KEYS};expect={k:modeled[k] for k in KEYS};mismatch=differences(expect,before);todo=list(before.values());surrogates=0
 while todo:
  v=todo.pop()
  if isinstance(v,dict):todo.extend(v.values())
  elif isinstance(v,list):todo.extend(v)
  elif isinstance(v,str):surrogates+=sum(0xdc80<=ord(c)<=0xdcff for c in v)
 # Explicit inverse table rather than invoking the producer's codec.
 inverse={c:i for i,c in enumerate(TABLE)};roundtrip=bytes(inverse[c] for c in decode_legacy(data['draft']))==data['draft']
 return {'scope':row['scope'],'PDF_page':row['PDF_page'],'draft_sha256':row['draft_sha256'],'observation_sha256':row['observation_sha256'],'intent_sha256':row['intent_sha256'],'status':'EXACT_DECLARED_MODEL' if not mismatch else 'MODEL_MISMATCH','model_mismatch_JSON_pointers':mismatch,'changed_annotation_leaf_pointers':differences(after,before),'damaged_surrogateescape_codepoints':surrogates,'raw_codec_roundtrip_exact':roundtrip,'intended_annotation_fields':after if not mismatch else None}
def analyze(root,reg):
 out=[]
 for row in reg['pairs']:
  try:out.append(pair(root,row))
  except (ValueError,UnicodeError,AssertionError,KeyError,TypeError) as e:out.append({'scope':row['scope'],'PDF_page':row['PDF_page'],'draft_sha256':row['draft_sha256'],'observation_sha256':row['observation_sha256'],'intent_sha256':row['intent_sha256'],'status':'INPUT_NOT_READY','intended_annotation_fields':None,'error_type':type(e).__name__,'error_message':str(e)})
 return out
def comparison(a,b,expected):
 assert isinstance(a,list) and isinstance(b,list) and len(a)==len(b)==expected and len(set((x['scope'],x['PDF_page']) for x in a))==len(a)
 agree=a==b;ids=[]
 for x,y in zip(a,b):
  if x==y and x['status']=='EXACT_DECLARED_MODEL':ids.append(x['scope']+'_'+str(x['PDF_page']))
 return {'P1':'EXACT_DECLARED_ENCODING_MODEL_ONLY' if agree and len(ids)==expected else 'PARTIAL_OR_UNKNOWN','P2':'ADDITIVE_READABLE_ANNOTATION_EDITION_ONLY' if ids else 'NOT_READY','P3':'ORIGINAL_SCIENTIFIC_GATES_UNCHANGED','producer_reference_exact_agreement':agree,'expected_pairs':expected,'eligible_pair_ids':ids,'original_scientific_gates_unchanged':True,'no_new_source_view_or_numerical_evaluation':True}
def edition(root,row,result):
 assert result['status']=='EXACT_DECLARED_MODEL';v=parse((root/row['observation_path']).read_bytes().decode('utf8'))
 return {'revision_scope':'ADDITIVE_ENCODING_READABILITY_ONLY','scope':row['scope'],'PDF_page':row['PDF_page'],'draft_sha256':row['draft_sha256'],'original_observation_path':row['observation_path'],'original_observation_sha256':row['observation_sha256'],'original_intent_sha256':row['intent_sha256'],'original_automatic_metadata':{k:w for k,w in v.items() if k not in KEYS},'original_annotation_fields':{k:v[k] for k in KEYS},'readable_annotation_fields':result['intended_annotation_fields'],'model':'UTF8_BYTES_DECODED_CP1252_SURROGATEESCAPE','legacy_model_exact':True,'original_scientific_gates_unchanged':True,'new_source_view':False,'semantic_observers':1,'draft_existence_or_semantic_truth_independently_proved':False,'public_examples_quarantined':True}
