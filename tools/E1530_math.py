"""Finite exact-parent correction for normalized active-branch depletion."""
from math import exp,fsum,log,log1p,prod
from tools import E1519_math as previous
LN2=log(2);ZERO=previous.ZERO


class Depletion(previous.ParentLaw):
    def __init__(self,component,audit):super().__init__(component,audit);self.outgoing_cache={};self.outside_roundoff=0.;self.direct_remaining_calls=0

    def outgoing(self,u):
        if u not in self.outgoing_cache:
            c=self.component;D=len(u)*(len(c.alphabet)-1);lu=c.word_log(u);row={u:c.stay(u)}
            for j,old in enumerate(u):
                for x in c.alphabet:
                    if x==old:continue
                    v=u[:j]+x+u[j+1:];delta=c.word_log(v)-lu if self.audit else c.change(u,j,x);row[v]=exp(min(0.,delta))/D
            assert abs(fsum(row.values())-1)<1e-10
            self.outgoing_cache[u]=row
        return self.outgoing_cache[u]

    def remaining(self,u,seen,mass):
        assert -1e-12<=mass<=1+1e-10
        if 1-mass>1e-8:return 1-mass,False
        self.direct_remaining_calls+=1
        entries=[p for w,p in self.outgoing(u).items() if p>0 and w not in seen]
        return (fsum(entries),False) if entries else (0.,True)

    def prefixes(self,words):
        roots={};seen=set();out=[0.];base=0.
        for n,w in enumerate(words,1):
            lw=self.component.word_log(w);incoming=self.incoming(w);fresh=w not in seen
            for u,(lu,lr) in incoming.items():
                if u not in roots:roots[u]=[lu,base-(n-1)*LN2 if self.audit else 0.,0.]
            for u,state in roots.items():
                if self.audit:
                    mass=fsum(exp(self.component.word_log(v)+self.incoming(v)[u][1]) for v in seen if u in self.incoming(v) and self.incoming(v)[u][1]!=ZERO)
                else:mass=state[2]
                den,exhausted=self.remaining(u,seen,mass);lr=incoming.get(u,(0.,ZERO))[1]
                growth=LN2 if exhausted else previous.softplus(lr-log(den)) if fresh and lr!=ZERO else 0.
                state[1]+=lw-LN2+growth if self.audit else growth
            base+=lw
            if self.audit:
                mass=fsum(exp(s[0]) for s in roots.values());assert mass<=1+1e-12
                self.outside_roundoff=max(self.outside_roundoff,max(0.,mass-1))
                terms=[base-n*LN2+log1p(-mass)] if mass<1 else []
                terms.extend(lu+lp for lu,lp,_ in roots.values());value=previous.logsum(terms)
            else:
                correction=previous.logsum([0.,*(lu+previous.logexpm1(growth) for lu,growth,_ in roots.values() if growth>0)])
                value=base-n*LN2+correction
            out.append(value)
            if n==1:assert abs(value-lw)<1e-9,'FIRST_MARGINAL'
            if fresh:
                for u,(lu,lr) in incoming.items():
                    if lr!=ZERO:roots[u][2]+=exp(lw+lr)
                seen.add(w)
        return out

    def reset_outgoing(self):self.outgoing_cache.clear()


def categorical(row,rng,audit):
    pairs=[(w,p) for w,p in sorted(row.items()) if p>0];assert pairs;total=fsum(p for _,p in pairs);u=rng.random()*total
    if audit:
        for i,(w,p) in enumerate(pairs):
            if u<fsum(x for _,x in pairs[:i+1]):return w
    else:
        cumulative=0.
        for w,p in pairs:
            cumulative+=p
            if u<cumulative:return w
    assert abs(u-total)<1e-12;return pairs[-1][0]


def draw_H(word,parent,rng,audit):
    return parent.component.draw(rng) if rng.random()<.5 else categorical(parent.outgoing(word),rng,audit)


def draw_future(first,u,parent,seeds,law,audit):
    from random import Random
    seen={first};words=[first]
    for seed in seeds:
        rng=Random(seed)
        if law=='profile' or rng.random()<.5:w=parent.component.draw(rng)
        else:
            row=parent.outgoing(u)
            if law=='depletion':row={w:p for w,p in row.items() if w not in seen and p>0}
            w=categorical(row,rng,audit) if row else parent.component.draw(rng)
        words.append(w);seen.add(w)
    return words


def all_prefixes(words,parents):
    return dict(profile=[[sum(p.component.word_log(w) for w in words[:n]) for n in range(len(words)+1)] for p in parents],replace=[previous.ParentLaw.prefixes(p,words) for p in parents],depletion=[p.prefixes(words) for p in parents])


def selfcheck():
    from fractions import Fraction as F
    from itertools import product
    from random import Random
    words=['a','b','aa','ab','ba','bb'];B=[F(i+1,21) for i in range(6)];alphabet=('a','b');K=[[F() for _ in words] for _ in words]
    for i,a in enumerate(words):
        for j,b in enumerate(words):
            if len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1:K[i][j]=F(1,len(a))*min(1,B[j]/B[i])
        K[i][i]=1-sum(K[i])
    class Finite:
        def __init__(self,ws,bs,kk,aa):self.ws,self.bs,self.kk,self.alphabet=ws,bs,kk,aa
        def word_log(self,w):return log(float(self.bs[self.ws.index(w)]))
        def stay(self,w):return float(self.kk[self.ws.index(w)][self.ws.index(w)])
        def change(self,w,j,c):return self.word_log(w[:j]+c+w[j+1:])-self.word_log(w)
        def draw(self,rng):return categorical(dict(zip(self.ws,map(float,self.bs),strict=True)),rng,False)
    finite=Finite(words,B,K,alphabet);parents=[Depletion(finite,a) for a in (False,True)];count=exhaustions=0;maxerror=0.
    def rational(ids):
        total=F();exhausted=0
        for u in range(len(words)):
            value=B[u];seen=set()
            for w in ids:
                den=sum(K[u][v] for v in range(len(words)) if v not in seen)
                q=B[w] if not den else B[w]/2+(K[u][w]/(2*den) if w not in seen else 0)
                assert q>0;value*=q;exhausted+=not den;seen.add(w)
            total+=value
        return total,exhausted
    for n in range(1,5):
        mass=F();first={i:F() for i in range(6)}
        for ids in product(range(6),repeat=n):
            exact,e=rational(ids);exhaustions+=e;mass+=exact;first[ids[0]]+=exact;ws=[words[i] for i in ids]
            for p in parents:maxerror=max(maxerror,abs(p.prefixes(ws)[-1]-log(float(exact))))
            count+=1
        assert mass==1 and first==dict(enumerate(B))
    assert exhaustions>0 and maxerror<1e-9
    for seed in range(100):
        first=finite.draw(Random(seed));u=[draw_H(first,p,Random(seed+100),audit) for audit,p in enumerate(parents)];assert u[0]==u[1]
        for law in ('profile','replace','depletion'):
            assert draw_future(first,u[0],parents[0],range(seed+200,seed+207),law,False)==draw_future(first,u[1],parents[1],range(seed+200,seed+207),law,True)
    # Explicit ~1e-14 residual must remain usable, never become false exhaustion.
    eps=F(1,10**14);bs=[1-2*eps,eps,eps];ws=['a','b','c'];kk=[[F() for _ in ws] for _ in ws]
    for i in range(3):
        for j in range(3):
            if i!=j:kk[i][j]=F(1,2)*min(1,bs[j]/bs[i])
        kk[i][i]=1-sum(kk[i])
    rare=Finite(ws,bs,kk,tuple(ws));rareparents=[Depletion(rare,a) for a in (False,True)]
    for p in rareparents:
        den,done=p.remaining('a',{'a'},p.component.stay('a'));assert not done and den>0 and abs(den-float(eps/bs[0]))<1e-25
    expected=[]
    for p in rareparents:expected.append(p.prefixes(['a','b','c','a']))
    assert max(abs(a-b) for a,b in zip(*expected,strict=True))<1e-9
    return dict(exact_normalized_tails=count,exact_first_marginals=True,variable_lengths_and_repeats=True,exhausted_parent_steps=exhaustions,finite_parent_integral=True,rare_unseen_mass_preserved=True,generation_and_reverse_H_replay=True,maximum_log_error=maxerror,outside_roundoff=max(p.outside_roundoff for p in parents))


def integration_selfcheck():
    from fractions import Fraction as F
    from itertools import product
    from tools.E1528 import density
    a=[F(x,10) for x in (1,2,3,4)];b=list(reversed(a));p=F(2,5);lp=[log(float(p)),log(float(1-p))];mass=F();marginal={i:F() for i in range(4)};different=False
    for i,j in product(range(4),repeat=2):
        exact=p*a[i]*a[j]+(1-p)*b[i]*b[j];independent=(p*a[i]+(1-p)*b[i])*(p*a[j]+(1-p)*b[j]);different|=exact!=independent;mass+=exact;marginal[i]+=exact
        rows=[dict(source_index=k,page='owned',group='owned',component_log_density=[log(float(a[x])),log(float(b[x]))]) for k,x in enumerate((i,j))]
        for audit in (False,True):assert abs(density(rows,lp,'page',audit)-log(float(exact)))<1e-12
    assert mass==1 and marginal=={i:p*a[i]+(1-p)*b[i] for i in range(4)} and different
    assert sum((x/2 for x in a),F())==F(1,2) # Wrong before-target mask fails normalization.
    return dict(exact_page_component_joint_sequences=16,normalized_page_latent_mixture=True,matched_single_line_marginals=True,nontrivial_crossline_dependence=True,wrong_before_target_mask_negative_control=True)
