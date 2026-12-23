"""Validated heuristic upper-bound witness, exact anti-diagonal edit DP."""
from pathlib import Path
import difflib,hashlib,json,codecs
R=Path(__file__).resolve().parents[1]

def upper_bound(a,b):
 operations=difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes();x=y=cost=0
 for tag,i,j,k,l in operations:
  if i!=x or k!=y or not 0<=i<=j<=len(a)or not 0<=k<=l<=len(b):raise ValueError('witness coverage')
  if tag=='equal':
   if a[i:j]!=b[k:l]:raise ValueError('witness equality')
  elif tag=='replace':cost+=max(j-i,l-k)
  elif tag=='delete':
   if k!=l:raise ValueError('witness deletion')
   cost+=j-i
  elif tag=='insert':
   if i!=j:raise ValueError('witness insertion')
   cost+=l-k
  else:raise ValueError('witness opcode')
  x,y=j,l
 if x!=len(a)or y!=len(b):raise ValueError('witness exhaustion')
 return cost,operations

def banded(a,b,U):
 if type(U)!=int or U<0:raise ValueError('band')
 n=len(a);m=len(b);inf=U+1;two=[inf]*(n+1);tc=[0]*(n+1);one=[inf]*(n+1);oc=[0]*(n+1);visited=0
 for diagonal in range(n+m+1):
  now=[inf]*(n+1);nc=[0]*(n+1)
  lo=max(0,diagonal-m,(diagonal-U+1)//2);hi=min(n,diagonal,(diagonal+U)//2)
  for i in range(lo,hi+1):
   j=diagonal-i;visited+=1
   if i==0:
    if j<=U:now[i]=j;nc[i]=1
   elif j==0:
    if i<=U:now[i]=i;nc[i]=1
   else:
    deletion=one[i-1]+1;insertion=one[i]+1;substitution=two[i-1]+int(a[i-1]!=b[j-1]);v=min(deletion,insertion,substitution)
    if v<=U:
     multiplicity=0
     if deletion==v:multiplicity+=oc[i-1]
     if insertion==v:multiplicity+=oc[i]
     if substitution==v:multiplicity+=tc[i-1]
     now[i]=v;nc[i]=2 if multiplicity>1 else multiplicity
  two,tc,one,oc=one,oc,now,nc
 if one[n]>U or oc[n]==0:return None,None,visited
 return one[n],oc[n],visited

def compute(a,b,cap=4096):
 U,ops=upper_bound(a,b);diagnostic={'algorithm':'VALIDATED_OPCODE_BOUND_AND_ANTIDIAGONAL_DP','valid_edit_upper_bound':U,'upper_bound_opcodes':ops,'heuristic_witness_not_distance_answer':True,'no_prefix_or_suffix_trim':True}
 if U>cap:return None,None,diagnostic
 distance,count,cells=banded(a,b,U)
 if distance is None or count not in (1,2):raise ValueError('computed upper-bound inconsistency')
 diagnostic['visited_cells']=cells;return distance,count,diagnostic

def inspect_problem(p,diagnostic_path):
 fields=['version','inputs','orientation','unit','costs','optimal_path_count_cap','DP_upper_bound_cap','projection_scalar_cap','source_text_human_display','no_new_request_or_native_input']
 if type(p)!=dict or sorted(p)!=sorted(fields)or p['version']!='E984_LOCAL_FIXED_LITERAL_ALIGNMENT_V1':raise ValueError('configuration')
 if p['orientation']!='diplomatic_to_normalized'or p['costs']!=dict(match=0,substitution=1,deletion=1,insertion=1)or any(type(v)!=int for v in p['costs'].values())or type(p['optimal_path_count_cap'])!=int or p['optimal_path_count_cap']!=2 or type(p['DP_upper_bound_cap'])!=int or p['DP_upper_bound_cap']!=4096 or p['source_text_human_display']is not False or p['no_new_request_or_native_input']is not True or p['unit']!='All original UTF8 Unicode scalars including terminal line endings'or type(p['projection_scalar_cap'])!=int or p['projection_scalar_cap']!=4096:raise ValueError('estimand')
 if type(p['inputs'])!=list or len(p['inputs'])!=2:raise ValueError('two inputs required')
 strings=[];frames=[];pins=[]
 for index,row in enumerate(p['inputs']):
  if type(row)!=dict or sorted(row)!=['bytes','git_blob_sha1','local_path','repository_path','sha256','url']:raise ValueError('input schema')
  path=R.joinpath(row['local_path']).resolve()
  if R not in path.parents or type(row['bytes'])!=int or row['bytes']<0 or row['bytes']>65536 or path.stat().st_size!=row['bytes']:raise ValueError('bounds')
  raw=path.read_bytes();h=hashlib.sha256(raw).hexdigest();g=hashlib.sha1(('blob '+str(len(raw))).encode()+bytes([0])+raw).hexdigest()
  if h!=row['sha256']or g!=row['git_blob_sha1']:raise ValueError('identity')
  decoder=codecs.getincrementaldecoder('utf8')('strict');parts=[]
  for start in range(0,len(raw),97):parts.append(decoder.decode(raw[start:start+97],False))
  parts.append(decoder.decode(b'',True));text=''.join(parts)
  if len(text)>32768:raise ValueError('scalar bound')
  crlf=cr=lf=0;cursor=0
  while cursor<len(text):
   if text[cursor]=='\r':
    if cursor+1<len(text)and text[cursor+1]=='\n':crlf+=1;cursor+=2;continue
    cr+=1
   elif text[cursor]=='\n':lf+=1
   cursor+=1
  frames.append({'index':index,'bytes':len(raw),'SHA256':h,'Git_blob_SHA1':g,'Unicode_scalars':len(text),'CRLF':crlf,'bare_CR':cr,'bare_LF':lf});strings.append(text);pins.append((path,h))
 d,c,diag=compute(*strings);out=R.joinpath(diagnostic_path).resolve()
 if not out.is_relative_to(R/'results/E984/v1'):raise ValueError('output scope')
 with out.open('x',encoding='ascii')as f:json.dump(diag,f,indent=2);f.write('\n')
 for path,h in pins:
  if hashlib.sha256(path.read_bytes()).hexdigest()!=h:raise ValueError('input mutated')
 return {'inputs':frames,'edit_distance':d,'optimal_path_count_cap2':c,'prediction_pass':None if c is None else c==1,'P1':'COMPUTATION_CENSORED'if c is None else'UNIQUE_LITERAL_OPTIMAL_EDIT_PATH_ONLY'if c==1 else'MULTIPLE_LITERAL_OPTIMAL_EDIT_PATHS','all_original_scalars_and_line_endings_preserved':True,'no_physical_abbreviation_or_meaning_inference':True}
