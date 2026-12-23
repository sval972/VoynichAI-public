"""Interpretation B: separate decoder, token predicate, size and descriptor logic."""
import json
from tools.E781_reference import decode
from tools.LR154_reference import check_scalars
ID='americanmedicina00mill'
FIELDS=('identifier','title','creator','date','year','volume','publisher','language',
 'rights','licenseurl','description','collection','contributor','sponsor','scanner',
 'scanningcentre','ppi','imagecount')
def retain(x,ks):
 out={}
 for k in ks:
  if k not in x:out[k]={'present':False};continue
  encoded=json.dumps(x[k],separators=(',',':'),ensure_ascii=True,allow_nan=False)
  out[k]={'present':True,'value':x[k]}if len(encoded)<=4096 else{'present':True,'omitted':'WHOLE_FIELD_LIMIT_RAW_RETAINED'}
 return out
def restriction(v):
 if v is None or v is False:return False
 if type(v)==int and v==0:return False
 if isinstance(v,str)and v.lower()in ('','0','false'):return False
 return True
def amount(v):
 if type(v)==int:return v if 1<=v<=2**28 else None
 if not isinstance(v,str)or not v:return None
 n=0
 for c in v:
  if c not in '0123456789':return None
  n=n*10+ord(c)-48
  if n>2**28:return None
 return n if n>0 else None
def supports(v,phrase):
 parts=[v]if isinstance(v,str)else v
 if not isinstance(parts,list)or not 1<=len(parts)<=10 or any(not isinstance(z,str)or len(z)>2048 for z in parts):return False
 text=' '.join(parts).casefold();tokens=[];word=''
 for c in text:
  if c.isalnum()or c=='_':word+=c
  else:
   if word:tokens.append(word);word=''
   tokens.append(c)
 if word:tokens.append(word)
 # Whole-word title sequence permits whitespace only between its three words.
 if len(phrase)==1:return phrase[0]in tokens
 for j,t in enumerate(tokens):
  if t!=phrase[0]:continue
  pos=j+1;okay=True
  for target in phrase[1:]:
   start=pos
   while pos<len(tokens)and tokens[pos].isspace():pos+=1
   if pos==start or pos==len(tokens)or tokens[pos]!=target:okay=False;break
   pos+=1
  if okay:return True
 return False
def normalize(b):
 x=check_scalars(decode(b))
 if not isinstance(x,dict)or x.get('error')is not None:raise ValueError('root')
 m=x.get('metadata');fs=x.get('files')
 if not isinstance(m,dict)or m.get('identifier')!=ID:raise ValueError('identity')
 if not supports(m.get('title'),('american','medicinal','plants'))or not supports(m.get('creator'),('millspaugh',)):raise ValueError('support')
 if not isinstance(fs,list)or not 1<=len(fs)<=256:raise ValueError('files')
 if 'files_count'in x and(type(x['files_count'])!=int or x['files_count']!=len(fs)):raise ValueError('count')
 keys=('is_dark','is_restricted','access-restricted-item','restricted')
 blocked=False
 for d in (x,m):
  for k in keys:
   if k in d and restriction(d[k]):blocked=True
 seen=[];records=[];pdfs=[];scans=[];choice=None
 alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';allowed=alphabet+'_.-'
 def checksum(v,n):return isinstance(v,str)and len(v)==n and all(z in '0123456789abcdef'for z in v)
 for idx,f in enumerate(fs):
  if not isinstance(f,dict):raise ValueError('file record')
  name=f.get('name')
  if not isinstance(name,str)or len(name)<1 or len(name)>512 or name in seen:raise ValueError('name')
  seen.append(name);records.append({'index':idx,'fields':retain(f,f.keys())})
  fmt=f.get('format');pdf=name.lower().endswith('.pdf')or isinstance(fmt,str)and 'pdf'in fmt.lower()
  if pdf:
   num=amount(f.get('size'));private=any(restriction(f[k])for k in ('private','restricted')if k in f)
   if blocked or private:why='SOURCE_RESTRICTION_REPORTED_OR_AMBIGUOUS'
   elif f.get('source')!='original':why='NOT_ORIGINAL'
   elif fmt not in ('Text PDF','Image Container PDF'):why='FORMAT_NOT_QUALIFIED'
   elif not 1<=len(name)<=160 or name[0]not in alphabet or any(z not in allowed for z in name)or not name.lower().endswith('.pdf'):why='UNSAFE_OR_NONPDF_BASENAME'
   elif num is None:why='SIZE_NOT_QUALIFIED_OR_OVER_CAP'
   elif not checksum(f.get('md5'),32):why='MD5_NOT_QUALIFIED'
   elif not checksum(f.get('sha1'),40):why='SHA1_NOT_QUALIFIED'
   else:why='ELIGIBLE_ORIGINAL_PDF_DESCRIPTOR_ONLY'
   rec=dict(index=idx,fields=retain(f,('name','source','format','size','md5','sha1','private','restricted')),parsed_size=num,eligible=why=='ELIGIBLE_ORIGINAL_PDF_DESCRIPTOR_ONLY',reason=why)
   pdfs.append(rec)
   if rec['eligible']and choice is None:choice=rec
  if name.lower().endswith('_scandata.xml')or fmt=='Scandata':scans.append(dict(index=idx,fields=retain(f,f.keys())))
  if len(pdfs)>16 or len(scans)>16:raise ValueError('cap')
 ks=list(FIELDS)+[k for k in m if k not in FIELDS]
 return dict(identifier=ID,metadata=retain(m,ks),root=retain(x,[k for k in x if k not in ('metadata','files')]),
  files=records,returned_files=len(fs),PDF_descriptors=pdfs,scandata_descriptors=scans,
  selected_original_PDF=choice,global_restriction_block=blocked,
  physical_edition_rights_access_labels_and_independence_unverified=True)
