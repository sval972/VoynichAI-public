from tools.E781_contract import strict_json
URL='https://zenodo.org/api/records/23113674';CAP=2097152
TITLE='Structural Decipherment Without Lexical Recovery: A Cross-Validated Morphological Analysis of the Voynich Manuscript'
NAMES=['Dominik_2026_Ensemble_Geometric_Persistence_HIV1_Env_Glycan_Shield.pdf','Voynich_Structural_Decipherment_Without_Lexical_Recovery_v1.0.docx']
FIELDS=['title','creators','publication_date','doi','license','access_right','access','resource_type','upload_type','publication_type']
def plan(v):
 if type(v) is not dict or v!=dict(url=URL,method='GET',max_GETs=1,byte_cap=CAP,no_redirect=True) or type(v.get('max_GETs')) is not int or type(v.get('byte_cap')) is not int or v.get('no_redirect') is not True:raise ValueError('one exact record plan')
 return True
def entity_ready(r,b):
 if type(r) is not dict or type(b) is not bytes or len(b)>CAP:return False
 st=r.get('stream')
 good=type(r.get('status')) is int and r['status']==200 and r.get('url')==r.get('resolved_url')==URL and r.get('content_type') in ['application/json','text/json'] and type(r.get('content_encoding','identity')) is str and r.get('content_encoding','identity').casefold() in ['','identity'] and r.get('error') is None and type(st) is dict and st.get('complete') is True and st.get('eof_seen') is True and st.get('termination')=='eof' and st.get('exception') is None and (st.get('declared_length_matches') is True or st.get('declared_length_matches') is None)
 lower=b.lower()
 return bool(good and not lower.lstrip().startswith((b'<html',b'<!doctype html')) and not any(x in lower for x in [b'clientchallenge',b'captcha',b'access denied',b'javascript required',b'javascript is required']))
def failed(reason,p1='NOT_READY',p2='NOT_READY_OR_UNKNOWN'):return dict(P1=p1,P2=p2,P3='NOT_READY',reason=reason,document_or_method_or_native_admitted=False)
def metadata(v):
 if type(v) is not dict or any(k in v for k in ['error','errcode']) or ('success' in v and v['success'] is not True):return failed('OBJECT_OR_ERROR_NOT_READY','CHECKSUM_RETAINED_JSON_ENTITY_ONLY')
 m=v.get('metadata');identity=v.get('id')
 if type(m) is not dict or not ((type(identity) is int and identity==23113674) or (type(identity) is str and identity=='23113674')) or type(m.get('title')) is not str or m['title']!=TITLE:return failed('RECORD_ID_OR_EXACT_TITLE_NOT_READY','CHECKSUM_RETAINED_JSON_ENTITY_ONLY')
 fs=v.get('files');rows=[];schema=None
 if type(fs) is list and len(fs)<=2000:
  schema='LEGACY_LIST';source=[(str(i),f,f.get('key') if type(f) is dict else None) for i,f in enumerate(fs)];prefix='/files/'
 elif type(fs) is dict and type(fs.get('entries')) is dict and len(fs['entries'])<=2000:
  schema='RDM_ENTRIES_MAP';source=[(n,f,n) for n,f in fs['entries'].items()];prefix='/files/entries/'
 else:return failed('FILES_SCHEMA_NOT_READY','CHECKSUM_RETAINED_JSON_ENTITY_ONLY','RECORD_IDENTITY_FIELDS_ONLY')
 for i,(key,f,name) in enumerate(source):
  if type(f) is not dict or type(name) is not str or not name or ('key' in f and f['key']!=name) or type(f.get('size')) is not int or f['size']<0 or type(f.get('checksum')) is not str or not f['checksum']:return failed('FILE_ROW_NOT_READY','CHECKSUM_RETAINED_JSON_ENTITY_ONLY','RECORD_IDENTITY_FIELDS_ONLY')
  pointer=prefix+key.replace('~','~0').replace('/','~1')
  rows.append(dict(index=i,source_JSON_pointer=pointer,literal_name=name,raw=f))
 fields={k:dict(present=k in m,type=type(m[k]).__name__ if k in m else None,raw=m.get(k)) for k in FIELDS}
 return dict(P1='CHECKSUM_RETAINED_JSON_ENTITY_ONLY',P2='RECORD_IDENTITY_FIELDS_ONLY',P3='FILE_INVENTORY_METADATA_ONLY',reason='REPRESENTED_METADATA_ONLY',raw_record_id=identity,raw_record_id_type=type(identity).__name__,metadata_fields=fields,file_schema=schema,file_records=rows,file_count=len(rows),expected_name_presence={n:any(x['literal_name']==n for x in rows) for n in NAMES},unknown_top_level_fields_preserved_in_raw=True,descriptions_or_abstracts_projected=False,document_or_method_or_native_admitted=False,file_bytes_or_checksums_verified=False,rights_or_affiliation_or_peer_review_verified=False,future_file_requests=0)
def analyze(r,b):
 if not entity_ready(r,b):return failed('HTTP_OR_TRANSFER_NOT_READY')
 try:v=strict_json(b)
 except (ValueError,UnicodeError,RecursionError,OverflowError):return failed('STRICT_JSON_NOT_READY')
 return metadata(v)
