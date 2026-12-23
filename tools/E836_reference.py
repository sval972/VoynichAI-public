"""Separate metadata and HTTP predicates; no E836producer import."""
from tools.E781_reference import decode
EXPECTED='https://zenodo.org/api/records/23113674'
def plan(x):
 if not isinstance(x,dict) or x!={'url':EXPECTED,'method':'GET','max_GETs':1,'byte_cap':2097152,'no_redirect':True} or type(x['max_GETs']) is not int or type(x['byte_cap']) is not int or x['no_redirect'] is not True:raise ValueError('exact plan')
 return True
def entity_ready(r,b):
 if not isinstance(r,dict) or not isinstance(b,bytes) or len(b)>2097152:return False
 if type(r.get('status')) is not int or r['status']!=200 or r.get('url')!=EXPECTED or r.get('resolved_url')!=EXPECTED:return False
 if r.get('error') is not None or r.get('content_type') not in ('text/json','application/json'):return False
 enc=r.get('content_encoding','identity')
 if not isinstance(enc,str) or enc.lower() not in ('','identity'):return False
 s=r.get('stream')
 if not isinstance(s,dict) or s.get('complete') is not True or s.get('eof_seen') is not True or s.get('termination')!='eof' or s.get('exception') is not None or not (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None):return False
 text=b.lower()
 if text.lstrip().startswith(b'<html') or text.lstrip().startswith(b'<!doctype html'):return False
 return not any(word in text for word in (b'clientchallenge',b'captcha',b'access denied',b'javascript required',b'javascript is required'))
def failure(reason,p1='NOT_READY',p2='NOT_READY_OR_UNKNOWN'):return {'P1':p1,'P2':p2,'P3':'NOT_READY','reason':reason,'document_or_method_or_native_admitted':False}
def metadata(x):
 if not isinstance(x,dict) or set(x)&{'error','errcode'} or ('success' in x and x['success'] is not True):return failure('OBJECT_OR_ERROR_NOT_READY','CHECKSUM_RETAINED_JSON_ENTITY_ONLY')
 meta=x.get('metadata');rid=x.get('id');title='Structural Decipherment Without Lexical Recovery: A Cross-Validated Morphological Analysis of the Voynich Manuscript'
 valid_id=(type(rid) is str and rid=='23113674') or (type(rid) is int and rid==23113674)
 if not isinstance(meta,dict) or not valid_id or not isinstance(meta.get('title'),str) or meta['title']!=title:return failure('RECORD_ID_OR_EXACT_TITLE_NOT_READY','CHECKSUM_RETAINED_JSON_ENTITY_ONLY')
 fs=x.get('files');out=[]
 if isinstance(fs,list) and len(fs)<=2000:kind='LEGACY_LIST';source=[(str(j),f,f.get('key') if isinstance(f,dict) else None) for j,f in enumerate(fs)];base='/files/'
 elif isinstance(fs,dict) and isinstance(fs.get('entries'),dict) and len(fs['entries'])<=2000:kind='RDM_ENTRIES_MAP';source=[(n,f,n) for n,f in fs['entries'].items()];base='/files/entries/'
 else:return failure('FILES_SCHEMA_NOT_READY','CHECKSUM_RETAINED_JSON_ENTITY_ONLY','RECORD_IDENTITY_FIELDS_ONLY')
 for j,(part,f,name) in enumerate(source):
  if not isinstance(f,dict) or not isinstance(name,str) or len(name)==0 or ('key' in f and f['key']!=name) or type(f.get('size')) is not int or f['size']<0 or not isinstance(f.get('checksum'),str) or len(f['checksum'])==0:return failure('FILE_ROW_NOT_READY','CHECKSUM_RETAINED_JSON_ENTITY_ONLY','RECORD_IDENTITY_FIELDS_ONLY')
  escaped=part.replace('~','~0').replace('/','~1');out.append({'index':j,'source_JSON_pointer':base+escaped,'literal_name':name,'raw':f})
 projected={}
 for k in ('title','creators','publication_date','doi','license','access_right','access','resource_type','upload_type','publication_type'):projected[k]={'present':k in meta,'type':type(meta[k]).__name__ if k in meta else None,'raw':meta.get(k)}
 names=('Dominik_2026_Ensemble_Geometric_Persistence_HIV1_Env_Glycan_Shield.pdf','Voynich_Structural_Decipherment_Without_Lexical_Recovery_v1.0.docx')
 return {'P1':'CHECKSUM_RETAINED_JSON_ENTITY_ONLY','P2':'RECORD_IDENTITY_FIELDS_ONLY','P3':'FILE_INVENTORY_METADATA_ONLY','reason':'REPRESENTED_METADATA_ONLY','raw_record_id':rid,'raw_record_id_type':type(rid).__name__,'metadata_fields':projected,'file_schema':kind,'file_records':out,'file_count':len(out),'expected_name_presence':{n:len([r for r in out if r['literal_name']==n])>0 for n in names},'unknown_top_level_fields_preserved_in_raw':True,'descriptions_or_abstracts_projected':False,'document_or_method_or_native_admitted':False,'file_bytes_or_checksums_verified':False,'rights_or_affiliation_or_peer_review_verified':False,'future_file_requests':0}
def analyze(r,b):
 if not entity_ready(r,b):return failure('HTTP_OR_TRANSFER_NOT_READY')
 try:x=decode(b)
 except (ValueError,UnicodeError,RecursionError,OverflowError):return failure('STRICT_JSON_NOT_READY')
 return metadata(x)
