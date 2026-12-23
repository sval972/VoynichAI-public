"""Proper Unicode EOS source composed with a supplied normalized writing channel.

All finite inverse action preimages are retained; no target length/vocabulary
membership is supplied. A resource cap raises, never masquerades as zero support.
"""
from collections import Counter,defaultdict
from fractions import Fraction as F


class InverseResourceLimit(RuntimeError):
    pass


class UnicodeEOSWordSource:
    def __init__(self,word_counts,order=2,alpha=F(1,10)):
        if order not in (1,2) or F(alpha)<=0:raise ValueError('order 1/2 and positive smoothing required')
        if not word_counts or any(not isinstance(w,str) or not w or not isinstance(n,int) or n<=0 for w,n in word_counts.items()):raise ValueError('nonempty words with positive counts required')
        self.order=order;self.alpha=F(alpha);self.alphabet=tuple(sorted(set(''.join(word_counts))));self.alphabet_set=set(self.alphabet);self.counts=defaultdict(Counter);self.total=0
        # None denotes BOS in a context, and EOS as the next token. No text
        # codepoint is reserved or silently reinterpreted as a sentinel.
        for word,n in word_counts.items():
            context=(None,)*order
            for c in (*word,None):self.counts[context][c]+=n;self.total+=n;context=(*context[1:],c)

    def next_probability(self,context,c):
        if len(context)!=self.order or (c is not None and c not in self.alphabet_set):return F()
        row=self.counts.get(tuple(context),{});return (row.get(c,0)+self.alpha)/(sum(row.values())+self.alpha*(len(self.alphabet)+1))

    def prefix_probability(self,word):
        context=(None,)*self.order;mass=F(1)
        for c in word:
            if c not in self.alphabet_set:return F()
            mass*=self.next_probability(context,c);context=(*context[1:],c)
        return mass

    def probability(self,word):
        if any(c not in self.alphabet_set for c in word):return F()
        context=((None,)*self.order+tuple(word))[-self.order:]
        return self.prefix_probability(word)*self.next_probability(context,None)

    def EOS_lower_bound(self):return self.alpha/(self.total+self.alpha*(len(self.alphabet)+1))

    def model_counts(self):
        orderkey=lambda k:tuple('' if c is None else c for c in k)
        return dict(order=self.order,alpha=self.alpha,alphabet=self.alphabet,total_training_events=self.total,EOS_lower_bound=self.EOS_lower_bound(),contexts=[dict(context=context,counts=[dict(token=c,count=n) for c,n in sorted(row.items(),key=lambda item:'' if item[0] is None else item[0])]) for context,row in sorted(self.counts.items(),key=lambda item:orderkey(item[0]))])


class OpenVocabularyChannelDecoder:
    def __init__(self,channel,word_counts,max_candidates=100000,max_prefix_states=150000):
        if not isinstance(max_candidates,int) or not isinstance(max_prefix_states,int) or min(max_candidates,max_prefix_states)<1:raise ValueError('positive integer resource caps required')
        self.channel=channel;self.source=UnicodeEOSWordSource(word_counts);self.word_counts=dict(word_counts)
        denom=F(sum(word_counts.values()))+F(len(word_counts),2)
        self.lexical_prior={w:(n+F(1,2))/denom for w,n in word_counts.items()};self.max_candidates=max_candidates;self.max_prefix_states=max_prefix_states
        self.inverse_by_initial=defaultdict(list)
        for event in channel.markers:
            if all(c in self.source.alphabet_set for c in event[1]):self.inverse_by_initial[event[2][0]].append(event)
        self.maximum_expansion=max([1]+[len(e[1]) for e in channel.markers]);self.cache={}

    def canonical_preimages(self,observed):
        if not isinstance(observed,str):raise ValueError('string observation required')
        cells=[set() for _ in range(len(observed)+1)];cells[0]={''};total=1
        for i in range(len(observed)):
            options=[]
            if observed[i] in self.source.alphabet_set:options.append((1,observed[i]))
            for event in self.inverse_by_initial.get(observed[i],()):
                if observed.startswith(event[2],i):options.append((len(event[2]),event[1]))
            for consumed,expanded in options:
                j=i+consumed;before=len(cells[j]);cells[j].update(prefix+expanded for prefix in cells[i]);total+=len(cells[j])-before
                if total>self.max_prefix_states or len(cells[-1])>self.max_candidates:raise InverseResourceLimit(f'preimage cap: {total} prefix states, {len(cells[-1])} complete candidates')
        return tuple(sorted(cells[-1])),total

    def source_probability(self,word,prior):
        p=self.source.probability(word)
        if prior=='OPEN_M2':return p
        if prior=='LEX90_M2_10':return F(9,10)*self.lexical_prior.get(word,F())+F(1,10)*p
        raise ValueError('unknown proper source prior')

    def likelihoods(self,observed):
        if observed not in self.cache:
            words,prefixes=self.canonical_preimages(observed);likelihoods={w:self.channel.probability(observed,w) for w in words};assert all(p>0 for p in likelihoods.values())
            assert all(len(w)<=self.maximum_expansion*len(observed) for w in words)
            self.cache[observed]=(prefixes,likelihoods)
        return self.cache[observed]

    def analyze(self,observed,prior='OPEN_M2'):
        if prior not in ('OPEN_M2','LEX90_M2_10'):raise ValueError('unknown proper source prior')
        prefixes,likelihoods=self.likelihoods(observed);priors={w:self.source_probability(w,prior) for w in likelihoods};masses={w:p*priors[w] for w,p in likelihoods.items()};z=sum(masses.values(),F())
        mode=min(masses,key=lambda w:(-masses[w],w)) if masses else None;lengths=defaultdict(F)
        for w,p in masses.items():lengths[len(w)]+=p
        return dict(prior=prior,enumerated_prefix_states=prefixes,positive_canonical_words=len(masses),evidence=z,supported=bool(z),mode=mode,max_word_posterior=masses[mode]/z if mode is not None else None,length_posterior={n:p/z for n,p in sorted(lengths.items())} if z else {},candidates=[dict(canonical=w,channel_probability=likelihoods[w],source_prior=priors[w],joint_mass=p,posterior=p/z) for w,p in sorted(masses.items())])
