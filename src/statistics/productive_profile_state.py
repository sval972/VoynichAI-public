"""Productive latent profile identity on qualified, word-frozen spelling laws.

No project-source I/O. Each component is a complete normalized conditional word
law, allowed to depend on the entire previously observed page prefix.
"""
from math import fsum,log,exp,isfinite
import numpy as np
from src.statistics.factored_word_rows import FactoredPrior


def productive_prior(pooled, selected_texts, audit=False):
    """Class second-order counts with the SAME pooled first-order backoff."""
    selected=FactoredPrior(selected_texts,pooled.alphabet,audit)
    selected.first_rows=pooled.first_rows.copy()
    selected.p=np.zeros_like(pooled.p)
    selected.p[:]=20*selected.first_rows[None,:,:]
    np.add.at(selected.p,(selected.triple_a,selected.triple_b,selected.triple_c),
              selected.triple_counts)
    selected.p/=(20+selected.triple_totals[:,:,None])
    assert np.min(selected.p)>0 and np.max(abs(selected.p.sum(axis=2)-1))<1e-12
    selected.p.flags.writeable=False
    return selected


def lse(values):
    m=max(values)
    assert isfinite(m)
    return m+log(fsum(exp(v-m) for v in values))


class ProfileFilter:
    """Producer: sequential Bayes filtering with full paid word densities."""
    def __init__(self,prior):
        assert len(prior)==2 and all(0<p<1 for p in prior) and abs(fsum(prior)-1)<1e-12
        self.initial=tuple(log(p) for p in prior)
        self.reset()

    def reset(self):self.posterior=list(self.initial)

    def weights(self):return [exp(p) for p in self.posterior]

    def observe(self,component_logs):
        terms=[p+x for p,x in zip(self.posterior,component_logs,strict=True)]
        density=lse(terms)
        self.posterior=[x-density for x in terms]
        return density


class DirectProfileFilter:
    """Auditor: direct cumulative component products, then prefix differences."""
    def __init__(self,prior):
        assert len(prior)==2 and all(0<p<1 for p in prior) and abs(fsum(prior)-1)<1e-12
        self.initial=tuple(log(p) for p in prior)
        self.reset()

    def reset(self):
        self.sums=[[],[]];self.previous=0.

    def totals(self):return [p+fsum(xs) for p,xs in zip(self.initial,self.sums,strict=True)]

    def weights(self):
        totals=self.totals();normalizer=lse(totals)
        return [exp(x-normalizer) for x in totals]

    def observe(self,component_logs):
        for xs,x in zip(self.sums,component_logs,strict=True):xs.append(x)
        current=lse(self.totals());density=current-self.previous;self.previous=current
        return density


class ProfileSchedules:
    """Page container: record resets identity only; component histories live outside."""
    def __init__(self,prior,audit=False):
        kind=DirectProfileFilter if audit else ProfileFilter
        self.states={name:kind(prior) for name in ('WORD_RESET','RECORD','PAGE')}

    def begin_record(self):
        self.states['RECORD'].reset()

    def observe(self,component_logs):
        self.states['WORD_RESET'].reset()
        return [self.states[m].observe(component_logs) for m in ('WORD_RESET','RECORD','PAGE')]
