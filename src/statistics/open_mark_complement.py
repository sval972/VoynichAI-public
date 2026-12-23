"""Exact mixture decomposition for full spellings outside a finite blacklist."""
from collections import defaultdict
from math import fsum,isclose
from src.statistics.leaf_word_generation import SHAPE


def build_tree(base,s,blocked):
    n,a,z=s
    if n<=2:return (0.,None) if blocked else (1.,None)
    root={}
    for w in blocked:
        node=root
        for c in w[1:-1]:node=node.setdefault(c,{})
    def prepare(trie,prev,k):
        if not k:return 0.,None
        probs=[];nodes=[]
        for c in base.alphabet:
            mass,child=prepare(trie[c],c,k-1) if c in trie else (1.,None)
            probs.append(base.trans_p[prev][c]*mass)
            nodes.append(child)
        return fsum(probs),(tuple(probs),tuple(nodes))
    return prepare(root,a,n-2) if blocked else (1.,None)


def tree_word(base,s,node,rng):
    n,a,z=s
    if n<=2:return a if n==1 else a+z
    output=[a]
    for _ in range(n-2):
        weights=base.trans_weights[output[-1]] if node is None else node[0]
        i=rng.choices(range(len(base.alphabet)),weights)[0]
        output.append(base.alphabet[i])
        if node is not None:node=node[1][i]
    return "".join(output)+z


class Outside:
    """Mass and sampler for all spellings outside both stocks plus optional exclusions."""
    def __init__(self,base,donor,lam,extra=()):
        self.base=base
        self.forbidden=set(base.counts)|set(donor.counts)|set(extra)
        groups=defaultdict(set)
        for w in self.forbidden:groups[SHAPE(w)].add(w)
        self.keys=[];self.weights=[];self.trees={}
        self.length_entries={}
        self.cut=max(s[0] for s in groups)
        n0=base.n;shapes=len(base.words_per_shape);lengths=len(base.lengths)
        open_weight=(1-lam)*shapes/(n0+shapes)
        def length_prob(n):
            return (base.lengths[n]+lengths*2.**(-n))/(n0+lengths)
        def add(key,mass):
            if mass:
                self.keys.append(key)
                self.weights.append(mass)
        blocked_ends=defaultdict(set)
        for s,forbidden in sorted(groups.items()):
            n,a,z=s
            blocked_ends[n,a].add(z)
            nb=len(base.by_shape.get(s,()))
            nd=len(donor.by_shape.get(s,()))
            types=base.words_per_shape.get(s,0)
            qs=(1-lam)*(nb+shapes*length_prob(n)*base.first_p[a]*(base.last_p[z] if n>1 else 1))/(n0+shapes)+lam*nd/donor.n
            within_open=(types/(nb+types) if nb else 1.)*(1-lam*nd/(nd+4))
            available,tree=build_tree(base,s,forbidden)
            if available:
                self.trees[s]=tree
                add(("known_shape",s),qs*within_open*available)
        for n in range(1,self.cut+1):
            initials=[];weights=[];lasts={}
            for a in base.alphabet:
                excluded=blocked_ends[n,a]
                allowed=[z for z in base.alphabet if z not in excluded] if n>1 else ([a] if a not in excluded else [])
                if not allowed:continue
                endings=[base.last_p[z] for z in allowed] if n>1 else [1.]
                initials.append(a);weights.append(base.first_p[a]*fsum(endings))
                lasts[a]=(allowed,endings)
            if weights:
                self.length_entries[n]=(initials,weights,lasts)
                add(("other_shape",n),open_weight*length_prob(n)*fsum(weights))
        add(("longer",None),open_weight*lengths/(n0+lengths)*2.**(-self.cut))
        self.mass=fsum(self.weights)
        assert self.mass>0

    def draw(self,rng):
        kind,key=rng.choices(self.keys,self.weights)[0]
        if kind=="known_shape":
            word=tree_word(self.base,key,self.trees[key],rng)
        elif kind=="other_shape":
            initials,weights,lasts=self.length_entries[key]
            a=rng.choices(initials,weights)[0]
            allowed,weights=lasts[a]
            z=rng.choices(allowed,weights)[0]
            word=tree_word(self.base,(key,a,z),None,rng)
        else:
            n=self.cut+1
            while rng.random()<.5:n+=1
            a=rng.choices(self.base.alphabet,self.base.first_weights)[0]
            z=rng.choices(self.base.alphabet,self.base.last_weights)[0] if n>1 else a
            word=tree_word(self.base,(n,a,z),None,rng)
        assert word not in self.forbidden
        return word


class ConditionalMarks:
    def __init__(self,base,donor,lam,prob):
        self.base=base;self.donor=donor;self.lam=lam
        self.outside=Outside(base,donor,lam)
        self.empirical={w:prob(base,donor,w) for w in sorted(self.outside.forbidden)}
        assert isclose(fsum(self.empirical.values())+self.outside.mass,1.,abs_tol=1e-10)

    def draw(self,seen,rng):
        allowed=[w for w in self.empirical if w not in seen]
        weights=[self.empirical[w] for w in allowed]
        choices=[*allowed,None]
        for _ in range(16):
            w=rng.choices(choices,[*weights,self.outside.mass])[0]
            if w is not None:return w
            w=self.outside.draw(rng)
            if w not in seen:return w
        # Include the newly introduced out-of-stock word types explicitly.
        open_rest=Outside(self.base,self.donor,self.lam,seen)
        w=rng.choices(choices,[*weights,open_rest.mass])[0]
        return open_rest.draw(rng) if w is None else w
