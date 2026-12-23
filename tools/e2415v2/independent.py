import math,json
from collections import defaultdict
def need(x):
    if not x:raise ValueError('audit failed')
def unique(items):
    d=dict(items)
    need(len(d)==len(items))
    return d
def load(b):
    return json.loads(b,object_pairs_hook=unique,parse_constant=lambda _:need(False))
def num(x):return type(x) in (int,float) and math.isfinite(x)
def close(a,b):need(num(a) and math.isclose(a,b,rel_tol=1.e-11,abs_tol=1.e-15))
def plane(pred,y,h):
    need(len(pred)==len(y)==len(h)>0)
    zeros=[0,0]
    hits=[0,0]
    by=defaultdict(list)
    for pair,val,sheet in zip(pred,y,h,strict=True):
        need(type(pair)==list and len(pair)==2 and all(map(num,pair)))
        by[sheet].append([(x-val)**2 for x in pair])
        for j,x in enumerate(pair):
            if abs(x)<=1e-12 or val==0:zeros[j]+=1
            elif (x>0)==(val>0):hits[j]+=1
    avg=lambda seq:math.fsum(seq)/len(seq)
    a,b=[avg([avg([x[j] for x in group]) for group in by.values()]) for j in (0,1)]
    return dict(base=a,full=b,reduction=(a-b)/a if a else None,ties=zeros,correct=hits)

def view(z,y,sheets):
    need(set(z)=={'main','quire','omit','hit'} and set(z['omit'])==set(sheets))
    scores=[]
    for omit,a in [(None,z['main']),(None,z['quire']),*sorted(z['omit'].items())]:
        which=[i for i,h in enumerate(sheets) if h!=omit]
        ans=plane(a['pred'],[y[i] for i in which],[sheets[i] for i in which])
        need(set(a)==set(ans)|{'pred'})
        for key in ('correct','ties'):
            need(a[key]==ans[key] and all(type(x)==int for x in a[key]))
        for key in ('base','full','reduction'):
            if ans[key] is None:need(a[key] is None)
            else:close(a[key],ans[key])
        scores.append(ans['reduction'])
    passed=tuple(x is not None and (x>=.10 if i==0 else x>0) for i,x in enumerate(scores))
    flags=(passed[0],all(passed[2:]),passed[1])
    need(z['hit'] is all(flags))
    return flags,scores

def audit(t,rec):
    need(set(t)=={'images','y','result','joint'} and set(t['result'])=={'IT','ZL'})
    need(len(t['images'])==len(rec)==2*len(t['y'])>0)
    need(len({(v[0],v[1]) for v in rec})==len(rec))
    need(len({v[2] for v in rec})==len({(v[2],v[3]) for v in rec}))
    fractions=[]
    for a,row in zip(t['images'],rec,strict=True):
        need(len(a)==2 and all(type(v)==int for v in a))
        n,d=a
        need(0<=n<=d==360*row[-1] and d>0)
        fractions.append(n/d)
    h=[]
    y=[]
    for j,(r,v) in enumerate(zip(rec[::2],rec[1::2],strict=True)):
        need(r[0]==v[0] and (j==0 or rec[2*j-2][0]<r[0]) and (r[1],v[1])==('r','v') and r[2:4]==v[2:4])
        h.append(r[2])
        y.append(math.sqrt(fractions[2*j])-math.sqrt(fractions[2*j+1]))
        close(t['y'][j],y[-1])
    tests={w:view(a,y,h) for w,a in t['result'].items()}
    need(t['joint'] is all(all(v[0]) for v in tests.values()))
    return {w:dict(passed=f,zero=sum(x is None for x in s),primary=s[0],gathering=s[1],
                   worst_deletion=min((x for x in s[2:] if x is not None),default=None)) for w,(f,s) in tests.items()}

