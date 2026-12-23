"""Second arithmetic and ordinal checks. No export of units, tokens or addresses."""
import sys
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import accumulate,combinations,product
from math import isclose
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import historical_lineation as m


def close(x,y):
    if x is None or y is None:
        assert x is y
    elif isinstance(y,(tuple,list)):
        for a,b in zip(x,y,strict=True):
            close(a,b)
    else:
        assert isclose(x,y,rel_tol=0,abs_tol=2e-12)


def avg(z):
    return sum(z)/len(z) if z else None


def dropped(v):
    if len(v)<2:
        return None
    d=[avg(v[:i]+v[i+1:]) for i in range(len(v))]
    return min(d),max(d),max(abs(x-avg(v)) for x in d)


def ordinals(lines):
    stop=list(accumulate(map(len,lines)))
    return [list(range(i,j)) for i,j in zip([0]+stop[:-1],stop)]


def audit_wrap(tokens,arms,limits):
    for j,rows in enumerate(arms):
        assert rows==ordinals(rows) and rows[-1][-1]+1==len(tokens)
        if not j:
            continue
        for i,line in enumerate(rows):
            cap=limits[0 if j==1 else 1+i%2]
            cost=lambda ids:len(ids)-1+sum(len(tokens[t]) for t in ids)
            assert len(line)==1 or cost(line)<=cap
            if i+1<len(rows):
                assert cost(line+[line[-1]+1])>cap


def historical(units,meta):
    for j in range(3):
        rates=[]
        windows=0
        for u in units:
            count=Counter()
            n=0
            for seq,arms in u:
                if j==0:
                    audit_wrap(seq,arms,meta['widths'])
                ends=[seq[row[-1]] for row in arms[j]]
                for t in range(3,len(ends)):
                    n+=1
                    for i,h in combinations(range(4),2):
                        x,y=ends[t-3+i],ends[t-3+h]
                        if x==y or len(x)<2 or len(y)<2:
                            continue
                        k=1 if h-i==2 else 2 if h-i==3 or i==1 else 0
                        count[k]+=x[-2:]==y[-2:]
                        count[k+3]+=x[:2]==y[:2]
            windows+=n
            rates.append([count[i]/(2*n) for i in range(6)])
        a,b,c,d,e,f=map(avg,zip(*rates))
        assert windows==meta['windows'][j]
        close(meta['margins'][2*j:2*j+2],(b-max(a,c),b-max(a,c)-e+max(d,f)))


def other_fits(units,k):
    bags=[[v for seq,arms in u for v in seq] for u in units]
    sizes=[]
    ans=[]
    for i,bag in enumerate(bags):
        fit=Counter(t for h,x in enumerate(bags) if i!=h for t in x)
        n=sum(fit.values())
        sizes.append(n)
        assert k<=n
        # Instead of combinations, avoid each of f marked positions successively.
        probs=[1.]
        for r in range(max(fit[x] for x in bag)):
            probs.append(probs[-1]*max(0,n-r-k)/(n-r))
        ans.append({x:probs[fit[x]] for x in bag})
    return ans,[min(sizes),max(sizes)]


def body_line(unit,fit,j,trim):
    rows=[]
    totals=Counter()
    for seq,arms in unit:
        bounds=list(accumulate(map(len,arms[j])))
        for start,stop in zip([0]+bounds,bounds):
            if trim and stop==len(seq):
                continue
            totals['lines']+=1
            full=seq[start:stop]
            matched=[fit[t] for t in full[1:-1] if len(t)==len(full[-1])]
            if not matched:
                totals['short' if len(full)<3 else 'unmatched']+=1
                continue
            final=fit[full[-1]]
            totals['scored']+=1
            totals['unequal']+=len(set([final]+matched))>1
            totals['candidates']+=len(matched)
            rows.append([final,avg(matched)])
    return totals,tuple(map(avg,zip(*rows))) if rows else None


def placements(units,fits,z,trim):
    rows=[[body_line(unit,fit,j,trim) for j in range(3)] for unit,fit in zip(units,fits)]
    chosen=[u for u in rows if all(x[1] for x in u)]
    for label,scope in [('individual',rows),('common',chosen)]:
        for j,name in enumerate(m.ARMS):
            v=z[label][name]
            totals=sum((u[j][0] for u in scope),Counter())
            assert all(v[k]==totals[k] for k in ('lines','short','unmatched','scored','candidates','unequal'))
            r=[u[j][1] for u in scope if u[j][1]]
            assert v['units']==len(r)
            close(v['rates'],tuple(map(avg,zip(*r))) if r else None)
            d=[a-b for a,b in r]
            close(v['gap'],avg(d))
            close(v['omit'],dropped(d))
    assert z['supported']==(len(chosen)>=30 and all(sum(u[j][0]['scored'] for u in chosen)>=150 for j in range(3)))
    for j in (1,2):
        d=[]
        for u in chosen:
            a,b=u[0][1]
            c,f=u[j][1]
            d.append(a-c+f-b)
        v=z['contrasts'][m.ARMS[j]]
        close(v['diff'],avg(d))
        close(v['omit'],dropped(d))


def opposed(unit,fit,j):
    stats=Counter()
    d=[]
    for seq,arms in unit:
        # Two partitions. Classify each ordinal from the boundaries just before
        # and after it, independent of the producer's start/end set subtraction.
        cuts=[list(accumulate(map(len,arms[h]))) for h in (0,j)]
        eligible={}
        for i in range(1,len(seq)-1):
            if i in cuts[0] or i in cuts[1]:
                continue
            sign=int(i+1 in cuts[0])-int(i+1 in cuts[1])
            if sign:
                eligible[i]=sign
                stats['left' if sign>0 else 'right']+=1
        touched=Counter()
        taken=set()
        groups=defaultdict(list)
        for x,y in product(eligible,repeat=2):
            if (eligible[x],eligible[y])!=(1,-1) or len(seq[x])!=len(seq[y]):
                continue
            delta=fit[seq[x]]-fit[seq[y]]
            stats['wins']+=delta>0
            stats['ties']+=delta==0
            stats['pairs']+=1
            touched.update((x,y))
            if x not in taken and y not in taken:
                taken.update((x,y))
                stats['disjoint']+=1
            groups[len(seq[x])].append((Fraction(1+(delta>0)-(delta<0),2),delta))
        for t,n in touched.items():
            stats['left_used' if eligible[t]==1 else 'right_used']+=1
            stats['reused']+=n>1
            stats['extra']+=n-1
        for group in groups.values():
            stats['strata']+=1
            d.append(tuple(map(avg,zip(*group))))
    return stats,tuple(map(avg,zip(*d))) if d else None


def choices(units,fits,out):
    for j in (1,2):
        rows=[opposed(u,fit,j) for u,fit in zip(units,fits)]
        v=out[m.ARMS[j]]
        c=sum((r for r,x in rows),Counter())
        for k in 'wins ties pairs left right left_used right_used disjoint strata reused extra'.split():
            assert v[k]==c[k]
        local=[(r['disjoint'],*x) for r,x in rows if x]
        assert v['units']==len(local)
        assert v['supported']==(len(local)>=30 and c['disjoint']>=100)
        if not local:
            assert 'rate' not in v
            continue
        for i,name in enumerate(('rate','diff'),1):
            vals=[row[i] for row in local]
            close(v[name],avg(vals))
            if len(vals)>1:
                omit=dropped(vals)
                close(v['omit_'+name],omit)
                if i==1:
                    assert v['positive']==(omit[0]>Fraction(1,2))
                    assert v['reverse']==(omit[1]<Fraction(1,2))
        if len(local)>1:
            assert v['min_disjoint']==min(sum(y[0] for i,y in enumerate(local) if i!=h) for h in range(len(local)))


def audit(units,k):
    z=m.analyze(units,k)
    fits,size=other_fits(units,k)
    assert size==z['fit_range']
    for trim,label in enumerate(('complete','trimmed')):
        placements(units,fits,z[label],trim)
    choices(units,fits,z['choices'])
    return z


def invented():
    # Include oversized words, shifts and repeats. Test every six-word sequence.
    for seq in product(('a','bbbb','cd'),repeat=6):
        tokens,arms=m.layouts([seq[:3],seq[3:]],[3,2,4])
        audit_wrap(tokens,arms,[3,2,4])
        for j in (1,2):
            lookup={'a':0,'bbbb':.5,'cd':1}
            a,b=m.endpoints([(tokens,arms)],lookup,j)
            c,d=opposed([(tokens,arms)],lookup,j)
            assert a==c
            close(b,d)
    # Directly count all subsets with repeated types and no fitting occurrences.
    short=[[(list(s),[[[0,1,2]]]*3)] for s in ('aab','aac','abb')]
    for k in range(1,7):
        vals,size=m.probabilities(short,k)
        assert size==[6,6]
        for i,b in enumerate(short):
            other=[x for j,u in enumerate(short) if i!=j for x in u[0][0]]
            draws=list(combinations(other,k))
            for x in b[0][0]:
                assert vals[i][x]==sum(x not in s for s in draws)/len(draws)
        audit(short,k)
    # Same sole scored end d, different same-width body words.
    example=m.layouts([['rrrrr'],['ppp'],list('abcd'),['sssss']],[5,4,6])
    s={'b':0,'c':1,'d':1}
    assert [m.line_rows([example],s,j,0)[1] for j in (0,1)]==[(1,.5),(1,1)]
    assert not m.endpoints([example],s,1)[1]
    left=ordinals([range(n) for n in [3,4,4,4,5,4]])
    right=ordinals([range(n) for n in [5,4,4,4,3,4]])
    same=(['x']*24,[left,right,left])
    assert not m.opposition(same[0],left,left)
    c,v=m.endpoints([same],{'x':0},1)
    assert c['pairs']==c['ties']==16 and c['disjoint']==4 and v==(.5,0)
    seq=['x']*24
    for i in (2,6,10):
        seq[i]='y'
    seq[14]='yy'
    seq[12]=seq[16]='zz'
    uneven=(seq,[left,right,right])
    c,v=m.endpoints([uneven],dict(x=0,y=1,yy=0,zz=1),1)
    assert (c['strata'],c['pairs'],c['wins'],c['disjoint'],c['reused'])==(2,8,6,3,6)
    assert v==(.5,0)  # equal stratum weighting, pooled .75
    audit([[same,uneven],[uneven],[same],[example]],6)
    assert m.omissions([1,0,0])==[0,.5,1/3]
    # Margins and independent wrapping with several runs.
    blocks={i:[[list(('xy','xy','zy','ay'))]*6]*2 for i in range(2)}
    before=m.old.compare(blocks)
    units=[[m.layouts(run,before['widths']) for run in u] for u in blocks.values()]
    historical(units,dict(widths=before['widths'],windows=[v['windows'] for v in before['arms'].values()],
                          margins=[x for v in before['arms'].values() for x in v['margins']]))
    print('invented checks passed')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit(2)
    panel=sys.argv[1]
    if panel=='invented':
        invented()
    elif panel in m.EXPECTED:
        units,meta=m.restore(panel)
        historical(units,meta)
        print(panel,'layout verified',flush=True)
        m.save(panel,dict(meta=meta,**audit(units,3000)))
    else:
        raise SystemExit(2)
