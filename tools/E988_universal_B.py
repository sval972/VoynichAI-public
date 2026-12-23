"""Anti-diagonal tables and explicit surviving-edge cut sweep; no producer import."""
import array,hashlib,json,pathlib,sys

def certify(x,y,target,cell_cap=30000000,emit=None):
 if type(target)!=int or target<0 or target>4096 or type(cell_cap)!=int or cell_cap<0:raise ValueError('bound types')
 n=len(x);m=len(y);change=m-n
 if target<abs(change):return {'status':'REFUSED_BOUND','distance':None,'universal_pairs':None},{}
 lower=(change-target+1)//2;upper=(change+target)//2
 lows=[];highs=[];offset=[];total_cells=0
 for rank in range(n+m+1):
  low=max(0,rank-m,(rank-upper+1)//2);high=min(n,rank,(rank-lower)//2)
  lows.append(low);highs.append(high);offset.append(total_cells);total_cells+=max(0,high-low+1)
 if total_cells>cell_cap:return {'status':'CENSORED_CELL_CAP','distance':None,'universal_pairs':None,'cells':total_cells},{}
 infinity=target+1;forward=array.array('H',[infinity])*total_cells;reverse=array.array('H',[infinity])*total_cells;multiplicity=array.array('B',[0])*total_cells
 def index(k,i):
  if k<0 or k>=len(lows)or i<lows[k]or i>highs[k]:return None
  return offset[k]+i-lows[k]
 def distance(table,k,i):
  pos=index(k,i);return infinity if pos is None else table[pos]
 def count(k,i):
  pos=index(k,i);return 0 if pos is None else multiplicity[pos]
 for k in range(n+m+1):
  for i in range(lows[k],highs[k]+1):
   j=k-i;pos=offset[k]+i-lows[k]
   if not i and not j:forward[pos]=0;multiplicity[pos]=1;continue
   delete=distance(forward,k-1,i-1)+1 if i else infinity
   insert=distance(forward,k-1,i)+1 if j else infinity
   replace=distance(forward,k-2,i-1)+int(x[i-1]!=y[j-1])if i and j else infinity
   best=min(delete,insert,replace)
   if best<=target:
    forward[pos]=best;ways=0
    if delete==best:ways+=count(k-1,i-1)
    if insert==best:ways+=count(k-1,i)
    if replace==best:ways+=count(k-2,i-1)
    multiplicity[pos]=2 if ways>1 else ways
 end=index(n+m,n)
 if end is None or forward[end]!=target:return {'status':'REFUSED_DISTANCE_PIN','distance':None,'universal_pairs':None,'cells':total_cells},{}
 path_count=int(multiplicity[end]);del multiplicity
 for k in range(n+m,-1,-1):
  for i in range(lows[k],highs[k]+1):
   j=k-i;pos=offset[k]+i-lows[k]
   if i==n and j==m:reverse[pos]=0;continue
   delete=distance(reverse,k+1,i+1)+1 if i<n else infinity
   insert=distance(reverse,k+1,i)+1 if j<m else infinity
   replace=distance(reverse,k+2,i+1)+int(x[i]!=y[j])if i<n and j<m else infinity
   reverse[pos]=min(infinity,delete,insert,replace)
 pending=[];universal=set();edge_total=match_total=0
 for k in range(n+m):
  current=[];new_diagonals=[]
  for i in range(lows[k],highs[k]+1):
   j=k-i;pos=offset[k]+i-lows[k];prefix=forward[pos]
   if prefix+reverse[pos]!=target:continue
   if i<n and prefix+1+distance(reverse,k+1,i+1)==target:
    current.append((i,j,0));edge_total+=1
   if j<m and prefix+1+distance(reverse,k+1,i)==target:
    current.append((i,j,1));edge_total+=1
   if i<n and j<m and prefix+int(x[i]!=y[j])+distance(reverse,k+2,i+1)==target:
    edge=(i,j,2);current.append(edge);new_diagonals.append(edge);edge_total+=1;match_total+=int(x[i]==y[j])
  active=pending+current
  if len(active)==0:raise ValueError('rank cut not covered')
  if len(active)==1:universal.add(active[0])
  pending=new_diagonals
 pairs=sorted([i,j]for i,j,kind in universal if kind==2 and x[i]==y[j]);raw=bytearray()
 for i,j in pairs:raw.extend(i.to_bytes(4,'little'));raw.extend(j.to_bytes(4,'little'))
 raw=bytes(raw);short=min(n,m)
 result=dict(status='COMPLETE',distance=target,optimal_path_count_cap2=path_count,cells=total_cells,optimal_edges=edge_total,optimal_match_edges=match_total,universal_edges=len(universal),universal_match_count=len(pairs),universal_match_coordinate_bytes=len(raw),universal_match_coordinate_SHA256=hashlib.sha256(raw).hexdigest(),shorter_scalar_count=short,prediction_pass=None if short==0 else len(pairs)*2>=short,universal_pairs=pairs)
 files={}
 if emit is not None:
  root=pathlib.Path(emit);root.mkdir(exist_ok=False)
  for name,table in [('forward_u16le.bin',forward),('backward_u16le.bin',reverse)]:
   if sys.byteorder=='big':table.byteswap()
   with(root/name).open('xb')as handle:table.tofile(handle)
  with(root/'universal_match_u32le.bin').open('xb')as handle:handle.write(raw)
  with(root/'geometry.json').open('x',encoding='utf8')as handle:json.dump(dict(layout='ANTIDIAGONALS',n=n,m=m,D=target,delta_low=lower,delta_high=upper,offsets=offset,low=lows,high=highs,entry_width_bytes=2,endian='little',cell_count=total_cells),handle,separators=(',',':'));handle.write('\n')
  for path in root.iterdir():files[str(path)]={'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
 return result,files
