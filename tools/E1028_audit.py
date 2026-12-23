from fractions import Fraction as F
from tools import E1028_io as io
from tools.E1018_data import ledger,load
def summarize(cells,groups,n,group_count):
 assert type(n)is int and type(group_count)is int and n==2*group_count and len(cells)==4*group_count and len(groups)==group_count
 assert [(r['group'],r['trajectory'],r['image']) for r in cells]==[(g,t,i) for g in range(group_count) for t in [2*g,2*g+1] for i in [2*g,2*g+1]]
 values=[]
 for r in cells:
  assert all(type(r[k])is int for k in ['group','trajectory','image','n','hits','k','area']) and 0<=r['hits']<=r['n'] and 0<r['k']<r['area'];s=F(r['hits']*r['area']-r['n']*r['k'],r['n']*(r['area']-r['k']));assert r['score']==[s.numerator,s.denominator];values.append(s)
 margins=[];recorded=[]
 for g,r in enumerate(groups):
  a,b,c,d=values[4*g:4*g+4];m=(a+d-b-c)/2;pair=lambda x:[x.numerator,x.denominator];assert r==dict(group=g,recorded=[pair(a),pair(d)],swapped=[pair(b),pair(c)],margin=pair(m));margins.append(m);recorded.extend([a,d])
 return dict(primary=all(v>0 for v in margins),secondary=all(v>0 for v in recorded),pairs=n,groups=group_count,score_cells=len(cells),positive_margins=sum(v>0 for v in margins),nonpositive_margins=sum(v<=0 for v in margins),positive_recorded=sum(v>0 for v in recorded),nonpositive_recorded=sum(v<=0 for v in recorded),minimum_margin=[min(margins).numerator,min(margins).denominator],minimum_recorded=[min(recorded).numerator,min(recorded).denominator],mapping_status='READY',new_model='centered_max_extent_to_full_square_canvas')
def check(v,c,role):
 cells,raw=ledger(v['ledgers']['scores'],8*2**20);groups,graw=ledger(v['ledgers']['groups'],131072);projection=summarize(cells,groups,c['pair_count'],c['group_count']);assert projection==v['projection'];cases=load(c['inputs'][role],c['pair_count'],c['dimensions']);w,h=c['dimensions'];assert w==h
 for r in cells:
  points=cases[r['trajectory']][0];plane=cases[r['image']][1];assert r['n']==len(points)==len(r['mapped']) and r['area']==w*h and r['k']==plane.count(0) and r['canvas']==[0,w-1,0,h-1]
  # Third direct formula, expressed via doubled center, plus exact rounding intervals.
  columns=[[F(*p[j]) for p in points] for j in range(2)];lo=[min(x) for x in columns];hi=[max(x) for x in columns];d=max(hi[j]-lo[j] for j in range(2));assert d>0
  for p,xy in zip(points,r['mapped']):
   assert all(type(z)is int and 0<=z<w for z in xy)
   for j in range(2):
    z=(w-1)*(d+(2*F(*p[j])-lo[j]-hi[j])*(1 if j==0 else -1))/(2*d)
    assert F(2*xy[j]-1,2)<=z<F(2*xy[j]+1,2)
  assert r['hits']==sum(plane[y*w+x]==0 for x,y in r['mapped'])
 return raw,graw
