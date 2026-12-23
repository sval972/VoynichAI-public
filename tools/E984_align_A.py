"""Bitset LCS upper bound, then complete row-band optimal edit-path count."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1]

def lcs_length(a,b):
 masks={}
 for j,c in enumerate(b):masks[c]=masks.get(c,0)|(1<<j)
 state=0
 for c in a:
  x=masks.get(c,0)|state;state=x&~(x-((state<<1)|1))
 return state.bit_count()

def banded(a,b,U):
 if type(U)is not int or U<0:raise ValueError('band')
 n,m=len(a),len(b);inf=U+1;previous=[inf]*(m+1);pc=[0]*(m+1);cells=0
 for j in range(min(m,U)+1):previous[j]=j;pc[j]=1;cells+=1
 for i in range(1,n+1):
  current=[inf]*(m+1);cc=[0]*(m+1)
  if i<=U:current[0]=i;cc[0]=1;cells+=1
  for j in range(max(1,i-U),min(m,i+U)+1):
   up=previous[j]+1;left=current[j-1]+1;diag=previous[j-1]+(a[i-1]!=b[j-1]);best=min(up,left,diag);cells+=1
   if best<=U:
    count=(pc[j]if up==best else 0)+(cc[j-1]if left==best else 0)+(pc[j-1]if diag==best else 0)
    current[j]=best;cc[j]=min(2,count)
  previous,pc=current,cc
 return (previous[m],pc[m],cells)if previous[m]<=U and pc[m]else(None,None,cells)

def compute(a,b,cap=4096):
 lcs=lcs_length(a,b);U=len(a)+len(b)-2*lcs;diagnostic=dict(algorithm='BITSET_LCS_AND_ROW_BAND_DP',LCS_length=lcs,valid_insertion_deletion_upper_bound=U,no_prefix_or_suffix_trim=True)
 if U>cap:return None,None,diagnostic
 distance,count,cells=banded(a,b,U);assert distance is not None and count in [1,2]
 return distance,count,dict(**diagnostic,visited_cells=cells)

def inspect_problem(spec,diagnostic_path):
 if type(spec)is not dict or set(spec)!={'version','inputs','orientation','unit','costs','optimal_path_count_cap','DP_upper_bound_cap','projection_scalar_cap','source_text_human_display','no_new_request_or_native_input'}or spec['version']!='E984_LOCAL_FIXED_LITERAL_ALIGNMENT_V1':raise ValueError('spec')
 if spec['costs']!={'match':0,'substitution':1,'deletion':1,'insertion':1}or any(type(v)is not int for v in spec['costs'].values())or spec['optimal_path_count_cap']!=2 or type(spec['optimal_path_count_cap'])is not int or spec['DP_upper_bound_cap']!=4096 or type(spec['DP_upper_bound_cap'])is not int or spec['source_text_human_display']is not False or spec['no_new_request_or_native_input']is not True or spec['orientation']!='diplomatic_to_normalized'or spec['unit']!='All original UTF8 Unicode scalars including terminal line endings'or type(spec['projection_scalar_cap'])is not int or spec['projection_scalar_cap']!=4096:raise ValueError('fixed estimand')
 if type(spec['inputs'])is not list or len(spec['inputs'])!=2:raise ValueError('pair')
 frames=[];texts=[];pins={}
 for i,row in enumerate(spec['inputs']):
  if type(row)is not dict or set(row)!={'repository_path','local_path','url','bytes','git_blob_sha1','sha256'}:raise ValueError('input entry')
  path=(R/row['local_path']).resolve()
  if not path.is_relative_to(R)or type(row['bytes'])is not int or not 0<=row['bytes']<=65536 or path.stat().st_size!=row['bytes']:raise ValueError('input bounds')
  raw=path.read_bytes();h=hashlib.sha256(raw).hexdigest();g=hashlib.sha1(b'blob '+str(len(raw)).encode('ascii')+b'\0'+raw).hexdigest()
  if h!=row['sha256']or g!=row['git_blob_sha1']:raise ValueError('input identity')
  text=raw.decode('utf8')
  if len(text)>32768:raise ValueError('scalar cap')
  frames.append(dict(index=i,bytes=len(raw),SHA256=h,Git_blob_SHA1=g,Unicode_scalars=len(text),CRLF=text.count('\r\n'),bare_CR=text.count('\r')-text.count('\r\n'),bare_LF=text.count('\n')-text.count('\r\n')));texts.append(text);pins[path]=h
 d,c,diagnostic=compute(*texts);out=(R/diagnostic_path).resolve()
 if not out.is_relative_to(R/'results/E984/v1'):raise ValueError('diagnostic output')
 with out.open('x',encoding='utf8')as f:json.dump(diagnostic,f,indent=2);f.write('\n')
 for path,h in pins.items():
  if hashlib.sha256(path.read_bytes()).hexdigest()!=h:raise ValueError('input changed')
 return dict(inputs=frames,edit_distance=d,optimal_path_count_cap2=c,prediction_pass=None if c is None else c==1,P1='COMPUTATION_CENSORED'if c is None else'UNIQUE_LITERAL_OPTIMAL_EDIT_PATH_ONLY'if c==1 else'MULTIPLE_LITERAL_OPTIMAL_EDIT_PATHS',all_original_scalars_and_line_endings_preserved=True,no_physical_abbreviation_or_meaning_inference=True)
