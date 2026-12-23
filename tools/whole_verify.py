"""Aggregate-only reconciliation, fabricated track failures and numerical checks."""
import sys,json
from pathlib import Path
from itertools import product,combinations
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
import whole_grade as g,whole_math as m
OUT=Path(__file__).resolve().parents[1]/'reports/whole_row'

def check(d):
    for k,r in d.items():
        a,b=r['sheet_loss'],r['gathering_loss']
        assert len(a)==r['sheets'] and len(b)==r['gatherings']
        for x in [a,b]:
            for i,t in enumerate(['disjoint','comparisons']):
                assert sum(r[t]-h[i] for h in x)==r[t]
        assert sum(r['sheets']-h[2] for h in b)==r['sheets']
        assert r['largest']==max([r['disjoint']-h[0] for h in a]+[0])
        assert r['floor']==(r['disjoint']>=25 and len(a)>=8 and len(b)>=3 and all(h[2]>=5 for h in b))
    for k in ('broad','simple','simple_TS'):
        for metric in ('rows','cells','comparisons','disjoint'):
            for sub in [('train','validation'),('T','S','H','P','B','?')]:
                assert d[k][metric]==sum(d.get(k+'/'+t,{}).get(metric,0) for t in sub)

def checks():
    early=json.loads((OUT/'order.json').read_bytes())
    late=json.loads((OUT/'opposition.json').read_bytes())
    for obj in (early,late):check(obj['frames'])
    assert sum(early['catalogue'].values())==169
    assert sum(early['simple_flags'])==early['frames']['simple']['faces']
    for k,r in late['frames'].items():
        assert all(r[t]<=early['frames'][k][t] for t in ('faces','rows','sheets','disjoint','comparisons','gatherings'))
    for k,t in late['loss'].items():
        assert sum(t.values())==early['frames'][k]['rows'] and t['eligible']==late['frames'][k]['rows']
    assert late['frames']['simple']['gathering_loss'][0]==[9,18,4,4]
    assert late['frames']['broad']['floor'] and not late['frames']['simple']['floor']
    # Tied centers, splits, merges, measured zero and abstention.
    k=dict(hi=0,lo=1,tracks=[50,80],slope=0,lost=None,latent=[[],[]],oracle=[[],[]],raster=[[],[]])
    grade=lambda t:g.grade(dict(key=k,pred=[0,t]))
    a=[50,47,54,[]];b=[80,77,84,[]]
    assert grade([a,b])['auto']==[0,0]
    assert grade([a,a,b])['ambiguous']==1 and grade([a,a,b])['auto'] is None
    assert grade([[47.5,46,50,[]],[52.5,51,55,[]],b])['splits']==1
    assert grade([[65,45,86,[]]])['merges']==1
    # Independently verify the continuous order comparison by ranked permutations.
    for n,p in product(range(1,5),repeat=2):
        for r,s in product(range(1,n+1),range(1,p+1)):
            results=[]
            for x in combinations(range(n+p),n):
                y=sorted(set(range(n+p))-set(x))
                results.append(x[r-1]<y[s-1])
            assert F(sum(results),len(results))==m.compare_order(n,r,p,s)
    # Discrete convolution against exact width tuple enumeration.
    a,b=F(17,20),F(1,25)
    for k in (1,2,3):
        out=[F(0)]*11
        for row in product((0,1,2,3,6,7,8,9,10),repeat=3):
            prob=m.prod(t/5 if x>=6 else (1-t)/4 for t,x in zip((a,a,b),row))
            out[sorted(row,reverse=True)[k-1]]+=prob
        assert out==m.widths(3,1,a,b,a,k)
    print('PASS aggregate conservation, all omissions, split, duplicate, merge, zeros, continuous and discrete rank checks')
if __name__=='__main__':
    assert sys.flags.isolated and __debug__
    checks()
