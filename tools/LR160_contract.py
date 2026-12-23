import re,json
from tools.E781_contract import strict_json
from tools.E844_io import scalar
ID='botanicalmagazi00unkngoog';URLS=['https://archive.org/metadata/'+ID];CAP=524288
HEADERS={'User-Agent':'VoynichAI bounded selected botanical item metadata research','Accept':'application/json','Accept-Encoding':'identity'}
FIELDS=['title','creator','date','year','volume','publisher','language','rights','licenseurl','description','collection','google-id','contributor','sponsor','ppi','imagecount','scanningcentre']
def plan(v):
 expected=dict(URLs=URLS,max_GETs=1,per_entity_cap=CAP,total_entity_cap=CAP,no_redirect_retry_or_substitution=True,single_metadata_request_only=True)
 if v!=expected or any(type(v[k])is not int for k in ['max_GETs','per_entity_cap','total_entity_cap']) or v['no_redirect_retry_or_substitution']is not True or v['single_metadata_request_only']is not True:raise ValueError('exact one-request plan')
 return True
def entity_ready(r,b,index):
 if type(index)is not int or index!=0 or type(r)is not dict or type(b)is not bytes or len(b)>CAP:return False
 if type(r.get('status'))is not int or r['status']!=200 or r.get('url')!=URLS[0] or r.get('resolved_url')!=URLS[0] or r.get('content_type') not in ['application/json','application/vnd.github+json'] or r.get('error')is not None:return False
 enc=r.get('content_encoding','identity');s=r.get('stream')
 return type(enc)is str and enc.casefold() in ['','identity'] and type(s)is dict and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def bounded(v):return v if len(json.dumps(v,ensure_ascii=True,allow_nan=False,separators=(',',':')))<=4096 else 'UNKNOWN_RAW_PRESERVED_FIELD_LIMIT'
def size(v):
 if type(v)is int:return v if 0<v<=268435456 else None
 if type(v)is not str or not re.fullmatch('[0-9]+',v):return None
 digits=v.lstrip('0') or '0'
 return int(digits) if len(digits)<=9 and 0<int(digits)<=268435456 else None
def descriptor(v,index,restricted):
 n=v['name'];fmt=v.get('format');s=size(v.get('size'))
 if restricted:reason='SOURCE_RESTRICTION_REPORTED'
 elif v.get('source')!='original':reason='NOT_ORIGINAL'
 elif fmt not in ['Text PDF','Image Container PDF']:reason='FORMAT_NOT_QUALIFIED'
 elif re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,159}',n)is None or not n.casefold().endswith('.pdf'):reason='UNSAFE_OR_NONPDF_BASENAME'
 elif s is None:reason='SIZE_NOT_QUALIFIED_OR_OVER_CAP'
 elif type(v.get('md5'))is not str or re.fullmatch('[0-9a-f]{32}',v['md5'])is None:reason='MD5_NOT_QUALIFIED'
 elif type(v.get('sha1'))is not str or re.fullmatch('[0-9a-f]{40}',v['sha1'])is None:reason='SHA1_NOT_QUALIFIED'
 else:reason='ELIGIBLE_ORIGINAL_PDF_DESCRIPTOR_ONLY'
 return dict(file_index=index,**{k:bounded(v.get(k)) for k in ['name','source','format','size','md5','sha1']},parsed_size=s,eligible_original_PDF=reason=='ELIGIBLE_ORIGINAL_PDF_DESCRIPTOR_ONLY',reason=reason)
def inspect(x,i):
 bad=dict(ready=False,reason='SELECTED_ITEM_SCHEMA_NOT_READY',projection=None)
 if i!=0 or type(x)is not dict:return bad
 m=x.get('metadata');files=x.get('files')
 if type(m)is not dict or m.get('identifier')!=ID or type(files)is not list or not 1<=len(files)<=256:return bad
 if 'files_count'in x and (type(x['files_count'])is not int or x['files_count']!=len(files)):return bad
 names=[];pdf=[];scan=[];selected=None;a=m.get('access-restricted-item');restricted=x.get('is_dark')is True or a is True or type(a)is str and a=='true'
 for j,v in enumerate(files):
  n=v.get('name') if type(v)is dict else None
  if type(n)is not str or len(n)>512 or n in names:return bad
  names.append(n);fmt=v.get('format');is_pdf=n.casefold().endswith('.pdf') or type(fmt)is str and 'pdf'in fmt.casefold();is_scan=n.casefold().endswith('_scandata.xml') or fmt=='Scandata'
  if is_pdf:
   d=descriptor(v,j,restricted);pdf.append(d)
   if d['eligible_original_PDF'] and selected is None:selected={**d,'future_download_URL':'https://archive.org/download/'+ID+'/'+n}
  if is_scan:scan.append(dict(file_index=j,**{k:bounded(v.get(k)) for k in ['name','source','format','size','md5','sha1']}))
  if len(pdf)>16 or len(scan)>16:return dict(ready=False,reason='DESCRIPTOR_COUNT_CAP',projection=None)
 metadata={k:bounded(m[k]) if k in m else 'UNKNOWN_MISSING_FIELD' for k in FIELDS}
 return dict(ready=True,reason='SELECTED_ITEM_METADATA_ONLY',projection=dict(identifier=ID,metadata=metadata,returned_files=len(files),PDF_descriptors=pdf,scandata_descriptors=scan,selected_original_PDF=selected,restriction_fields=dict(is_dark=dict(present='is_dark'in x,value=bounded(x.get('is_dark'))),access_restricted_item=dict(present='access-restricted-item'in m,value=bounded(a))),restrictions_absent_or_other_not_clearance=True,physical_edition_file_content_labels_terms_overlap_and_model_unverified=True))
def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:return inspect(scalar(strict_json(b)),i)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='STRICT_JSON_NOT_READY',projection=None)
