"""Masked gallows ranks. Match only interior sites with both divisions certain."""
import sys,itertools
from pathlib import Path
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mo_scope import *
def frame(ix,design,letters):
    rows,log=base(ix,design)
    M=[];A=[]
    for u in rows:
        p,n=u['p'],u['n']
        b,y,t=ix[p,n+1]
        if y.end or t not in ('strict','spacing'):continue
        r=k=j=m=0;sites=[];totals=[];doubt=[]
        for line in range(2):
            a=ix[p,n+line][0];d=a['boundaries']
            doubt.append([i for i,v in enumerate(d) if v=='uncertain'])
            start=r
            for l,v in enumerate(a['segments']):
                j+=1;m+=int(not l or d[l-1]=='certain')
                for i,c in enumerate(v):
                    k+=1
                    if c not in 'pfkt':continue
                    r+=1
                    if not (0<l<len(d) and d[l-1]==d[l]=='certain'):continue
                    sites.append(dict(line=line,rank=r,width=len(v),offset=i,seg=l,word=j,merged=m,char=k))
                    if letters:A.append([c,v[i-1:i]=='c' and v[i+1:i+2]=='h'])
            totals.append(r-start)
        M.append(dict(u,totals=totals,doubt=doubt,sites=sites))
    return M,log,A
def flatten(M):return [dict(v,row=i,h=u['h'],match=[u[k] for k in ('d','section','var')]) for i,u in enumerate(M) for v in u['sites']]
def cell(a,M,variant='rank'):
    rank=variant if variant in ('word','merged','char') else 'rank'
    k=(*a['match'],a[rank],a['offset'])
    if variant not in ('short','total'):k+=a['width'],
    if variant in ('total','fulltotal'):k+=sum(M[a['row']]['totals']),
    return k
def edges(M,variant='rank',valid=lambda u:True,keep=lambda i:True):
    S=flatten(M);G=defaultdict(lambda:[[],[]])
    for i,x in enumerate(S):
        if valid(M[x['row']]) and keep(i):G[cell(x,M,variant)][x['line']].append(i)
    return [(i,j) for a,b in G.values() for i in a for j in b if S[i]['h']!=S[j]['h']]
def counts(M,E):
    S=flatten(M);H={S[i]['h'] for e in E for i in e}
    return [len(E),len({i for i,j in E}),len({j for i,j in E}),len(H),len(set(map(q,H))),len({S[i]['row'] for e in E for i in e})]
def support(M):
    E=edges(M);S=flatten(M)
    # Direct comparisons in independent role lists
    a=[i for i,x in enumerate(S) if x['line']==0];b=[i for i,x in enumerate(S) if x['line']==1]
    def pack(i):
        t=S[i];u=M[t['row']]
        return u['d'],u['section'],u['var'],t['offset'],t['rank']
    values=list(map(pack,range(len(S))))
    pairs={(i,j) for i in a for j in b if values[i]==values[j] and S[i]['h']!=S[j]['h']}
    assert sorted(pairs)==sorted(edges(M,'short'))
    assert sorted((i,j) for i,j in pairs if S[i]['width']==S[j]['width'])==sorted(E)
    return dict(n=len(M),full=counts(M,E),short=len(pairs),prior=len(edges(M,valid=lambda u:u['prev'])),
        outside=counts(M,edges(M,valid=lambda u:q(u['h'])!='q20')),split=Counter(u['label'] for u in M))
def testA():
    ix,P=test()
    M,_,A=frame(ix,P,True)
    assert M[0]['totals']==[6,3] and [x['rank'] for x in M[0]['sites']]==[2,5,7,8] and A[0]==['k',True]
    assert M==frame(ix,P,False)[0] and not edges(M)
    x=[dict(M[0],h='q4-a',sites=[dict(M[0]['sites'][0],line=1)])]
    assert edges(M+x)==[(0,len(flatten(M)))]
    assert not edges(M+x,valid=lambda u:u['prev'])
if __name__=='__main__':
    safe()
    if sys.argv[1:]==['test']:testA()
    elif sys.argv[1:]==['count']:
        check('scopeA');start('countA')
        M,L,C=collect(frame);assert not any(C.values())
        v={w:support(M[w]) for w in W};print(v)
        put('exposureA',L);put('maskA',M);put('supportA',v)
    else:raise ValueError
