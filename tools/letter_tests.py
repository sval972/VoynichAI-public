"""F. Inventions and masked opportunity arithmetic only."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
from collections import defaultdict
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import letter_compare as c
import letter_independent as a

def record(s,slots,n):
    t='';seg=[''];br=[]
    for k in range(1,n+1):
        t+='a';seg[-1]+='a'
        if k in slots and s[slots.index(k)]!='0':
            certain=s[slots.index(k)]=='1'
            t+='.' if certain else ','
            br.append('certain' if certain else 'uncertain')
            seg.append('')
    return dict(segments=seg,boundaries=br,text_without_comments=t)

def test():
    laws=defaultdict(set)
    for bits in product('01?',repeat=8):
        x,y=''.join(bits[:4]),''.join(bits[4:])
        z=c.evaluate(x,y)
        assert a.enumerate_all(x,y)==z==c.evaluate(x[::-1],y[::-1])
        r=c.evaluate(y,x)
        assert r['delta']==z['delta'] and z['grid']==r['grid']
        for key in ('near','far'):
            for j in '01':
                assert r[key]['it'+j]==z[key]['zl'+j] and r[key]['zl'+j]==z[key]['it'+j]
        if '?' not in bits:
            n,f=map(int,z['grid'][0])
            laws[n+f].add(n-f)
            for j in range(4):
                changed=x[:j]+str(1-int(x[j]))+x[j+1:]
                assert abs(z['delta'][0]-c.evaluate(changed,y)['delta'][0])==1
    assert laws=={0:{0},1:{-1,1},2:{-2,0,2},3:{-1,1},4:{0}}
    for i,j in product((4,9),repeat=2):
        p=(i-3,i,i+1,i+4)
        for code in product('01?',repeat=4):
            x=''.join(code)
            r=record(x,p,i+j+1)
            assert c.locations(r,p)==a.scan(r,p)==x
    def m(h):return dict(sheet=h,q=h[0],room='4',split='train')
    rows=[(m(h),c.evaluate('0000',y)) for h,y in zip(['ax','ax','ay','bz'],['0?10','1?01','??00','?10?'])]
    z=c.table(rows)
    a.verify(rows,z)
    full=z['full']
    worlds=[]
    for t in product(*[r['grid'] for k,r in rows]):
        vals=[Q(int(i)-int(j),2) for i,j in t]
        worlds.append(((vals[0]+vals[1])/2+vals[2]+vals[3])/3)
    assert list(map(Q,full['equal_sheet'][:2]))==[min(worlds),max(worlds)]
    for j in range(3):
        q=[(m(str(i)),c.evaluate('0000','0100' if i<j else '0000')) for i in range(10)]
        v=c.table(q)
        assert c.gate(dict(strict=v,combined=v))==dict(threshold=j>=1,deletions=j>=2,combined=j>=1)
    # At fixed common propensity, integrate all 16 discordance patterns.
    for p in (Q(1,8),Q(7,8)):
        assert sum(p**sum(t)*(1-p)**(4-sum(t))*(t[1]+t[2]-t[0]-t[3])
                   for t in product(range(2),repeat=4))==0
    for k in (1,-1):
        probs=[Q(1,2)+k*Q(min(i,9-i)-2,10) for i in (1,4,5,8)]
        assert (probs[1]+probs[2]-probs[0]-probs[3])/2==k*Q(3,10)
    print('6561 patterns, reversals, four edge layouts, gate, coherent worlds and nulls passed')
def leverage():
    d=json.loads((Path(__file__).resolve().parents[1]/'reports/letter_site/opportunities.json').read_bytes())['counts']
    for key in ('strict','spacing'):
        b=[h['eligible'] for h in d[key]['sheet'].values() if h['eligible']['rows']]
        outer=sum(Q(h['edge_left']+h['edge_right'],2*h['rows']) for h in b)/len(b)
        print(key,len(b),min(h['rows'] for h in b),max(h['rows'] for h in b),outer,float(outer))
if __name__=='__main__':
    if not __debug__ or sys.argv[1:]!=['test']:raise SystemExit('test only')
    test()
    leverage()
