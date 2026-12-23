"""Count in anchor order with separate endpoint corrections and rational lag arithmetic."""
import math
from collections import defaultdict
from fractions import Fraction as F
ORDER=[(0,1,1),(0,3,8),(0,5,7),(2,1,4),(2,3,4),(2,5,8),(4,1,5),(4,3,4),(4,5,1)]
def reference(s):
    n=min(map(len,s))-8
    H=[0,0,0]
    M=[0,0,0]
    raw=[]
    for a,b,w in ORDER:
        x,y=s[a],s[b]
        d=l=r=p=q=0
        for i in range(4,4+n):
            d+=x[i]==y[i]
            l+=y[i-1]==x[i]
            p+=x[i-1]==y[i]
            r+=x[i]==y[i+1]
            q+=y[i]==x[i+1]
        assert l-q==(x[4]==y[3])-(x[n+4]==y[n+3])
        assert r-p==(x[n+3]==y[n+4])-(x[3]==y[4])
        raw.append([d,l,r,p,q])
        t=(abs(a-b)-1)//2
        H[t]+=w*(4*d-l-r-p-q)
        M[t]+=w*d
    h=[F(x,4*n*w) for x,w in zip(H,[14,21,7])]
    m=[F(x,n*w) for x,w in zip(M,[14,21,7])]
    calc=lambda v:(2*v[0]-3*v[1]+v[2])/2
    return raw,[calc(h),calc(m),*h,*m,*[x-y for x,y in zip(m,h)]]
def close(a,b):assert max(abs(x-y) for x,y in zip(a,b,strict=True))<1e-12
def group(rows):
    out=defaultdict(list)
    for h,v in rows:out[h].append(v)
    return {h:[sum(xs)/len(xs) for xs in zip(*vv)] for h,vv in out.items()}
def average(sheets):
    return [sum(xs)/len(xs) for xs in zip(*sheets.values())]
def audit(rows,z):
    s=group(rows)
    m=average(s)
    close(z['mean'],m)
    def q(h):return h.partition('-')[0]
    mins=[]
    for key,f in [('drop_sheet',lambda h:h),('drop_gathering',q)]:
        drops=[]
        for u in set(map(f,s)):
            a=average({h:t for h,t in s.items() if f(h)!=u})
            if key in z:close(z[key][u],a)
            drops.append(a[0])
        mins.append(min(drops))
    close(z['min_drop'],mins)
    assert z['passed']==(m[0]>=F(3,100) and m[1]>0 and m[2]>m[3] and m[2]>m[4] and min(mins)>0)
def check_layout(layout,bank,calculated,raw):
    assigned=[]
    keys=set()
    for g in layout:
        if len(g['n'])<6:continue
        for j,n in enumerate(g['n']):
            k=g['page'],g['start']+j
            assert k not in keys and len(bank[k])==n
            keys.add(k)
            if j<5:continue
            a,v=reference([bank[g['page'],i] for i in range(k[1]-5,k[1]+1)])
            h,b=calculated[len(assigned)]
            assert h==g['sheet']
            close(v,b)
            if raw:
                t=raw[len(assigned)]
                assert t['counts']==a and t['key']==[k[0],g['kind'],k[1]-5]
                assert t['N']==min(g['n'][j-5:j+1])-8 and t['offset']==j-5
                assert t['spacing']==g['spacing'][j-5:j+1]
                close(v,t['values'])
            assigned.append((h,v))
    assert len(assigned)==len(calculated)
    return assigned
