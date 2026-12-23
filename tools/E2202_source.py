"""A source-local redraw control for the fixed coherent-span process."""
from collections import Counter,defaultdict
from itertools import accumulate
from math import fsum,log2
import numpy as np
from tools import E2200_models as reference

class SourcePlan:
    """Original source barriers and all valid two-sign endpoint occurrences."""
    def __init__(self,pool):
        self.letters=[c for c,_ in pool]
        self.valid=[flag and i+1<len(pool) for i,(_,flag) in enumerate(pool)]
        self.pairs=defaultdict(list)
        for j in range(1,len(pool)):
            if self.valid[j-1]:
                self.pairs[self.letters[j-1],self.letters[j]].append(j)

def filter_local(text,q,pool,onset,persistence,audit=False):
    """Integrate one-sign and longer copy episodes, redrawing after sign two."""
    assert len(text)==len(q) and text and 0<=onset<=1 and 0<=persistence<=1
    if not pool:
        return np.log2(q)
    if audit:
        return filter_counts(text,q,pool,onset,persistence)
    plan=SourcePlan(pool)
    letters=np.array(plan.letters)
    valid=np.array(plan.valid)
    m=len(pool)
    free=1.
    one=np.zeros(m)
    many=np.zeros(m)
    result=[]
    for position,(c,probability) in enumerate(zip(text,q,strict=True)):
        mask=letters==c
        fresh=free*(1-onset)*probability
        onset_copy=free*onset/m*mask
        continued=(one+many)*mask
        mass=fsum(continued)
        following_one=np.zeros(m)
        following_one[1:]=onset_copy[:-1]*valid[:-1]*persistence
        stopped=fresh+fsum(onset_copy*(1-persistence*valid))
        following_many=np.zeros(m)
        if mass:
            assert position>0
            pair=plan.pairs[text[position-1],c]
            assert pair
            live=[j for j in pair if plan.valid[j]]
            following_many[np.array(live,dtype=np.intp)+1]=mass*persistence/len(pair)
            stopped+=mass*(1-persistence*len(live)/len(pair))
        scale=fresh+fsum(onset_copy)+mass
        if scale==0:
            # Later conditionals are unused after a zero-probability prefix.
            return np.array(result+[-np.inf]+[0.]*(len(text)-position-1))
        assert scale>0 and np.isfinite(scale)
        free=stopped/scale
        one=following_one/scale
        many=following_many/scale
        assert abs(free+fsum(one)+fsum(many)-1)<1e-11
        result.append(log2(scale))
    return np.array(result)

def filter_scalar(text,q,pool,onset,persistence):
    """Independent explicit state/path transition sums for the same law."""
    m=len(pool)
    free=1.
    active={}
    result=[]
    for position,(c,probability) in enumerate(zip(text,q,strict=True)):
        next_free=free*(1-onset)*probability
        following=defaultdict(float)
        emitted=[next_free]
        for j,(char,flag) in enumerate(pool):
            if char!=c:
                continue
            mass=free*onset/m
            emitted.append(mass)
            if flag and j+1<m:
                following[1,j+1]+=mass*persistence
                next_free+=mass*(1-persistence)
            else:
                next_free+=mass
        for (age,j),weight in active.items():
            if pool[j][0]!=c:
                continue
            emitted.append(weight)
            assert position>0
            endpoints=[k for k in range(1,m) if pool[k-1][1]
                and pool[k-1][0]==text[position-1] and pool[k][0]==c]
            assert endpoints and age in (1,2)
            for k in endpoints:
                mass=weight/len(endpoints)
                if pool[k][1] and k+1<m:
                    following[2,k+1]+=mass*persistence
                    next_free+=mass*(1-persistence)
                else:
                    next_free+=mass
        scale=fsum(emitted)
        if scale==0:
            return np.array(result+[-np.inf]+[0.]*(len(text)-position-1))
        assert scale>0
        free=next_free/scale
        active={key:value/scale for key,value in following.items()}
        assert abs(free+fsum(active.values())-1)<1e-11
        result.append(log2(scale))
    return np.array(result)

def draw_local(length,pool,law,rows,onset,persistence,rng,audit=False):
    """Draw the normalized local-source law, updating rows after every emission."""
    plan=None if audit else SourcePlan(pool)
    audit_pairs=defaultdict(list)
    if audit:
        for j in range(1,len(pool)):
            if pool[j-1][1]:
                audit_pairs[pool[j-1][0],pool[j][0]].append(j)
    address=None
    age=0
    a=b=law.start
    output=[]
    for _ in range(length):
        if address is None and pool and rng.random()<onset:
            address=rng.randrange(len(pool))
            age=0
        if address is None:
            weights=rows.row(a,b)
            c=rng.choices(range(law.start),cum_weights=tuple(accumulate(weights)),k=1)[0]
            char=law.alphabet[c]
        else:
            char=pool[address][0]
            c=law.index[char]
            age+=1
            if age>=2:
                pair=(output[-1],char)
                endpoints=audit_pairs[pair] if audit else plan.pairs[pair]
                assert endpoints
                address=endpoints[rng.randrange(len(endpoints))]
            valid=pool[address][1] and address+1<len(pool)
            address=address+1 if valid and rng.random()<persistence else None
        output.append(char)
        rows.observe(a,b,c)
        a,b=b,c
    return "".join(output)

def filter_counts(text,q,pool,onset,persistence):
    """Independent collapsed filter using source one-, two- and three-sign counts."""
    if not pool:
        return np.log2(q)
    letters=[c for c,_ in pool]
    valid=[flag and j+1<len(pool) for j,(_,flag) in enumerate(pool)]
    single=Counter(letters)
    following_single=Counter(c for j,c in enumerate(letters) if valid[j])
    pairs=Counter((letters[j-1],letters[j]) for j in range(1,len(pool)) if valid[j-1])
    following_pair=Counter((letters[j-1],letters[j]) for j in range(1,len(pool)) if valid[j-1] and valid[j])
    triples=Counter(tuple(letters[j-2:j+1]) for j in range(2,len(pool)) if valid[j-2] and valid[j-1])
    free,one,many=1.,0.,0.
    result=[]
    for position,(c,probability) in enumerate(zip(text,q,strict=True)):
        fresh=free*(1-onset)*probability
        onset_emit=free*onset*single[c]/len(pool)
        old_emit=0.
        if one:
            previous=text[position-1]
            old_emit+=one*pairs[previous,c]/following_single[previous]
        if many:
            a,b=text[position-2:position]
            old_emit+=many*triples[a,b,c]/following_pair[a,b]
        next_one=free*onset*persistence*following_single[c]/len(pool)
        next_many=0.
        if old_emit:
            pair=text[position-1],c
            assert pairs[pair]
            next_many=old_emit*persistence*following_pair[pair]/pairs[pair]
        scale=fresh+onset_emit+old_emit
        if scale==0:
            return np.array(result+[-np.inf]+[0.]*(len(text)-position-1))
        free=fsum((fresh,onset_emit-next_one,old_emit-next_many))/scale
        one,many=next_one/scale,next_many/scale
        assert abs(free+one+many-1)<1e-11
        result.append(log2(scale))
    return np.array(result)
