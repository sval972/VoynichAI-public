"""Proper finite vocabulary inversion; target text/length is not an input.

Word prior and writing channel are supplied learned controls, not unknown keys.
Signature pruning is necessary-only; all positive whole-text masses are summed.
"""
from collections import defaultdict
from fractions import Fraction as F


class ClosedVocabularyChannelDecoder:
    def __init__(self, channel, word_counts):
        if not word_counts or any(not isinstance(w,str) or not w or not isinstance(n,int) or n<=0 for w,n in word_counts.items()):
            raise ValueError('nonempty words with positive integer counts required')
        self.words=tuple(sorted(word_counts));self.counts=dict(word_counts)
        total=sum(word_counts.values())+F(len(word_counts),2)
        self.priors={'FREQUENCY':{w:(word_counts[w]+F(1,2))/total for w in self.words},'UNIFORM':{w:F(1,len(self.words)) for w in self.words}}
        self.actions={};self.signatures={};self.index=defaultdict(set);self.output_alphabet=set();self.likelihood_cache={}
        for word in self.words:
            actions=tuple(channel.choices(word,i) for i in range(len(word)));self.actions[word]=actions
            lengths=[set() for _ in range(len(word)+1)];last=[set() for _ in range(len(word)+1)];lengths[-1]={0}
            for i in range(len(word)-1,-1,-1):
                for e,p in actions[i]:
                    if not p:continue
                    dest=i+len(e[1]);lengths[i].update(len(e[2])+n for n in lengths[dest]);self.output_alphabet.update(e[2])
                    last[i].update({e[2][-1]} if dest==len(word) else last[dest])
            first={e[2][0] for e,p in actions[0] if p}
            signature=dict(first=tuple(sorted(first)),last=tuple(sorted(last[0])),lengths=tuple(sorted(lengths[0])))
            self.signatures[word]=signature
            # Cartesian product is a safe superset; correlations are not assumed.
            for a in signature['first']:
                for b in signature['last']:
                    for n in signature['lengths']:self.index[(a,b,n)].add(word)

    def candidate_words(self, observed):
        return tuple(sorted(self.index.get((observed[0],observed[-1],len(observed)),()))) if observed else ()

    def word_likelihood(self, observed, word):
        if word not in self.actions:return F()
        cells=[defaultdict(F) for _ in range(len(word)+1)];cells[0][0]=F(1)
        for i,actions in enumerate(self.actions[word]):
            for j,mass in cells[i].items():
                for e,p in actions:
                    if observed.startswith(e[2],j):cells[i+len(e[1])][j+len(e[2])]+=mass*p
        return cells[-1].get(len(observed),F())

    def likelihoods(self, observed):
        if observed not in self.likelihood_cache:
            candidates=self.candidate_words(observed);positive={}
            for word in candidates:
                p=self.word_likelihood(observed,word)
                if p:positive[word]=p
            self.likelihood_cache[observed]=(len(candidates),positive)
        return self.likelihood_cache[observed]

    def analyze(self, observed, prior='FREQUENCY'):
        if not isinstance(observed,str):raise ValueError('string observation required')
        if prior not in self.priors:raise ValueError('unknown prior')
        attempted,likelihoods=self.likelihoods(observed)
        masses={w:self.priors[prior][w]*p for w,p in likelihoods.items()};z=sum(masses.values(),F())
        mode=min(masses,key=lambda w:(-masses[w],w)) if masses else None
        lengths=defaultdict(F)
        for w,p in masses.items():lengths[len(w)]+=p
        return dict(prior=prior,vocabulary_size=len(self.words),signature_candidates=attempted,positive_canonical_words=len(masses),evidence=z,supported=bool(z),mode=mode,max_word_posterior=masses[mode]/z if mode is not None else None,length_posterior={n:p/z for n,p in sorted(lengths.items())} if z else {},candidates=[dict(canonical=w,channel_probability=likelihoods[w],source_prior=self.priors[prior][w],joint_mass=p,posterior=p/z) for w,p in sorted(masses.items())])
