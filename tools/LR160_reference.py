import json
from tools.E781_reference import decode
from tools.LR154_reference import check_scalars
ID='botanicalmagazi00unkngoog';EXPECTED=('https://archive.org/metadata/botanicalmagazi00unkngoog',)
def entity_ready(r,b,i):
 if type(i)!=int or i!=0 or not isinstance(r,dict) or not isinstance(b,bytes) or len(b)>512*1024:return False
 if type(r.get('status'))!=int or r['status']!=200 or r.get('url')!=EXPECTED[0] or r.get('resolved_url')!=EXPECTED[0] or r.get('error')is not None or r.get('content_type') not in ('application/json','application/vnd.github+json'):return False
 e=r.get('content_encoding','identity');s=r.get('stream')
 return isinstance(e,str) and e.lower() in ('','identity') and isinstance(s,dict) and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def field(v):return 'UNKNOWN_RAW_PRESERVED_FIELD_LIMIT' if len(json.dumps(v,separators=(',',':'),ensure_ascii=True,allow_nan=False))>4096 else v
def amount(v):
 if type(v)==int:return v if 1<=v<=2**28 else None
 if not isinstance(v,str) or not v or any(c not in '0123456789' for c in v):return None
 n=0
 for c in v:
  n=n*10+ord(c)-48
  if n>2**28:return None
 return n if n>0 else None
def inspect(x,i):
 bad=dict(ready=False,reason='SELECTED_ITEM_SCHEMA_NOT_READY',projection=None)
 if i!=0 or not isinstance(x,dict):return bad
 meta=x.get('metadata');files=x.get('files')
 if not isinstance(meta,dict) or meta.get('identifier')!=ID or not isinstance(files,list) or len(files)<1 or len(files)>256:return bad
 if 'files_count'in x and (type(x['files_count'])!=int or x['files_count']!=len(files)):return bad
 seen=set();pdfs=[];scans=[];chosen=None;access=meta.get('access-restricted-item');blocked=x.get('is_dark')is True or access is True or isinstance(access,str) and access=='true';alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';rest=alpha+'_.-'
 def hexstr(v,n):return isinstance(v,str) and len(v)==n and all(c in '0123456789abcdef' for c in v)
 for index,item in enumerate(files):
  name=item.get('name') if isinstance(item,dict) else None
  if not isinstance(name,str) or len(name)>512 or name in seen:return bad
  seen.add(name);fmt=item.get('format');is_pdf=name.casefold().endswith('.pdf') or isinstance(fmt,str) and 'pdf'in fmt.casefold();is_scan=name.casefold().endswith('_scandata.xml') or fmt=='Scandata'
  if is_pdf:
   length=amount(item.get('size'))
   if blocked:why='SOURCE_RESTRICTION_REPORTED'
   elif item.get('source')!='original':why='NOT_ORIGINAL'
   elif fmt not in ('Text PDF','Image Container PDF'):why='FORMAT_NOT_QUALIFIED'
   elif not 1<=len(name)<=160 or name[0] not in alpha or any(c not in rest for c in name) or not name.casefold().endswith('.pdf'):why='UNSAFE_OR_NONPDF_BASENAME'
   elif length is None:why='SIZE_NOT_QUALIFIED_OR_OVER_CAP'
   elif not hexstr(item.get('md5'),32):why='MD5_NOT_QUALIFIED'
   elif not hexstr(item.get('sha1'),40):why='SHA1_NOT_QUALIFIED'
   else:why='ELIGIBLE_ORIGINAL_PDF_DESCRIPTOR_ONLY'
   record=dict(file_index=index,**{key:field(item.get(key)) for key in ('name','source','format','size','md5','sha1')},parsed_size=length,eligible_original_PDF=why=='ELIGIBLE_ORIGINAL_PDF_DESCRIPTOR_ONLY',reason=why);pdfs.append(record)
   if chosen is None and record['eligible_original_PDF']:chosen={**record,'future_download_URL':'https://archive.org/download/'+ID+'/'+name}
  if is_scan:scans.append(dict(file_index=index,**{key:field(item.get(key)) for key in ('name','source','format','size','md5','sha1')}))
  if len(pdfs)>16 or len(scans)>16:return dict(ready=False,reason='DESCRIPTOR_COUNT_CAP',projection=None)
 fields=('title','creator','date','year','volume','publisher','language','rights','licenseurl','description','collection','google-id','contributor','sponsor','ppi','imagecount','scanningcentre');selected={k:field(meta[k]) if k in meta else 'UNKNOWN_MISSING_FIELD' for k in fields}
 return dict(ready=True,reason='SELECTED_ITEM_METADATA_ONLY',projection=dict(identifier=ID,metadata=selected,returned_files=len(files),PDF_descriptors=pdfs,scandata_descriptors=scans,selected_original_PDF=chosen,restriction_fields=dict(is_dark=dict(present='is_dark'in x,value=field(x.get('is_dark'))),access_restricted_item=dict(present='access-restricted-item'in meta,value=field(access))),restrictions_absent_or_other_not_clearance=True,physical_edition_file_content_labels_terms_overlap_and_model_unverified=True))
def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:return inspect(check_scalars(decode(b)),i)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='STRICT_JSON_NOT_READY',projection=None)
