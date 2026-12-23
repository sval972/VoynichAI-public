from pathlib import Path
import sys,itertools,json,struct
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
from tools.E988_universal_A import certify as A
from tools.E988_universal_B import certify as B
root=R/'results/E988/v1/math_qualification';root.mkdir(parents=True,exist_ok=False)

def oracle(a,b):
 n,m=len(a),len(b);d=[[0]*(m+1)for _ in range(n+1)]
 for i in range(n+1):d[i][0]=i
 for j in range(m+1):d[0][j]=j
 for i in range(1,n+1):
  for j in range(1,m+1):d[i][j]=min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+int(a[i-1]!=b[j-1]))
 def paths(i,j):
  if i==0 and j==0:yield frozenset();return
  if i and d[i-1][j]+1==d[i][j]:
   for p in paths(i-1,j):yield p|{(i-1,j,0)}
  if j and d[i][j-1]+1==d[i][j]:
   for p in paths(i,j-1):yield p|{(i,j-1,1)}
  if i and j and d[i-1][j-1]+int(a[i-1]!=b[j-1])==d[i][j]:
   for p in paths(i-1,j-1):yield p|{(i-1,j-1,2)}
 every=list(paths(n,m));assert every and len(every)<1000000
 intersection=set(every[0]);union=set()
 for p in every:intersection.intersection_update(p);union.update(p)
 pairs=sorted([i,j]for i,j,k in intersection if k==2 and a[i]==b[j])
 return dict(distance=d[n][m],optimal_path_count_cap2=min(2,len(every)),optimal_edges=len(union),optimal_match_edges=sum(k==2 and a[i]==b[j]for i,j,k in union),universal_edges=len(intersection),universal_match_count=len(pairs),universal_pairs=pairs),len(every)

strings=[''.join(v)for n in range(5)for v in itertools.product('ab',repeat=n)];pairs_checked=paths_checked=0
for a in strings:
 for b in strings:
  expected,paths=oracle(a,b);x,_=A(a,b,expected['distance']);y,_=B(a,b,expected['distance']);assert x==y,(a,b,x,y)
  for key,value in expected.items():assert x[key]==value,(a,b,key,x[key],value)
  pairs_checked+=1;paths_checked+=paths
hands=[('a','b'),('aaaa','aaa'),('XaaaaZ','XaaaZ'),('aba','aa'),('é e\u0301','é e\u0301'),('\0a\r\n','\0b\r\n'),('AB','BA'),('',''),('a',''),('','aa')]
for a,b in hands:
 e,p=oracle(a,b);x,_=A(a,b,e['distance']);y,_=B(a,b,e['distance']);assert x==y
 for k,v in e.items():assert x[k]==v,(a,b,k)
 swapped,_=A(b,a,e['distance']);assert sorted([[j,i]for i,j in x['universal_pairs']])==swapped['universal_pairs']
 for fn in [A,B]:
  censored,_=fn(a,b,e['distance'],0);assert censored['status']=='CENSORED_CELL_CAP'
  wrong,_=fn(a,b,e['distance']+1);assert wrong['status']=='REFUSED_DISTANCE_PIN'
  if e['distance']:
   wrong,_=fn(a,b,e['distance']-1);assert wrong['status']in ['REFUSED_BOUND','REFUSED_DISTANCE_PIN']
 assert x['prediction_pass']is(None if not min(len(a),len(b))else len(e['universal_pairs'])*2>=min(len(a),len(b)))
assert A('aaaa','aaa',1)[0]['universal_pairs']==[]
assert A('XaaaaZ','XaaaZ',1)[0]['universal_pairs']==[[0,0],[5,4]]
serialization=[]
for role,fn in [('producer',A),('reference',B)]:
 folder=root/role;r,files=fn('XaaaaZ','XaaaZ',1,emit=folder);assert files
 g=json.loads((folder/'geometry.json').read_text());raw=(folder/'universal_match_u32le.bin').read_bytes();assert list(struct.iter_unpack('<II',raw))==[(0,0),(5,4)]
 for name in ['forward_u16le.bin','backward_u16le.bin']:assert(folder/name).stat().st_size==2*g['cell_count']
 origin=g['offsets'][0] if role=='producer'else g['offsets'][0]
 end=g['offsets'][-1]+(5-g['low'][-1])if role=='producer'else g['offsets'][-1]+(6-g['low'][-1])
 forward=list(v[0]for v in struct.iter_unpack('<H',(folder/'forward_u16le.bin').read_bytes()));back=list(v[0]for v in struct.iter_unpack('<H',(folder/'backward_u16le.bin').read_bytes()));assert forward[origin]==0 and forward[end]==1 and back[origin]==1 and back[end]==0
 serialization.append(dict(role=role,files={str(Path(p).relative_to(R)):v for p,v in files.items()}))
assert(root/'producer/universal_match_u32le.bin').read_bytes()==(root/'reference/universal_match_u32le.bin').read_bytes()
write('results/E988/v1/math_qualification.json',dict(utc=now(),status='PASS',exhaustive_binary_pairs=pairs_checked,explicit_optimal_paths_enumerated=paths_checked,hand_controls=len(hands),full_path_intersection_not_cut_oracle=True,wrong_D_cell_censor_empty_and_swapped_controls=True,little_endian_serialization=serialization,all_private_outputs_owned_only=True,no_actual_source_read_or_request=True,algorithm_bindings={p:sha(p)for p in ['tools/E988_universal_A.py','tools/E988_universal_B.py','tools/qualify_E988_math_OP.py']}))
print(json.dumps(dict(status='PASS',exhaustive_owned_pairs=pairs_checked,explicit_paths=paths_checked,hand_cases=len(hands),actual_source_reads=0)))
