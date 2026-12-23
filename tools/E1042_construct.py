"""Generated control only: never mutate or impersonate the observed source."""
from fractions import Fraction as F
import copy
from tools.E1042_geometry_A import segments

def pair(t):return [t.numerator,t.denominator]
def value(p):
 assert type(p)is list and len(p)==2 and all(type(n)is int for n in p)and p[1]>0
 t=F(*p);assert pair(t)==p;return t
def tag(i,k,a,b):return dict(group=i,segment=k,t0=pair(a),t1=pair(b))
def reverse(edges):return [(b,a,dict(t,t0=t['t1'],t1=t['t0']))for a,b,t in reversed(edges)]

def construct(groups,witness):
 i,j,a,b=witness;q=groups[i][a];A=groups[i];B=groups[j];original=segments(groups)
 owner=[(u,v,tag(i,k,F(0),F(1)))for k,(u,v)in enumerate(original[i])]
 # A singleton owns a degenerate edge explicitly, placed before the detour.
 prefix=owner[:a]if len(A)>1 else owner;suffix=owner[a:]if len(A)>1 else[]
 target=[];split=None
 for k,(u,v)in enumerate(original[j]):
  if k==b:
   axis=0 if u[0]!=v[0]else 1;t=F(q[axis]-u[axis],v[axis]-u[axis])if u!=v else F(0)
   if len(B)==1:target.append((u,q,tag(j,k,F(0),F(1))));split=1
   else:target.extend([(u,q,tag(j,k,F(0),t)),(q,v,tag(j,k,t,F(1)))]);split=k+1
  else:target.append((u,v,tag(j,k,F(0),F(1))))
 assert split is not None
 edges=prefix+reverse(target[:split])+target+reverse(target[split:])+suffix
 walk=[A[0]]
 for u,v,_ in edges:assert walk[-1]==u;walk.append(v)
 result=[]
 for k,g in enumerate(groups):
  if k!=j:result.append(walk if k==i else copy.deepcopy(g))
 return dict(witness=witness,merged_points=[list(q)for q in walk],generated_groups=[[list(q)for q in g]for g in result],edge_certificate=[t for _,_,t in edges])

def structural(groups,c):
 assert type(c)is dict and set(c)=={'witness','merged_points','generated_groups','edge_certificate'}
 w=c['witness'];assert type(w)is list and len(w)==4 and all(type(n)is int for n in w);i,j,a,b=w
 assert 0<=i<len(groups)and 0<=j<len(groups)and i!=j and 0<=a<len(groups[i])and 0<=b<len(segments(groups)[j])
 walk=c['merged_points'];assert type(walk)is list and len(walk)>=2
 allowed={tuple(q)for g in groups for q in g}
 for q in walk:assert type(q)is list and len(q)==2 and all(type(n)is int and -2147483648<=n<=2147483647 for n in q)and tuple(q)in allowed
 expected=[walk if k==i else[list(q)for q in g]for k,g in enumerate(groups)if k!=j]
 assert c['generated_groups']==expected and len(expected)==len(groups)-1
 return i,j,walk

def verify_certificate(groups,c):
 i,j,walk=structural(groups,c);original=segments(groups);cert=c['edge_certificate'];assert type(cert)is list and len(cert)==len(walk)-1
 covered={(k,s):[]for k in [i,j]for s in range(len(original[k]))}
 for u,v,t in zip(walk,walk[1:],cert):
  assert type(t)is dict and set(t)=={'group','segment','t0','t1'}and type(t['group'])is int and type(t['segment'])is int
  k,s=t['group'],t['segment'];assert(k,s)in covered;x,y=original[k][s];a=value(t['t0']);b=value(t['t1']);assert 0<=a<=1 and 0<=b<=1
  assert all(x[d]+a*(y[d]-x[d])==u[d]and x[d]+b*(y[d]-x[d])==v[d]for d in [0,1]);covered[k,s].append((min(a,b),max(a,b)))
 for(k,s),intervals in covered.items():
  assert intervals
  if original[k][s][0]==original[k][s][1]:continue
  cursor=F(0)
  for a,b in sorted(intervals):assert a<=cursor;cursor=max(cursor,b)
  assert cursor==1
 return True

def serialize(header,groups):
 assert type(header)is dict and header['role']=='trn'and type(header['character'])is str and len(header['character'])==1
 text='WORD '+header['character']+' trn_'+header['site']+'_W'+str(header['writer_number']).zfill(2)+'-'+str(header['repetition']).zfill(2)+'\nNUMSTROKES '+str(len(groups))+'\n'
 for g in groups:
  assert 1<=len(g)<=100000
  for q in g:assert len(q)==2 and all(type(n)is int and -2147483648<=n<=2147483647 for n in q)
  text+='POINTS '+str(len(g))+' # '+' '.join(str(n)for q in g for n in q)+'\n'
 return text.encode('utf8')

def grammar(raw,header,groups,parameters):
 from tools.E1039_parser_A import parse as A
 from tools.E1039_parser_B import parse as B
 left=list(A(raw,parameters));right=list(B(raw,parameters));assert len(left)==len(right)==1 and left==right;r=left[0]
 assert r['stroke_count']==len(groups)and [[point[:2]for point in g['points']]for g in r['strokes']]==groups
 for key in ['character','codepoint','UTF8_hex','role','site','writer_number','repetition']:assert r['header'][key]==header[key]
 return True
