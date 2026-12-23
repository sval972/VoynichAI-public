"""Inventions and independent context, donor and probability arithmetic."""
import sys,itertools,random
from pathlib import Path
from collections import Counter,defaultdict
from math import fsum
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ending_frame as f,ending_laws as m

def close(x,y):
    assert abs(x-y)<1e-11,(x,y)
def oracle(tokens):
    cnt=defaultdict(Counter)
    B=defaultdict(set)
    for t in tokens:
        z=t[:-2]
        j=m.IX[t[-2:]]
        B[z].add(j)
        for h in [0,1,2,3,4]:
            key=(h,z[0],len(z),z[-2:]) if h==4 else (h,z[len(z)-h:])
            cnt[key][j]+=1
    def calculate(x,d):
        c=[cnt[h,x[len(x)-h:]] for h in range(4)]+[cnt[4,x[0],len(x),x[-2:]]]
        denom=[sum(y.values())+(16 if i else 625) for i,y in enumerate(c)]
        # Expand backoff as a weighted sum rather than recurrently smoothing.
        u=1
        terms=[]
        for i in range(4,-1,-1):
            terms.append((u/denom[i],c[i]))
            u*=16/denom[i]
        F=[0 if e in B[x] else sum(w*n[e] for w,n in terms)+terms[-1][0] for e in m.ALL]
        norm=fsum(F)
        D=[]
        a,b=Counter(),Counter()
        excluded=0
        for z in sorted(B):
            if z!=x and z.endswith(x[-2:]):
                R=B[z].difference(B[x])
                if not R:
                    excluded+=1
                    continue
                flag=int(not B[z].isdisjoint(B[x]))
                assert (d['b']>>len(D))&1==flag
                D.append([len(B[z]),sorted(R)])
                for e in R:
                    a[e]+=1/len(R)
                    b[e]+=(1+flag)/len(R)
        assert D==d['D'] and excluded==d['empty'] and set(d['S'])==B[x]
        N,M=sum(a.values()),sum(b.values())
        for e in m.ALL:
            prior=F[e]/norm
            close(prior,d['F'][e])
            close(d['p'][e],(prior+a[e]/N)/2 if N else prior)
            close(d['q'][e],(prior+b[e]/M)/2 if M else prior)
    return calculate

def verify_controls(d,tag,lists):
    for kind,L in lists.items():
        cells=defaultdict(list)
        for i,(k,r) in enumerate(d['D']):cells[k if kind=='T' else len(r)].append(i)
        assert len(L)==99
        for j,b in enumerate(L):
            expected=0
            for size,idx in cells.items():
                order=idx[:]
                random.Random('/'.join(['ends','20261221',tag,kind,str(size),str(j)])).shuffle(order)
                for i,k in zip(idx,order):expected|=((d['b']>>k)&1)<<i
            assert b==expected

def test():
    from check_sheet_pair_input import made
    # Gap, protected records and original slot ordinals.
    r=made(text='aaaaa.abcde.?.abcdf.efghi,jklmn.aaaaa')
    r.update(page_variables={},source_line_start=1,source_line_end=1)
    row=f.cov.project([(r,'a','1')],{'a':0})[0]
    z,_=f.mask(row)
    assert [p[2] for p,t in z]==[1,3]
    from dataclasses import replace
    z=[replace(row[0],loc=str(i),sheet='q'+str(i),fold=i,slots=('xxxxx',t,t,'yyyyy'))
       for i,t in enumerate(('aabczz','aabcaa','aabcaa','babcaa','cabcbb'))]
    frame,x,y=f.frame(z,'support')
    assert not y and len(frame['positions'])==2 and len(x)==1
    k,base,fit=x[0]
    assert (k,base)==(0,'aabc') and fit[1][base]=={0}
    assert f.frame(z,'join')[2]==[624]*2
    z[0]=replace(z[0],slots=('aaaaa','aabczy','aabczy','xxxxx'))
    assert f.frame(z,'support')[1][0]==x[0]
    assert f.frame(z,'join')[2]!=[624]*2
    try:f.frame([replace(z[0],sheet='q1')]+z[1:],'support')
    except ValueError:pass
    else:raise AssertionError
    tokens='aaaab aaaab aaaaa aaaaaa abaaaa baaaa baacc caadd caaee daabb eaaab eaaff fzaac gzzbb'.split()
    # x=aaa, observed {aa,ab}. Degree 2 overlap versus degree 2 nonoverlap,
    # remaining size 1 overlap versus size 1 nonoverlap. Other contexts differ.
    for sample in [tokens,['aaaaa'],['aaaaa','baaaa'],['aaaaa','baabb'],['aaaaa','baabb','baaaa']]:
        d=m.forecast(m.learn(sample),'aaa')
        oracle(sample)('aaa',d)
        if sample!=tokens:assert d['q']==d['p']
        else:
            assert d['q']!=d['p'] and d['F'][624]>0 and d['F'][0]==d['F'][1]==0
            for kind in 'TA':
                assert m.movable(d,kind)>0
                # Enumerate all admissible tiny cell assignments.
                choices=[]
                for cell in m.groups(d['D'],kind).values():
                    n=sum((d['b']>>i)&1 for i in cell)
                    choices.append([sum(1<<v for v in group) for group in itertools.combinations(cell,n)])
                options={sum(g) for g in itertools.product(*choices)}
                assert options==set(m.controls(d,'toy')[kind])
                for b in options:
                    q=m.mix(d['F'],m.votes(d['D'],b))
                    m.checks(q,d['S'])
                    for e in m.ALL:
                        weights=[(1+((b>>j)&1)) for j in range(len(d['D']))]
                        direct=sum(w/len(a) for w,(_,a) in zip(weights,d['D']) if e in a)/sum(weights)
                        close(q[e],(d['F'][e]+direct)*.5)
        verify_controls(d,'toy',m.controls(d,'toy'))
    # Equal-probability unseen pairs, no remaining support if all 625 already fit.
    assert m.forecast(m.learn(['aaaaa']),'aaa')['F'][1:]==[1/624]*624 or len(set(m.forecast(m.learn(['aaaaa']),'aaa')['F'][1:]))==1
    try:m.forecast(m.learn(['aaa'+e for e in m.ENDS]),'aaa')
    except AssertionError:pass
    else:raise AssertionError
    print('PASS masked gaps, fold and novelty, relabeling, exhaustive T/A shuffles, direct 625-pair laws')
if __name__=='__main__':test()
