"""One declared codec model; originals remain immutable evidence."""
from pathlib import Path
import json,math,hashlib
FIELDS=['view_status','printed_page_labels','visible_literals','observations','inferences','unknowns']
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(raw,encoding='utf8',errors='strict',scalar=False):
 def pairs(items):
  d={}
  for key,value in items:
   if key in d:raise ValueError('duplicate JSON key')
   d[key]=value
  return d
 def constant(v):raise ValueError('nonfinite literal')
 v=json.loads(raw.decode(encoding,errors),object_pairs_hook=pairs,parse_constant=constant)
 def check(x):
  if type(x) is float and not math.isfinite(x):raise ValueError('nonfinite number')
  if scalar and type(x) is str and any(0xd800<=ord(c)<=0xdfff for c in x):raise ValueError('intended input is not scalar Unicode')
  if isinstance(x,dict):
   for k,w in x.items():check(k);check(w)
  elif isinstance(x,list):
   for w in x:check(w)
 check(v);return v
def leaf_diffs(a,b,path=''):
 if type(a)!=type(b):return [path]
 if isinstance(a,dict):
  if set(a)!=set(b):return [path]
  return sum((leaf_diffs(a[k],b[k],path+'/'+k.replace('~','~0').replace('/','~1')) for k in a),[])
 if isinstance(a,list):
  if len(a)!=len(b):return [path]
  return sum((leaf_diffs(x,y,path+'/'+str(i)) for i,(x,y) in enumerate(zip(a,b))),[])
 return [] if a==b else [path]
def pair(root,row):
 paths={}
 for label in ['draft','observation','intent']:
  path=(root/row[label+'_path']).resolve();assert path.is_relative_to(root.resolve()) and sha(path)==row[label+'_sha256'];paths[label]=path
 raw=paths['draft'].read_bytes();draft=load(raw,scalar=True);legacy=load(raw,'cp1252','surrogateescape');old=load(paths['observation'].read_bytes());intent=load(paths['intent'].read_bytes())
 assert type(draft) is dict and set(draft)==set(FIELDS+['PDF_page']) and type(draft['PDF_page']) is int and draft['PDF_page']==old['PDF_page']==intent['PDF_page']==row['PDF_page']
 assert all(old[k]==intent[k] for k in ['PDF_page','path','sha256','pixels']) and old['view_status']=='COMPLETE'
 actual={k:old[k] for k in FIELDS};predicted={k:legacy[k] for k in FIELDS};intended={k:draft[k] for k in FIELDS};differences=leaf_diffs(predicted,actual)
 strings=[]
 def collect(x):
  if isinstance(x,str):strings.append(x)
  elif isinstance(x,list):
   for a in x:collect(a)
  elif isinstance(x,dict):
   for a in x.values():collect(a)
 collect(actual)
 return dict(scope=row['scope'],PDF_page=row['PDF_page'],draft_sha256=row['draft_sha256'],observation_sha256=row['observation_sha256'],intent_sha256=row['intent_sha256'],status='EXACT_DECLARED_MODEL' if not differences else 'MODEL_MISMATCH',model_mismatch_JSON_pointers=differences,changed_annotation_leaf_pointers=leaf_diffs(intended,actual),damaged_surrogateescape_codepoints=sum(0xdc80<=ord(c)<=0xdcff for s in strings for c in s),raw_codec_roundtrip_exact=raw.decode('cp1252','surrogateescape').encode('cp1252','surrogateescape')==raw,intended_annotation_fields=intended if not differences else None)
def analyze(root,reg):
 rows=[]
 for row in reg['pairs']:
  try:rows.append(pair(root,row))
  except (ValueError,UnicodeError,AssertionError,KeyError,TypeError) as e:rows.append(dict(scope=row['scope'],PDF_page=row['PDF_page'],draft_sha256=row['draft_sha256'],observation_sha256=row['observation_sha256'],intent_sha256=row['intent_sha256'],status='INPUT_NOT_READY',intended_annotation_fields=None,error_type=type(e).__name__,error_message=str(e)))
 return rows
def comparison(a,b,expected):
 assert type(a) is list and type(b) is list and len(a)==len(b)==expected
 assert len({(r['scope'],r['PDF_page']) for r in a})==len(a)
 same=a==b;eligible=[r for r,s in zip(a,b) if r==s and r['status']=='EXACT_DECLARED_MODEL'];all_match=same and len(eligible)==expected
 return dict(P1='EXACT_DECLARED_ENCODING_MODEL_ONLY' if all_match else 'PARTIAL_OR_UNKNOWN',P2='ADDITIVE_READABLE_ANNOTATION_EDITION_ONLY' if eligible else 'NOT_READY',P3='ORIGINAL_SCIENTIFIC_GATES_UNCHANGED',producer_reference_exact_agreement=same,expected_pairs=expected,eligible_pair_ids=[r['scope']+'_'+str(r['PDF_page']) for r in eligible],original_scientific_gates_unchanged=True,no_new_source_view_or_numerical_evaluation=True)
def edition(root,row,result):
 assert result['status']=='EXACT_DECLARED_MODEL';old=load((root/row['observation_path']).read_bytes())
 return dict(revision_scope='ADDITIVE_ENCODING_READABILITY_ONLY',scope=row['scope'],PDF_page=row['PDF_page'],draft_sha256=row['draft_sha256'],original_observation_path=row['observation_path'],original_observation_sha256=row['observation_sha256'],original_intent_sha256=row['intent_sha256'],original_automatic_metadata={k:v for k,v in old.items() if k not in FIELDS},original_annotation_fields={k:old[k] for k in FIELDS},readable_annotation_fields=result['intended_annotation_fields'],model='UTF8_BYTES_DECODED_CP1252_SURROGATEESCAPE',legacy_model_exact=True,original_scientific_gates_unchanged=True,new_source_view=False,semantic_observers=1,draft_existence_or_semantic_truth_independently_proved=False,public_examples_quarantined=True)
