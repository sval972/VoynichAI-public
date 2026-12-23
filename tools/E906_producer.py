"""Selected-item interpretation A; independent from reference implementation."""
import json,re
from tools.E781_contract import strict_json
from tools.E844_io import scalar
ID='americanmedicina00mill'
FIELDS=['identifier','title','creator','date','year','volume','publisher','language',
 'rights','licenseurl','description','collection','contributor','sponsor','scanner',
 'scanningcentre','ppi','imagecount']
RK=['is_dark','is_restricted','access-restricted-item','restricted']
def bounded(v):
 return dict(value=v)if len(json.dumps(v,ensure_ascii=True,separators=(',',':'),allow_nan=False))<=4096 else dict(omitted='WHOLE_FIELD_LIMIT_RAW_RETAINED')
def fields(x,keys):
 return {k:dict(present=k in x,**bounded(x[k]))if k in x else dict(present=False)for k in keys}
def blocked(v):
 return not(v is None or v is False or type(v)is int and v==0 or type(v)is str and v.casefold()in ['','false','0'])
def size(v):
 if type(v)is int:return v if 0<v<=268435456 else None
 if type(v)is not str or re.fullmatch('[0-9]+',v)is None:return None
 t=v.lstrip('0')or'0'
 return int(t)if len(t)<=9 and 0<int(t)<=268435456 else None
def words(x,pattern):
 if type(x)is str:x=[x]
 if type(x)is not list or not 1<=len(x)<=10 or any(type(s)is not str or len(s)>2048 for s in x):return False
 return re.search(pattern.casefold(),' '.join(x).casefold())is not None
def normalize(b):
 x=scalar(strict_json(b))
 if type(x)is not dict or x.get('error')is not None:raise ValueError('root error')
 m=x.get('metadata');fs=x.get('files')
 if type(m)is not dict or m.get('identifier')!=ID:raise ValueError('identity')
 if not words(m.get('title'),r'\bAmerican\s+medicinal\s+plants\b')or not words(m.get('creator'),r'\bMillspaugh\b'):raise ValueError('work support')
 if type(fs)is not list or not 1<=len(fs)<=256:raise ValueError('files')
 if 'files_count'in x and(type(x['files_count'])is not int or x['files_count']!=len(fs)):raise ValueError('files_count')
 global_block=any(blocked(d[k])for d in [x,m]for k in RK if k in d)
 names=set();files=[];pdf=[];scans=[];selected=None
 for i,v in enumerate(fs):
  n=v.get('name')if type(v)is dict else None
  if type(n)is not str or not 1<=len(n)<=512 or n in names:raise ValueError('file name')
  names.add(n);files.append(dict(index=i,fields=fields(v,list(v))))
  fmt=v.get('format');p=n.casefold().endswith('.pdf')or type(fmt)is str and 'pdf'in fmt.casefold()
  if p:
   num=size(v.get('size'));private=any(blocked(v[k])for k in ['private','restricted']if k in v)
   if global_block or private:reason='SOURCE_RESTRICTION_REPORTED_OR_AMBIGUOUS'
   elif v.get('source')!='original':reason='NOT_ORIGINAL'
   elif fmt not in ['Text PDF','Image Container PDF']:reason='FORMAT_NOT_QUALIFIED'
   elif re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,159}',n)is None or not n.casefold().endswith('.pdf'):reason='UNSAFE_OR_NONPDF_BASENAME'
   elif num is None:reason='SIZE_NOT_QUALIFIED_OR_OVER_CAP'
   elif type(v.get('md5'))is not str or re.fullmatch('[0-9a-f]{32}',v['md5'])is None:reason='MD5_NOT_QUALIFIED'
   elif type(v.get('sha1'))is not str or re.fullmatch('[0-9a-f]{40}',v['sha1'])is None:reason='SHA1_NOT_QUALIFIED'
   else:reason='ELIGIBLE_ORIGINAL_PDF_DESCRIPTOR_ONLY'
   rec=dict(index=i,fields=fields(v,['name','source','format','size','md5','sha1','private','restricted']),parsed_size=num,eligible=reason=='ELIGIBLE_ORIGINAL_PDF_DESCRIPTOR_ONLY',reason=reason)
   pdf.append(rec)
   if selected is None and rec['eligible']:selected=rec
  if n.casefold().endswith('_scandata.xml')or fmt=='Scandata':scans.append(dict(index=i,fields=fields(v,list(v))))
  if len(pdf)>16 or len(scans)>16:raise ValueError('descriptor cap')
 return dict(identifier=ID,metadata=fields(m,FIELDS+[k for k in m if k not in FIELDS]),
  root=fields(x,[k for k in x if k not in ['metadata','files']]),files=files,returned_files=len(fs),
  PDF_descriptors=pdf,scandata_descriptors=scans,selected_original_PDF=selected,
  global_restriction_block=global_block,physical_edition_rights_access_labels_and_independence_unverified=True)
