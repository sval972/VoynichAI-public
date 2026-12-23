"""Small exact joint-key/parse objective; finite-deck likelihood is not modeled."""
from fractions import Fraction as F
from itertools import combinations
from src.statistics.trigram_channel_graph import TrigramChannelGraph

class JointChannelKey:
    def __init__(self,book,start,transition,rate,streams,trigrams=None):
        base=TrigramChannelGraph(book,start,transition,rate,trigrams)
        if not isinstance(streams,(tuple,list)) or not streams:raise ValueError('one or more literal message token lists')
        for tokens in streams:base.edges(tokens)
        self.book={g:list(v) for g,v in base.reader.book.items()};self.alphabet=base.alphabet
        self.start=dict(base.start);self.transition=dict(base.transition);self.trigrams=None if base.trigrams is None else dict(base.trigrams)
        self.rate=base.rate;self.streams=[list(t) for t in streams];self._cache={}

    def key(self,key):
        if not isinstance(key,(tuple,list)) or any(type(v)is not int for v in key) or sorted(key)!=list(range(len(self.alphabet))):
            raise ValueError('complete literal-index permutation')
        return tuple(key)

    def evaluate(self,key):
        key=self.key(key)
        if key not in self._cache:
            rename={a:self.alphabet[key[i]] for i,a in enumerate(self.alphabet)}
            book={g:[''.join(rename[a] for a in p) for p in values] for g,values in self.book.items()}
            graph=TrigramChannelGraph(book,self.start,self.transition,self.rate,self.trigrams)
            records=[graph.parse(tokens) for tokens in self.streams];mass=F(1);best=F(1);paths=1
            for r in records:mass*=r['total_weight'];best*=r['best_path_weight'] if r['paths'] else F(0);paths*=r['paths']
            self._cache[key]=dict(key=list(key),records=records,total_mass=mass,best_path_product=best,joint_paths=paths)
        return self._cache[key]

    def score(self,key,objective):
        if objective not in ('total_mass','best_path_product'):raise ValueError('explicit registered objective')
        return self.evaluate(key)[objective]

    def search(self,initial,objective,cap=20):
        key=list(self.key(initial))
        if type(cap)is not int or cap<0:raise ValueError('literal nonnegative cap')
        score=self.score(key,objective);trajectory=[dict(key=list(key),score=score,pair=None,ratio=None if not score else F(1))];proposals=0
        for _ in range(cap):
            best=score;pair=None;chosen=None
            for a,b in combinations(range(len(key)),2):
                new=list(key);new[a],new[b]=new[b],new[a];s=self.score(new,objective);proposals+=1
                if s>best:best=s;pair=[a,b];chosen=new
            if chosen is None:return dict(key=key,score=score,trajectory=trajectory,converged=True,proposals=proposals,objective=objective)
            ratio=best/score if score else None;key=chosen;score=best;trajectory.append(dict(key=list(key),score=score,pair=pair,ratio=ratio))
        converged=True
        for a,b in combinations(range(len(key)),2):
            new=list(key);new[a],new[b]=new[b],new[a]
            if self.score(new,objective)>score:converged=False
        return dict(key=key,score=score,trajectory=trajectory,converged=converged,proposals=proposals,objective=objective)
