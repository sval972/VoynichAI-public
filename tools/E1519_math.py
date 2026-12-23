"""Finite productive-parent integrals and exactly matched serial comparator."""
from math import exp,expm1,fsum,log,log1p
from tools.E1479 import logsum,ZERO
LN2=log(2)


def logexpm1(x):
    assert x>=0
    if not x:return ZERO
    return log(expm1(x)) if x<LN2 else x+log1p(-exp(-x))


def softplus(x):return max(0.,x)+log1p(exp(-abs(x))) if x!=ZERO else 0.


class ParentLaw:
    def __init__(self,component,audit):self.component=component;self.audit=audit;self.cache={};self.words={};self.pairs={}

    def incoming(self,word):
        if word in self.cache:return self.cache[word]
        c=self.component;lw=c.word_log(word);stay=c.stay(word);out={word:(lw,log(stay)-lw if stay else ZERO)};D=len(word)*(len(c.alphabet)-1);assert D>0
        for j,old in enumerate(word):
            for new in c.alphabet:
                if new==old:continue
                u=word[:j]+new+word[j+1:];lu=c.word_log(u) if self.audit else lw+c.change(word,j,new)
                if u in self.words:assert abs(self.words[u]-lu)<1e-9
                else:self.words[u]=lu
                out[u]=(lu,-log(D)-max(lw,lu))
        self.cache[word]=out;return out

    def prefixes(self,words):
        roots={};out=[0.];base=0.
        for n,word in enumerate(words,1):
            base+=self.component.word_log(word);incoming=self.incoming(word)
            if self.audit:
                for u,(lu,lr) in incoming.items():
                    if u not in roots:roots[u]=[lu,-(n-1)*LN2]
                for u,pair in roots.items():pair[1]+=logsum([-LN2,-LN2+incoming[u][1]]) if u in incoming else -LN2
                mass=fsum(exp(lu) for lu,_ in roots.values());assert mass<=1+1e-10
                terms=[log(1-mass)-n*LN2] if mass<1 else []
                terms.extend(lu+lp for lu,lp in roots.values());ratio=logsum(terms)
            else:
                for u,(lu,lr) in incoming.items():
                    if u not in roots:roots[u]=[lu,0.]
                    roots[u][1]+=softplus(lr)
                ratio=-n*LN2+logsum([0.,*(lu+logexpm1(growth) for lu,growth in roots.values() if growth>0)])
            out.append(base+ratio)
            if n==1:assert abs(ratio)<1e-9,'FIRST_WORD_MARGINAL'
        return out

    def pair_ratio(self,a,b):
        key=tuple(sorted((a,b)))
        if key not in self.pairs:
            aa,bb=self.incoming(a),self.incoming(b);terms=[]
            for u in sorted(aa.keys()&bb.keys()):
                lu,ra=aa[u];lu2,rb=bb[u];assert abs(lu-lu2)<1e-9
                if ra!=ZERO and rb!=ZERO:terms.append(lu+ra+rb)
            self.pairs[key]=logsum([log(.75),log(.25)+logsum(terms)])
        return self.pairs[key]

    def serial(self,words):
        out=[0.];value=0.
        for i,w in enumerate(words):value+=self.component.word_log(w)+(self.pair_ratio(words[i-1],w) if i else 0.);out.append(value)
        return out


def mixture_prefixes(words,parents,logpriors):
    ss=[p.prefixes(words) for p in parents];cc=[p.serial(words) for p in parents];bb=[[0.] for _ in parents]
    for i,p in enumerate(parents):
        for w in words:bb[i].append(bb[i][-1]+p.component.word_log(w))
    return {model:[logsum(lp+row[k] for lp,row in zip(logpriors,values,strict=True)) for k in range(len(words)+1)] for model,values in [('star',ss),('chain',cc),('profile',bb)]}


def selfcheck():
    from fractions import Fraction as F
    from itertools import product
    words=['a','b','aa','ab','ba','bb'];B=[F(i+1,21) for i in range(6)]
    K=[[F() for _ in words] for _ in words]
    for i,a in enumerate(words):
        for j,b in enumerate(words):
            if len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1:K[i][j]=F(1,len(a))*min(1,B[j]/B[i])
        K[i][i]=1-sum(K[i])
    H=[[(B[j]+K[i][j])/2 for j in range(6)] for i in range(6)];H2=[[sum((H[i][k]*H[k][j] for k in range(6)),F()) for j in range(6)] for i in range(6)]
    assert all(sum(row)==1 for row in K+H+H2)
    assert all(B[i]*K[i][j]==B[j]*K[j][i] for i,j in product(range(6),repeat=2))
    pairchecks=0
    for i,j in product(range(6),repeat=2):
        assert sum((B[u]*H[u][i]*H[u][j] for u in range(6)),F())==B[i]*H2[i][j];pairchecks+=1
    different=False;tails=0
    class Finite:
        alphabet=('a','b')
        def word_log(self,w):return log(float(B[words.index(w)]))
        def stay(self,w):return float(K[words.index(w)][words.index(w)])
        def change(self,w,j,c):return self.word_log(w[:j]+c+w[j+1:])-self.word_log(w)
    # Complete sums through4, full density comparison through3; zero approximations.
    parents=[ParentLaw(Finite(),a) for a in (False,True)]
    for n in range(1,5):
        sums=[F(),F(),F()]
        for ids in product(range(6),repeat=n):
            star=sum((B[u]*__import__('math').prod(H[u][i] for i in ids) for u in range(6)),F());chain=B[ids[0]]*__import__('math').prod(H2[a][b] for a,b in zip(ids,ids[1:]));iid=__import__('math').prod(B[i] for i in ids)
            for k,x in enumerate((star,chain,iid)):sums[k]+=x
            if n==3 and star!=chain:different=True
            if n<=3:
                ws=[words[i] for i in ids];expected=[log(float(star)),log(float(chain))]
                for p in parents:assert max(abs(p.prefixes(ws)[-1]-expected[0]),abs(p.serial(ws)[-1]-expected[1]))<1e-10
            tails+=1
        assert sums==[1,1,1]
    assert different
    mix=mixture_prefixes(['aa','bb','ab'],parents,[log(.3),log(.7)]);assert all(abs(mix[m][1]-parents[0].component.word_log('aa'))<1e-10 for m in mix)
    # Exact distantpair differs while adjacentpair is equal.
    assert any(sum((B[u]*H[u][i]*H[u][j] for u in range(6)),F())!=B[i]*sum((H2[i][k]*H2[k][j] for k in range(6)),F()) for i,j in product(range(6),repeat=2))
    return dict(exact_neighbor_pairs=pairchecks,normalized_complete_tails=tails,stationary_reversible=True,matched_single_word=True,matched_adjacent_pair=True,different_triple_and_distant=True,finite_parent_correction=True,direct_hidden_integral=True,serial_intersection_matrix_equal=True,stable_prefixes=True,profile_integration=True,firstprefix_identity=True)
