"""Independent receipt checks. Direct substring lookup and complete legal line vocabularies."""
from collections import defaultdict,Counter
from fractions import Fraction as F
from itertools import product
from statistics import mean
import hashlib,random,sys
import ue_frame as f
def legal(r):
    v=r['a'];d=r['d']
    for u in product([False,True],repeat=d.count(False)):
        it=iter(u)
        yield (''.join(x+(' ' if b or next(it) else '') for x,b in zip(v,d))+v[-1]).split()
def certain_possible(rows):
    D=defaultdict(set);P=defaultdict(set)
    for r in rows:
        variants=[set(v) for v in legal(r)]
        for t in set.intersection(*variants):D[t].add(r['h'])
        for t in set.union(*variants):P[t].add(r['h'])
    return D,P
def query(rows,suffix=False):
    Q={}
    for j,r in enumerate(rows):
        if suffix:
            s=''.join(r['a'])
            v=[s[k:k+5] for k in range(1,len(s)-9) if s[k+4]==s[-1]]
            if v:Q[j]=[s[-5:]]+v
        else:
            v=r['a']
            ids=f.independent(v,['certain' if b else 'uncertain' for b in r['d']])
            assert ids==r['ids']
            if ids:Q[j]=[v[-1]]+[v[k] for k in ids]
    return Q
def direct(rows,Q,donors=None):
    if donors is None:donors=rows
    D,P=certain_possible(donors)
    books=defaultdict(list)
    for r in donors:books[r['h']].append(''.join(r['a']))
    pages={k:' '.join(v) for k,v in books.items()}
    answer={};C={}
    for j,ts in Q.items():
        h=rows[j]['h']
        parts=[]
        for t in ts:
            if (t,h) not in C:
                C[t,h]=(int(D[t]<={h}),int(P[t]<={h}),int(not any(t in s for k,s in pages.items() if k!=h)))
            parts.append(C[t,h])
        answer[j]=parts
    return answer
def summary(R,X,col,include=lambda r:True):
    groups=defaultdict(list)
    for j,v in X.items():
        if include(R[j]):groups[R[j]['h']].append((v[0][col],F(sum(t[col] for t in v[1:]),len(v)-1)))
    if not groups:return
    a,b=[mean(mean(F(p[k]) for p in v) for v in groups.values()) for k in (0,1)]
    return [str(a),str(b),str(a-b)]
def verify(R,Q,t,donors=None):
    X=direct(R,Q,donors)
    if not Q:
        assert t is None;return {}
    for j,k in enumerate('DPS'):assert summary(R,X,j)==t['rates'][k]
    return X
def audit(R,w,z):
    M=query(R);X=verify(R,M,z['main'])
    for i,v in X.items():
        for a,b in zip(v,z['observed'][str(i)],strict=True):
            assert a==tuple(int(b['hits'][k]==0) for k in (0,1,3))
    law=z['disrupt']
    assert law['base']==summary(R,X,2)[-1]
    for k,fn in [('sheet',lambda r:r['h']),('gathering',lambda r:r['h'].split('-')[0]),('character',lambda r:r['a'][-1][-1])]:
        assert set(law['drop'][k])=={fn(R[i]) for i in X}
        for name,v in law['drop'][k].items():
            test=summary(R,X,2,lambda r:fn(r)!=name)
            assert test[-1]==v[2] if test else v is None
    A=[r for r in R if not r['h'].startswith('q20-')]
    verify(A,query(A),z['less'])
    assert z['less']['rates']['S'][-1]==law['without20'][2]
    for k,G in [('suffix',R),('suffix_less',A)]:verify(G,query(G,True),z[k])
    # Rebuild S differently. Precollect requested spellings by width, record a bit for each donor sheet.
    terms=set(t for v in M.values() for t in v)
    bylen=defaultdict(set)
    for t in terms:bylen[len(t)].add(t)
    codes={h:1<<i for i,h in enumerate(sorted({r['h'] for r in R}))}
    constant=defaultdict(int)
    def add(line,h,tbl):
        for n,bank in bylen.items():
            for k in range(n,len(line)+1):
                t=line[k-n:k]
                if t in bank:tbl[t]|=h
    for i,r in enumerate(R):
        if i not in M:add(''.join(r['a']),codes[r['h']],constant)
    for j in range(199):
        table=constant.copy();V={};changes=[0,0]
        for i,v in M.items():
            r=R[i];a=r['a'].copy()
            seed=('E2428','permutation',('native',w),j,r['p'],r['i'])
            h=hashlib.sha256(repr(seed).encode()).hexdigest()
            idx=list(range(len(v)));random.Random(int(h,16)).shuffle(idx)
            for k,l in enumerate([-1,*r['ids']]):a[l]=v[idx[k]]
            b=[v[u] for u in idx]
            changes[0]+=b!=v;changes[1]+=sum(t!=u for t,u in zip(v,b))
            add(''.join(a),codes[r['h']],table)
            V[i]=b
        assert changes==law['moves'][j]
        alt={i:[(int(not (table[t]&~codes[R[i]['h']])),) for t in v] for i,v in V.items()}
        fixed={i:[(X[i][M[i].index(t)][2],) for t in v] for i,v in V.items()}
        for tag,Z in [('scores',alt),('fixed',fixed)]:
            assert F(summary(R,Z,0)[-1])*law['den']==law[tag][j]
    assert sum(t<F(law['base'])*law['den'] for t in law['scores'])==law['wins']
    passed=F(law['base'])>=F(3,100) and law['wins']>=190 and F(law['without20'][2])>0 and all(
        v and F(v[2])>0 for k,d in law['drop'].items() for v in d.values())
    assert law['passed']==passed and z['passed']==(passed and F(z['main']['rates']['D'][2])>0)
def shared(A,B):
    assert len(A)==len(B)
    assert all((a['i'],a['p'],a['h'],a['kind'],''.join(a['a']))==(b['i'],b['p'],b['h'],b['kind'],''.join(b['a'])) for a,b in zip(A,B))
    def offset(r):
        pos=[0]
        for t in r['a']:pos.append(pos[-1]+len(t))
        return [(pos[j],pos[j+1]) for j in [len(r['a'])-1]+r['ids']]
    X={i:v for i,v in query(A).items() if B[i]['ids'] and offset(A[i])==offset(B[i])}
    U,V=direct(A,X),direct(B,X)
    C=Counter()
    # Locate a donor with a legal/certain word in one edition and check actual cuts in the other.
    for j,v in X.items():
        for a,b,t in zip(U[j],V[j],v,strict=True):
            assert a[2]==b[2]
            for l in range(2):
                if a[l]==b[l]:continue
                R,S=(A,B) if a[l]==0 else (B,A)
                def found(r):
                    possibilities=[t in words for words in legal(r)]
                    return (all,any)[l](possibilities)
                i=next(k for k,r in enumerate(R) if r['h']!=R[j]['h'] and found(r))
                assert not found(S[i]) and (R[i]['n'],R[i]['d'])!=(S[i]['n'],S[i]['d'])
                C['DP'[l]+('/IT_only' if a[l]==0 else '/ZL_only')]+=1
    return C
if __name__=='__main__':
    f.verify();f.check('lock');f.check('pins')
    data=f.get('rows');score=f.get('score')
    for w in f.W:
        audit(data[w],w,score[w]);print(w,'direct, complete readings, omissions and 199 rebuilt permutations passed',flush=True)
    assert all(score[w]['passed'] for w in f.W)==score['documentary']
    assert score['promote']==(score['documentary'] and all(v['passed'] for v in f.get('calibration').values()))
