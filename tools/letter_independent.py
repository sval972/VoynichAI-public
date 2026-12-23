"""Separate extraction and exact enumeration. No database adapter."""
from fractions import Fraction as Q
from itertools import product
from collections import Counter

def scan(r,slots):
    s=r['text_without_comments']
    ans=[]
    for t in slots:
        j=0
        for k,c in enumerate(s):
            if c.isalpha():j+=1
            if j==t:
                ans.append({'.':'1',',':'?'}.get(s[k+1],'0'))
                break
    assert len(ans)==4
    return ''.join(ans)

def enumerate_all(u,v):
    def measure(bits):
        a,b=bits[:4],bits[4:]
        pairs=[x+y for x,y in zip(a,b)]
        def counts(indices):
            d=[pairs[j] for j in indices]
            return (d.count('01')+d.count('10'),d.count('10'),d.count('01'))
        return counts([2,1]),counts([3,0])
    a=u+v
    events=[measure(k) for k in product(*[('1','0') if b=='?' else (b,) for b in a])]
    plain=[measure(a.replace('?',v)) for v in ('0','1')]
    z={}
    for k,name in enumerate(('near','far')):
        b=z[name]={}
        for j,stat in enumerate(('d','it','zl')):
            vals=[item[k][j] for item in events]
            b[stat+'0']=min(vals)
            b[stat+'1']=max(vals)
        b.update({'fill'+str(j):p[k][0] for j,p in enumerate(plain)})
    z['grid']=tuple(sorted(set(str(i[0])+str(j[0]) for i,j in events)))
    diffs=[i[0]-j[0] for i,j in events]
    z['delta']=[min(diffs),max(diffs)]+[i[0]-j[0] for i,j in plain]
    return z

def verify(rows,out):
    def check(A,z):
        n=len(A)
        if not A:
            assert z is None
            return
        w=Counter(m['sheet'] for m,r in A)
        assert (n,len(w),len({m['q'] for m,r in A}))==(z['rows'],z['sheets'],z['gatherings'])
        for k in ('near','far'):
            assert z[k]=={key:sum(r[k][key] for m,r in A) for key in A[0][1][k]}
            assert [Q(z[k][j],2*n) for j in ('d0','d1','fill0','fill1')]==list(map(Q,z[k+'_rates']))
        for i in range(4):
            assert Q(sum(r['delta'][i] for m,r in A),2*n)==Q(z['equal_row'][i])
            exact=sum(Q(r['delta'][i],w[m['sheet']]) for m,r in A)/(2*len(w))
            assert exact==Q(z['equal_sheet'][i])
        assert len(z['cells'])==9
        for k,(lo,hi) in z['cells'].items():
            assert lo==sum(set(r['grid'])=={k} for m,r in A)
            assert hi==n-sum(k not in set(r['grid']) for m,r in A)
    check(rows,out['full'])
    for field in ('sheet','q','room','split'):
        for omit in [False,True] if field in ('sheet','q') else [False]:
            z=out[('omit_' if omit else '')+field]
            assert set(z)=={m[field] for m,r in rows}
            for name,value in z.items():check([(m,r) for m,r in rows if (m[field]==name)!=omit],value)
