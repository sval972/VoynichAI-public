"""Direct checks with independent fit exclusion, weighting and inside counts."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import comb,fsum,isclose
from itertools import chain,product
from functools import lru_cache


def close(x,y):
    if isinstance(y,(list,tuple)):
        for a,b in zip(x,y,strict=True):
            close(a,b)
    else:
        assert isclose(x,y,rel_tol=0,abs_tol=2e-11)


def avg(v):
    return fsum(v)/len(v)


def details(v):
    v=list(v)
    if len(v)<2:
        return v
    deleted=[avg(v[:i]+v[i+1:]) for i in range(len(v))]
    return [avg(v),min(deleted),max(deleted),max(abs(avg(v)-x) for x in deleted)]


def positions(lines,layer=None):
    selected={}
    for l,row in enumerate(lines):
        if len(row)<3:
            continue
        def ok(x):
            return all(len(row[-1][i])==len(x[i]) for i in (0,1) if layer is None or layer==i)
        ids=[i for i,x in enumerate(row) if 0<i<len(row)-1 and ok(x)]
        if ids:
            selected[l]=ids
    return selected


def function(n,k):
    p=[1.]
    def absence(f):
        while len(p)<=f:
            r=len(p)-1
            p.append(p[-1]*max(n-r-k,0)/(n-r))
        return p[f]
    return absence


def direct(pages,source,j,k,layer=None):
    # Build the outside page training set from scratch. Iterate by matching line.
    results={}
    counts=Counter()
    key=lambda t:t if j==2 else t[j]
    bags={p:[key(t) for row in lines for t in row] for p,lines in source.items()}
    for p,lines in pages.items():
        lines_used=positions(lines,layer)
        if not lines_used:
            continue
        train=Counter(chain.from_iterable(b for a,b in bags.items() if a!=p))
        g=function(sum(train.values()),k)
        e=[]
        b=[]
        for l,ids in lines_used.items():
            score=lambda i:g(train[key(lines[l][i])])
            e.append(score(-1))
            vals=list(map(score,ids))
            b.append(avg(vals))
            counts['lines']+=1
            counts['controls']+=len(ids)
            counts['unequal']+=any(x!=e[-1] for x in vals)
        results[p]=[avg(e),avg(b),avg(e)-avg(b)]
    counts['pages']=len(results)
    return counts,results


def bridge(panels,pages,z,k):
    def compare(report,rows,source,j,layer):
        counts,data=direct(rows,source,j,k,layer)
        assert all(counts[key]==report[key] for key in ('lines','controls','pages','unequal'))
        for i,key in enumerate(('end','body','gap')):
            close(report[key],details(v[i] for v in data.values()))
        return data
    for j,name in enumerate(('facs','dipl')):
        old=defaultdict(list)
        for a,line in panels[j][0].items():
            old[a[0]].append([(x,x) for i,x in line])
        for step,(rows,training,layer) in enumerate(((old,old,j),(pages,old,j),(pages,pages,j),(pages,pages,None))):
            compare(z[name]['steps'][step],rows,training,j,layer)
    compare(z['merging']['paired'],pages,pages,2,None)
    diff=z['difference']
    for i,(a,b) in enumerate(zip(z['facs']['steps'],z['dipl']['steps'])):
        close(a['gap'][0]-b['gap'][0],diff[i][0])
    close(diff[-1][0]-diff[0][0],sum(t[0] for t in z['facs']['increments'])-sum(t[0] for t in z['dipl']['increments']))
    for key in ('ends','bodies','gap'):
        t=z['merging']
        close(t['fac_minus_dip'][key][0],t['pair_minus_dip'][key][0]-t['pair_minus_fac'][key][0])


def references(pages,k,work,z):
    # Independent derivation via the unconditional number of copies INSIDE
    # a page. Given counts, any cell slot gets its cell-specific proportion.
    def group(x):
        return len(x[0]),x[1]
    counts=defaultdict(Counter)
    by_form=defaultdict(dict)
    totals=Counter()
    for rows in pages.values():
        for row in rows:
            for x in row:
                counts[group(x)][x[0]]+=1
                totals[x[0]]+=1
    for a,d in counts.items():
        for x,n in d.items():
            by_form[x][a]=n
    sizes={a:sum(d.values()) for a,d in counts.items()}
    expected=[]
    lower=[]
    upper=[]
    variance=[]
    for p,lines in pages.items():
        selected=positions(lines)
        if not selected:
            continue
        w=defaultdict(list)
        inside=defaultdict(Counter)
        for l,line in enumerate(lines):
            ids=selected.get(l,[])
            for i,x in enumerate(line):
                a=group(x)
                inside[a][x[0]]+=1
                weight=-1/len(ids) if i in ids else float(bool(ids) and i==len(line)-1)
                w[a].append(weight/len(selected))
        held=Counter(x[0] for line in lines for x in line)
        g=function(sum(totals.values())-sum(held.values()),k)
        @lru_cache(None)
        def moments(x):
            cells=[b for b in by_form[x] if b in inside]
            # Track unconditional mass and first moments per cell at each
            # summed inside count by integer counting, with no selected slot.
            dist={0:(1,[])}
            denom=1
            for b in cells:
                n=sizes[b]
                t=len(w[b])
                r=by_form[x][b]
                denom*=comb(n,t)
                nxt={}
                for i in range(max(0,t+r-n),min(r,t)+1):
                    mass=comb(r,i)*comb(n-r,t-i)
                    for h,(v,m) in dist.items():
                        u,vec=nxt.get(h+i,(0,[0]*(len(m)+1)))
                        nxt[h+i]=(u+v*mass,[a+c*mass for a,c in zip(vec,m+[v*i])])
                dist=nxt
            assert sum(v for v,_ in dist.values())==denom
            return {b:fsum((vec[j]/denom)*g(totals[x]-h) for h,(_,vec) in dist.items())
                    for j,b in enumerate(cells)}
        exp=lo=hi=var=0
        for a,ws in w.items():
            n=len(ws)
            if not any(ws):
                continue
            if work:
                exp+=sum(ws)*fsum(moments(x)[a] for x in counts[a])/n
            else:
                xs=[g(totals[x]-held[x]) for x in inside[a].elements()]
                exp+=sum(xs)*avg(ws)
                lo+=sum(t*u for t,u in zip(sorted(ws),sorted(xs,reverse=True)))
                hi+=sum(t*u for t,u in zip(sorted(ws),sorted(xs)))
                if n>1:
                    # Variance and negative covariance of two distinct draws.
                    v=avg([x*x for x in xs])-avg(xs)**2
                    var+=v*(n*sum(t*t for t in ws)-sum(ws)**2)/(n-1)
        expected.append(exp)
        lower.append(lo)
        upper.append(hi)
        variance.append(var)
    close(z['expected'],details(expected))
    if not work and expected:
        close(z['variance'],sum(variance)/len(variance)**2)
        close(z['minimum'],details(lower))
        close(z['maximum'],details(upper))
    for j in ('observed_minus_expected','residual','observed_minus_diplomatic'):
        if not expected:
            assert not z[j]
    if expected:
        f=direct(pages,pages,0,k)[1]
        d=direct(pages,pages,1,k)[1]
        close(z['observed_minus_expected'],details(f[p][2]-v for p,v in zip(f,expected)))
        close(z['residual'],details(v-d[p][2] for p,v in zip(d,expected)))
        close(z['observed_minus_diplomatic'],details(f[p][2]-d[p][2] for p in d))


def predictions(pages,raw,z):
    def samples(lines):
        for line in lines:
            if len(line)>2:
                for i,(x,d) in enumerate(line[1:]):
                    yield d,len(x),i==len(line)-2,x
    rates=[]
    changes=0
    for p,lines in pages.items():
        db=defaultdict(lambda:[Counter(),Counter()])
        for q,train in pages.items():
            if q!=p:
                for d,w,r,x in samples(train):
                    db[d,w][r][x]+=1
        result=[Counter(),Counter()]
        for d,w,r,x in samples(lines):
            c=result[r]
            c['attempts']+=1
            a,b=db[d,w]
            allc=a+b
            if len(allc)<2:
                c['few_forms']+=1
            elif not (a and b):
                c['missing_role']+=1
            else:
                rank=sorted(sorted(allc),key=allc.get,reverse=True)
                base=rank[0]
                alt=max(rank,key=lambda y:db[d,w][r][y]+F(2*allc[y],sum(allc.values())))
                c['predicted']+=1
                c['unseen']+=x not in rank
                c['changed']+=base!=alt
                c[{(False,False):'neither',(True,True):'both',(True,False):'loss',(False,True):'win'}[base==x,alt==x]]+=1
        assert result==raw.get(p,[Counter(),Counter()])
        if all(c['predicted'] for c in result):
            changes+=sum(c['changed'] for c in result)
            rates.append([avg([(c['both']+c[t])/c['predicted'] for c in result]) for t in ('loss','win')])
    assert len(rates)==z['balanced_pages'] and changes==sum(x['changed'] for x in z['balanced'])
    for j,key in enumerate(('baseline','role')):
        close(z[key],details(v[j] for v in rates))
    close(z['gain'],details(b-a for a,b in rates))
