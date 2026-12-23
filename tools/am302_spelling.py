"""Identical physical slots, inventory references and out-of-page prediction."""
from collections import defaultdict,Counter
from fractions import Fraction as F
from functools import lru_cache
from math import comb,fsum
from itertools import chain
from am302_positions import h,LEVELS

mean=h.mean


def summarize(d):
    v=list(d.values())
    return [mean(v),*h.omissions(v)] if len(v)>1 else [mean(v)] if v else []


def difference(x,y):
    assert x.keys()==y.keys()
    return {p:x[p]-y[p] for p in x}


def minus(x,y):
    # Different supports on a bridge. Delete the physical page from both
    # where present, leaving the fits and membership of all other pages fixed.
    if not x or not y:
        return []
    gap=mean(list(x.values()))-mean(list(y.values()))
    if min(len(x),len(y))==1:
        return [gap]
    def drop(z,p):
        return (fsum(z.values())-z.get(p,0))/(len(z)-(p in z))
    d=[drop(x,p)-drop(y,p) for p in x.keys()|y.keys()]
    return [gap,min(d),max(d),max(abs(a-gap) for a in d)]


def width(word,j):
    return len(word[j]) if j<2 else tuple(map(len,word))


def typ(word,j):
    return word[j] if j<2 else word


def cell(word):
    return word[1],len(word[0])


def slots(pages,j=2):
    out={}
    for p,lines in pages.items():
        weights={}
        for l,line in enumerate(lines):
            ids=[t for t in range(1,len(line)-1) if width(line[t],j)==width(line[-1],j)]
            if ids:
                weights[l,len(line)-1]=F(1)
                for i in ids:
                    weights[l,i]=F(-1,len(ids))
        n=sum(w>0 for w in weights.values())
        if n:
            assert sum(weights.values())==0
            out[p]={pos:w/n for pos,w in weights.items()}
    return out


def absence(n,k):
    assert n>=k>0
    denom=comb(n,k)
    num=[denom]
    def g(f):
        assert 0<=f<=n
        f=min(f,n-k+1)
        while len(num)<=f:
            r=len(num)-1
            num.append(num[-1]*(n-r-k)//(n-r))
        ans=num[f]/denom
        assert ans>0 or f==n-k+1
        return ans
    return g


def fits(pages,j,k):
    counts={p:Counter(typ(x,j) for x in chain.from_iterable(lines)) for p,lines in pages.items()}
    whole=sum(counts.values(),Counter())
    look={}
    for p,c in counts.items():
        g=absence(whole.total()-c.total(),k)
        look[p]={x:g(whole[x]-c[x]) for x in c}
    return look


def placement(pages,look,j,weights):
    end={}
    body={}
    unequal=0
    for p,W in weights.items():
        final=[]
        inside=[]
        changed=set()
        for (l,i),w in W.items():
            line=pages[p][l]
            score=lambda t:look[p][typ(line[t],j)]
            value=score(i)
            (final if w>0 else inside).append(float(abs(w))*value)
            if value!=score(-1):
                changed.add(l)
        unequal+=len(changed)
        end[p]=fsum(final)
        body[p]=fsum(inside)
    gap=difference(end,body)
    n=sum(w>0 for W in weights.values() for w in W.values())
    s=dict(pages=len(weights),lines=n,controls=sum(map(len,weights.values()))-n,unequal=unequal,
           end=summarize(end),body=summarize(body),gap=summarize(gap),support=len(weights)>=30 and n>=150)
    return s,(end,body,gap)


def reference(panel,j):
    pick,units,pp=panel
    original=defaultdict(list)
    for key,line in pick.items():
        original[key[0]].append(tuple((x,x) for _,x in line))
    weights=slots(original,j)
    s,values=placement(original,fits(original,j,3000),j,weights)
    # Recalculate the published rule from source, including its old binomial arithmetic.
    fit,span=h.probabilities(units)
    for unit,v,p in zip(units,fit,pp):
        c,ab=h.line_rows(unit,v,0,0)
        assert ab and all(abs(a-b[p])<1e-12 for a,b in zip(ab,values[:2]))
    assert (s['pages'],s['lines'],s['controls'],s['unequal'])==[(139,901,2037,864),(140,937,2020,898)][j]
    for val,prior in zip(values,[(3087,2131,955),(2552,2225,327)][j]):
        assert abs(mean(list(val.values()))*10000-prior)<=.500001
    return original,s,values


def merge(pages,look,weights):
    pairs=Counter(x for lines in pages.values() for x in chain.from_iterable(lines))
    report=[]
    for j in (0,1):
        alts=Counter(x[j] for x in pairs)
        changed=multiple=0
        for p,lines in pages.items():
            for x in chain.from_iterable(lines):
                excess=look[2][p][x]-look[j][p][x[j]]
                assert excess>=0 and (alts[x[j]]>1 or excess==0)
                changed+=excess>0
                multiple+=alts[x[j]]>1
        report.append(dict(forms=len(alts),multiple_forms=sum(z>1 for z in alts.values()),
                           multiple_tokens=multiple,strict_extra_tokens=changed))
    values=[]
    for j in range(3):
        s,v=placement(pages,look[j],j,weights)
        values.append(v)
    def terms(i,j):
        return {k:summarize(difference(a,b)) for k,a,b in zip(('ends','bodies','gap'),values[i],values[j])}
    for p in weights:
        f,d,z=[v[2][p] for v in values]
        assert abs((f-d)-((z-d)-(z-f)))<1e-14
    return dict(pair_forms=len(pairs),alternatives=report,paired=s,fac_minus_dip=terms(0,1),
                pair_minus_fac=terms(2,0),pair_minus_dip=terms(2,1))


def bridge(panels,pages):
    ref=[reference(panel,j) for j,panel in enumerate(panels)]
    print('published originals verified',flush=True)
    looks=[fits(pages,j,3000) for j in range(3)]
    both=slots(pages)
    report={}
    gaps=[]
    for j,name in enumerate(LEVELS):
        original,s,v=ref[j]
        own=slots(pages,j)
        history=[(s,v),placement(pages,fits(original,j,3000),j,own),
                 placement(pages,looks[j],j,own),placement(pages,looks[j],j,both)]
        g=[x[1][2] for x in history]
        gaps.append(g)
        report[name]=dict(steps=[x[0] for x in history],increments=[minus(a,b) for a,b in zip(g[1:],g)])
    report['difference']=[minus(x,y) for x,y in zip(*gaps)]
    report['merging']=merge(pages,looks,both)
    sizes=[sum(map(len,v)) for v in pages.values()]
    report['training']=[sum(sizes)-max(sizes),sum(sizes)-min(sizes)]
    return report


def tables(pages):
    local={}
    allcells=defaultdict(Counter)
    forms=defaultdict(set)
    for p,lines in pages.items():
        cells=defaultdict(list)
        for l,line in enumerate(lines):
            for i,x in enumerate(line):
                a=cell(x)
                cells[a].append((l,i))
                allcells[a][x[0]]+=1
                forms[x[0]].add(a)
        local[p]=cells
    return local,allcells,forms


def page_law(lines,weights,groups,lookup):
    c=Counter()
    moved=set()
    effective=set()
    stats=[[],[],[],[]]
    for ids in groups.values():
        n=len(ids)
        values=sorted(lookup[lines[l][i][0]] for l,i in ids)
        w=sorted(weights.get(t,0) for t in ids)
        mu=mean(values)
        ss=fsum((x-mu)**2 for x in values)
        exp=mu*float(sum(w))
        var=0
        c['strata']+=1
        if w[0] or w[-1]:
            c['scored_strata']+=1
        if values[-1]!=values[0] and (w[0] or w[-1]):
            c['movable_strata']+=1
            c['movable_tokens']+=sum(bool(t) for t in w)
            touched={t[0] for t in ids if t in weights}
            moved.update(touched)
            if w[0]!=w[-1]:
                effective.update(touched)
                c['effective_strata']+=1
                c['effective_tokens']+=sum(bool(t) for t in w)
                var=ss*fsum((float(t)-float(sum(w)/n))**2 for t in w)/(n-1)
        lo=fsum(float(a)*b for a,b in zip(w,reversed(values)))
        hi=fsum(float(a)*b for a,b in zip(w,values))
        for row,t in zip(stats,(exp,var,lo,hi)):
            row.append(t)
    c['movable_lines']=len(moved)
    c['effective_lines']=len(effective)
    c['movable_pages']=int(bool(moved))
    c['effective_pages']=int(bool(effective))
    return c,tuple(map(fsum,stats))


def hyper(n,a,m):
    # Number of a marked items in m slots among n.
    d=comb(n,m)
    return {i:comb(a,i)*comb(n-a,m-i)/d for i in range(max(0,m-n+a),min(a,m)+1)}


def conv(x,y):
    z=Counter()
    for i,u in x.items():
        for j,v in y.items():
            z[i+j]+=u*v
    return z


def work_law(groups,weights,world,forms,g):
    @lru_cache(None)
    def assigned(a):
        counts=world[a]
        n=counts.total()
        terms=[]
        for x,f in counts.items():
            law={0:1.}
            for b in sorted(forms[x]):
                pop=world[b]
                outside=pop.total()-len(groups.get(b,()))
                law=conv(law,hyper(pop.total()-(a==b),pop[x]-(a==b),outside))
            assert abs(fsum(law.values())-1)<1e-11
            terms.append(f/n*fsum(prob*g(freq) for freq,prob in law.items()))
        return fsum(terms)
    return fsum(float(sum(weights.get(t,0) for t in ids))*assigned(a)
                for a,ids in groups.items() if any(t in weights for t in ids))


def leverage(lines,w,groups,world,n,k):
    # Conservative work-wide certificate. Swap one scored occurrence with
    # another variant outside. Recompute both variant scores, including the
    # effects on every other same-form occurrence on the receiving page.
    own=Counter(x[0] for line in lines for x in line)
    coeff=Counter()
    for pos,v in w.items():
        l,i=pos
        coeff[lines[l][i][0]]+=v
    outside=Counter()
    for pop in world.values():
        outside.update(pop)
    outside.subtract(own)
    @lru_cache(None)
    def g(f):
        return comb(n-f,k)
    for a,ids in groups.items():
        local=Counter(lines[l][i][0] for l,i in ids)
        for pos in ids:
            if pos not in w:
                continue
            l,i=pos
            x=lines[l][i][0]
            for y in world[a]-local:
                if x==y:
                    continue
                r,s=outside[x],outside[y]
                pre=coeff[x]*g(r)+coeff[y]*g(s)
                post=(coeff[x]-w[pos])*g(r+1)+(coeff[y]+w[pos])*g(s-1)
                if post!=pre:
                    return True
    return False


def allocation(pages,k,work):
    local,world,forms=tables(pages)
    weights=slots(pages)
    total=sum(c.total() for c in world.values())
    looks=[fits(pages,j,k) for j in (0,1)]
    observed,dip=[placement(pages,looks[j],j,weights)[1][2] for j in range(2)]
    vectors=[{} for _ in range(4)]
    support=Counter()
    for p,w in weights.items():
        c,(ex,var,lo,hi)=page_law(pages[p],w,local[p],looks[0][p])
        assert lo-1e-12<=min(ex,observed[p]) and max(ex,observed[p])<=hi+1e-12
        if work:
            n=total-sum(map(len,pages[p]))
            g=absence(n,k)
            ex=work_law(local[p],w,world,forms,g)
            if not c['effective_pages'] and leverage(pages[p],w,local[p],world,n,k):
                c['effective_pages']=1
                c['effective_tokens']=1
                c['extra_pages_by_swap']=1
        support.update(c)
        for x,y in zip(vectors,(ex,var,lo,hi)):
            x[p]=y
    ex,var,lo,hi=vectors
    s=dict(expected=summarize(ex),observed_minus_expected=summarize(difference(observed,ex)),
           residual=summarize(difference(ex,dip)),observed_minus_diplomatic=summarize(difference(observed,dip)),
           support=support,lower_only=work,qualified=support['effective_pages']>=30 and support['effective_tokens']>=100)
    if work:
        s['support']={key:support[key] for key in ('effective_pages','effective_tokens','extra_pages_by_swap')}
    if not work and weights:
        s.update(variance=fsum(var.values())/len(weights)**2,minimum=summarize(lo),maximum=summarize(hi),
                 min_difference=summarize(difference(lo,dip)),max_difference=summarize(difference(hi,dip)))
    return s


def forecast(pages):
    eligible=defaultdict(list)
    counts=defaultdict(Counter)
    for p,lines in pages.items():
        for line in lines:
            if len(line)<3:
                continue
            for i,x in enumerate(line[1:],1):
                role=int(i==len(line)-1)
                eligible[p].append((cell(x),role,x[0]))
                counts[cell(x)][role,x[0]]+=1
    results={}
    for p,queries in eligible.items():
        own=defaultdict(Counter)
        for a,r,y in queries:
            own[a][r,y]+=1
        rows=[Counter(),Counter()]
        for a,r,y in queries:
            c=rows[r]
            c['attempts']+=1
            train=counts[a]-own[a]
            choices={x for t,x in train}
            if len(choices)<2:
                c['few_forms']+=1
                continue
            if len({t for t,x in train})<2:
                c['missing_role']+=1
                continue
            def rule(role):
                def key(x):
                    n=train[0,x]+train[1,x]
                    return (-(train[r,x]*train.total()+2*n if role else n),-n,x)
                return min(choices,key=key)
            b,u=rule(False),rule(True)
            c.update(dict(predicted=1,changed=b!=u,unseen=y not in choices,
                          both=b==u==y,neither=b!=y and u!=y,win=u==y!=b,loss=b==y!=u))
        results[p]=rows
    return results


def prediction_summary(rows):
    balanced={p:z for p,z in rows.items() if all(x['predicted'] for x in z)}
    def totals(src):
        return [{k:sum(z[j][k] for z in src.values()) for k in
                 ('attempts','few_forms','missing_role','predicted','changed','unseen','both','neither','win','loss')}
                for j in (0,1)]
    def rate(key):
        return {p:sum((F(c['both']+c[key],c['predicted']) for c in z),F())/2 for p,z in balanced.items()}
    b,u=rate('loss'),rate('win')
    d=difference(u,b)
    changed=sum(x['changed'] for x in totals(balanced))
    decision='insufficient'
    if len(d)>=30 and changed>=50:
        decision='gain' if sum(d.values())>max(d.values()) else 'loss' if sum(d.values())<min(d.values()) else 'mixed'
    return dict(query_pages=len(rows),any_pages=sum(any(c['predicted'] for c in z) for z in rows.values()),
                balanced_pages=len(balanced),raw=totals(rows),balanced=totals(balanced),
                baseline=summarize(b),role=summarize(u),gain=summarize(d),decision=decision)
