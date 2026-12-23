"""Word-recall channels sharing the calibrated FRESH vocabulary marginal."""
from functools import lru_cache
from math import fsum, isfinite, log

import numpy as np

from src.statistics.page_edit_support import WordSupportIndex
from src.statistics.two_scale_reuse import Memory, fit_weights, log_mixture


class MutationIndex:
    """Static fitting-stock masks, independent of the current word probabilities."""

    def __init__(self, stock, alphabet, audit=False):
        assert alphabet[-1]==" " and len(set(alphabet))==len(alphabet)
        self.letters=tuple(alphabet[:-1])
        self.index={char:i for i,char in enumerate(self.letters)}
        self.stock=frozenset(stock)
        assert all(word and set(word)<=set(self.letters) for word in stock)
        self.audit=audit
        self.support=None if audit else WordSupportIndex(stock)

    @lru_cache(maxsize=4096)
    def profile(self, word):
        codes=np.array([self.index[char] for char in word],dtype=np.intp)
        known=np.zeros((len(word),len(self.letters)),dtype=bool)
        for position,original in enumerate(word):
            if self.audit:
                for code,char in enumerate(self.letters):
                    if char!=original:
                        known[position,code]=(word[:position]+char+word[position+1:]) in self.stock
            else:
                key=(len(word),position,word[:position],word[position+1:])
                for candidate in self.support.substitution.get(key,()):
                    if candidate!=word:
                        known[position,self.index[candidate[position]]]=True
        codes.flags.writeable=False
        known.flags.writeable=False
        return codes,known


def conditional_fresh_draw(kernel, unknown, stock, rng):
    """Use the established conditional word samplers after a separate class draw."""
    if not unknown:
        assert kernel.group is not None
        weights=np.exp(kernel.known_logs-float(kernel.known_logs.max()))
        return rng.choices(kernel.group["words"],weights=weights,k=1)[0],0,False
    if kernel.group is None:
        return kernel.base_draw(rng),1,False
    for attempt in range(1,129):
        word=kernel.base_draw(rng)
        if word not in stock:
            return word,attempt,False
    return kernel.exclusion_draw(rng),128,True


class ReuseKernel:
    """One frozen word snapshot and complete class-conditioned recall channels."""

    def __init__(self, fresh, memory, index, audit=False, include_substitutions=True):
        self.fresh=fresh
        self.index=index
        self.audit=audit
        self.stock=index.stock
        self.bank=memory.word_counts(fresh.width)
        self.parents=sorted(self.bank)
        self.exact=[{},{}]
        for word,count in self.bank.items():
            self.exact[int(word not in self.stock)][word]=count
        self.exact_totals=[sum(bank.values()) for bank in self.exact]
        self.counts=np.array([self.bank[word] for word in self.parents],dtype=float)
        self.edit_totals=[0.,0.]
        self.position_weights=[None,None]
        if not self.parents or not include_substitutions:
            return
        profiles=[index.profile(word) for word in self.parents]
        self.codes=np.array([item[0] for item in profiles],dtype=np.intp)
        self.known=np.array([item[1] for item in profiles],dtype=bool)
        rows=fresh.rows
        self.replacements=np.zeros((len(self.parents),fresh.width,rows.glyphs))
        if rows.glyphs==1:
            return
        parent_indices=np.arange(len(self.parents))
        for position in range(fresh.width):
            a=rows.a if position==0 else rows.b if position==1 else self.codes[:,position-2]
            b=rows.b if position==0 else self.codes[:,position-1]
            remaining=fresh.width-position
            values=rows.p[a,b,:rows.glyphs]*fresh.harmonics[remaining-1][b,:rows.glyphs]
            values=np.broadcast_to(values,(len(self.parents),rows.glyphs)).copy()
            values[parent_indices,self.codes[:,position]]=0.
            totals=np.array([fsum(row) for row in values]) if audit else values.sum(axis=1)
            assert np.min(totals)>0
            self.replacements[:,position]=values/totals[:,None]
        for unknown in (0,1):
            mask=~self.known if unknown else self.known
            weights=self.replacements*mask*self.counts[:,None,None]
            self.position_weights[unknown]=weights.sum(axis=2)
            self.edit_totals[unknown]=fsum(weights.ravel()) if audit else float(weights.sum())
        assert abs(fsum(self.edit_totals)-sum(self.bank.values())*fresh.width)<1e-8

    def edit_numerator(self, word):
        if not self.parents or self.fresh.rows.glyphs==1:
            return 0.
        target=np.array([self.index.index[char] for char in word],dtype=np.intp)
        if self.audit:
            terms=[]
            for parent_index,parent in enumerate(self.parents):
                different=[i for i,(a,b) in enumerate(zip(parent,word,strict=True)) if a!=b]
                if len(different)==1:
                    position=different[0]
                    terms.append(self.counts[parent_index]*
                                 self.replacements[parent_index,position,target[position]])
            return fsum(terms)
        different=self.codes!=target[None,:]
        selected=np.flatnonzero(different.sum(axis=1)==1)
        if not len(selected):
            return 0.
        positions=np.argmax(different[selected],axis=1)
        return float(np.sum(self.counts[selected]*
            self.replacements[selected,positions,target[positions]]))

    def component_logs(self, word, offset):
        assert len(word)==self.fresh.width
        unknown=int(word not in self.stock)
        _,normalizer=self.fresh.adjusted(offset)
        class_log=(self.fresh.log_unknown+offset if unknown else self.fresh.log_known)-normalizer
        assert isfinite(class_log)
        fresh=self.fresh.log_probability(word,self.stock,offset)
        exact=fresh
        if self.exact_totals[unknown]:
            count=self.exact[unknown].get(word,0)
            exact=class_log+log(count/self.exact_totals[unknown]) if count else -np.inf
        edited=fresh
        if self.edit_totals[unknown]:
            numerator=self.edit_numerator(word)
            edited=class_log+log(numerator/self.edit_totals[unknown]) if numerator else -np.inf
        return np.array([fresh,edited,exact])

    def log_probability(self, word, offset, weights):
        return log_mixture(self.component_logs(word,offset),weights)

    def draw(self, offset, weights, rng):
        probability,_=self.fresh.adjusted(offset)
        unknown=int(rng.random()<probability)
        component=rng.choices(range(3),weights=weights,k=1)[0]
        fallback=(component==2 and not self.exact_totals[unknown]) or (
                  component==1 and not self.edit_totals[unknown])
        if component==0 or fallback:
            word,attempts,complement=conditional_fresh_draw(self.fresh,unknown,self.stock,rng)
            assert int(word not in self.stock)==unknown
            return dict(word=word,channel=component,fallback=fallback,
                        base_attempts=attempts,positive_complement=complement)
        if component==2:
            bank=self.exact[unknown]
            words=sorted(bank)
            word=rng.choices(words,weights=[bank[word] for word in words],k=1)[0]
        else:
            choices=self.position_weights[unknown].ravel()
            chosen=rng.choices(range(len(choices)),weights=choices,k=1)[0]
            parent,position=divmod(chosen,self.fresh.width)
            mask=~self.known[parent,position] if unknown else self.known[parent,position]
            values=self.replacements[parent,position]*mask
            char=rng.choices(range(len(values)),weights=values,k=1)[0]
            donor=self.parents[parent]
            assert donor[position]!=self.index.letters[char]
            word=donor[:position]+self.index.letters[char]+donor[position+1:]
        assert int(word not in self.stock)==unknown and len(word)==self.fresh.width
        return dict(word=word,channel=component,fallback=False,
                    base_attempts=0,positive_complement=False)


def fit_mixtures(cases, components):
    """Reuse the positive12-step MAP estimator with the new channel index meanings."""
    return dict(BASE=fit_weights(cases,components,"ROW"),
                EXACT=fit_weights(cases,components,"WORD"),
                SUBSTITUTION=fit_weights(cases,components,"TWO_SCALE"))
