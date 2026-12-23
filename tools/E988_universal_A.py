"""Row tables and exact range-add rank cuts; no reference implementation import."""
from array import array
from pathlib import Path
import hashlib,json,struct,sys

def certify(a,b,D,cell_cap=30000000,emit=None):
 if type(D)is not int or not 0<=D<=4096 or type(cell_cap)is not int or cell_cap<0:raise ValueError('bounds')
 n,m=len(a),len(b);delta=m-n
 if D<abs(delta):return dict(status='REFUSED_BOUND',distance=None,universal_pairs=None),{}
 low=-((D-delta)//2);high=(D+delta)//2
 los=[max(0,i+low)for i in range(n+1)];his=[min(m,i+high)for i in range(n+1)];offsets=[];cells=0
 for lo,hi in zip(los,his):offsets.append(cells);cells+=max(0,hi-lo+1)
 if cells>cell_cap:return dict(status='CENSORED_CELL_CAP',distance=None,universal_pairs=None,cells=cells),{}
 inf=D+1;F=array('H',[inf])*cells;G=array('H',[inf])*cells;previous_counts=[];path_count=None
 for i in range(n+1):
  lo,hi,base=los[i],his[i],offsets[i];counts=[0]*max(0,hi-lo+1)
  for j in range(lo,hi+1):
   index=base+j-lo
   if i==0 and j==0:F[index]=0;counts[j-lo]=1;continue
   up=F[offsets[i-1]+j-los[i-1]]+1 if i and los[i-1]<=j<=his[i-1]else inf
   left=F[index-1]+1 if j>lo else inf
   diag=F[offsets[i-1]+j-1-los[i-1]]+int(a[i-1]!=b[j-1])if i and j and los[i-1]<=j-1<=his[i-1]else inf
   best=min(up,left,diag)
   if best<=D:
    F[index]=best;count=0
    if up==best:count+=previous_counts[j-los[i-1]]
    if left==best:count+=counts[j-lo-1]
    if diag==best:count+=previous_counts[j-1-los[i-1]]
    counts[j-lo]=min(2,count)
  previous_counts=counts
 if not los[n]<=m<=his[n]or F[offsets[n]+m-los[n]]!=D:return dict(status='REFUSED_DISTANCE_PIN',distance=None,universal_pairs=None,cells=cells),{}
 path_count=previous_counts[m-los[n]]
 for i in range(n,-1,-1):
  lo,hi,base=los[i],his[i],offsets[i]
  for j in range(hi,lo-1,-1):
   index=base+j-lo
   if i==n and j==m:G[index]=0;continue
   down=G[offsets[i+1]+j-los[i+1]]+1 if i<n and los[i+1]<=j<=his[i+1]else inf
   right=G[index+1]+1 if j<hi else inf
   diagonal=G[offsets[i+1]+j+1-los[i+1]]+int(a[i]!=b[j])if i<n and j<m and los[i+1]<=j+1<=his[i+1]else inf
   G[index]=min(inf,down,right,diagonal)
 cut_count=[0]*(n+m+1);cut_sum=[0]*(n+m+1);edges=matches=0
 def admit(i,j,kind,length):
  edge_id=3*(i*(m+1)+j)+kind;k=i+j
  cut_count[k]+=1;cut_count[k+length]-=1;cut_sum[k]+=edge_id;cut_sum[k+length]-=edge_id
 for i in range(n+1):
  for j in range(los[i],his[i]+1):
   index=offsets[i]+j-los[i];v=F[index]
   if v+G[index]!=D:continue
   if i<n and los[i+1]<=j<=his[i+1]and v+1+G[offsets[i+1]+j-los[i+1]]==D:admit(i,j,0,1);edges+=1
   if j<m and j<his[i]and v+1+G[index+1]==D:admit(i,j,1,1);edges+=1
   if i<n and j<m and los[i+1]<=j+1<=his[i+1]and v+int(a[i]!=b[j])+G[offsets[i+1]+j+1-los[i+1]]==D:
    admit(i,j,2,2);edges+=1;matches+=int(a[i]==b[j])
 universal=set();count=total=0
 for k in range(n+m):
  count+=cut_count[k];total+=cut_sum[k]
  if count<1:raise ValueError('uncovered full-path rank cut')
  if count==1:universal.add(total)
 pairs=[]
 for edge in sorted(universal):
  position,kind=divmod(edge,3);i,j=divmod(position,m+1)
  if kind==2 and a[i]==b[j]:pairs.append([i,j])
 raw=b''.join(struct.pack('<II',i,j)for i,j in pairs)
 result=dict(status='COMPLETE',distance=D,optimal_path_count_cap2=path_count,cells=cells,optimal_edges=edges,optimal_match_edges=matches,universal_edges=len(universal),universal_match_count=len(pairs),universal_match_coordinate_bytes=len(raw),universal_match_coordinate_SHA256=hashlib.sha256(raw).hexdigest(),shorter_scalar_count=min(n,m),prediction_pass=None if not min(n,m)else 2*len(pairs)>=min(n,m),universal_pairs=pairs)
 artifacts={}
 if emit is not None:
  root=Path(emit);root.mkdir(exist_ok=False)
  for name,values in [('forward_u16le.bin',F),('backward_u16le.bin',G)]:
   if sys.byteorder!='little':values.byteswap()
   with(root/name).open('xb')as f:values.tofile(f)
  (root/'universal_match_u32le.bin').open('xb').write(raw)
  (root/'geometry.json').open('x',encoding='utf8').write(json.dumps(dict(layout='ROWS',n=n,m=m,D=D,delta_low=low,delta_high=high,offsets=offsets,low=los,high=his,entry_width_bytes=2,endian='little',cell_count=cells),separators=(',',':'))+'\n')
  for p in root.iterdir():artifacts[str(p)]=dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
 return result,artifacts
