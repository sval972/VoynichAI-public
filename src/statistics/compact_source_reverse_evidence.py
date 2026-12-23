"""Prospective exact compact source storage; E297 inference unchanged."""
from fractions import Fraction as F
from itertools import product
from src.statistics.shared_growth_reverse_evidence import SharedGrowthReverseEvidence
from src.statistics.reverse_open_spelling_evidence import ReversedSpellingAutomaton
from src.statistics.immutable_source_rows import freeze_source_rows

class CompactSourceReverseEvidence(SharedGrowthReverseEvidence):
    def __init__(self, source, units, bound, rules=(), weights=None,
                 background=F(1,1000), max_states=1000000, max_growth_states=1000000):
        self.source = source
        self.alphabet = tuple(source.alphabet)
        self.units = tuple(units)
        self.rules = tuple(tuple(rule) for rule in rules)
        if getattr(source,'order',None) != 2:
            raise ValueError('a stopped order-two source is required')
        if not self.alphabet or len(set(self.alphabet)) != len(self.alphabet) or any(not isinstance(c,str) or len(c)!=1 for c in self.alphabet):
            raise ValueError('a nonempty unique Unicode code-point alphabet is required')
        if not isinstance(bound,int) or isinstance(bound,bool) or bound<1:
            raise ValueError('positive integer consumption bound required')
        if len(set(self.units)) != len(self.units) or any(not isinstance(u,str) or not u for u in self.units):
            raise ValueError('unique nonempty emitted units required')
        if len(set(self.rules)) != len(self.rules) or any(len(r)!=2 or not isinstance(r[0],str) or not r[0] or len(r[0])>bound or any(c not in self.alphabet for c in r[0]) or r[1] not in self.units for r in self.rules):
            raise ValueError('unique bounded source-spelling/emitted-unit rules required')
        self.bound = bound
        if weights is None:
            weights = [F(1)]*len(self.rules)
        if len(weights)!=len(self.rules) or any(not isinstance(x,(F,int)) or isinstance(x,bool) or x<=0 for x in weights):
            raise ValueError('positive exact rational rule weights required')
        if not isinstance(background,(F,int)) or isinstance(background,bool) or background<=0:
            raise ValueError('positive exact rational background weight required')
        self.weights = tuple(F(x) for x in weights); self.background = F(background)
        if any(not isinstance(n,int) or isinstance(n,bool) or n<1 for n in (max_states,max_growth_states)):
            raise ValueError('positive integer resource caps required')
        self.max_states = max_states; self.max_growth_states = max_growth_states
        contexts = [(None,None)] + [(None,c) for c in self.alphabet] + list(product(self.alphabet,repeat=2))
        self.probabilities = freeze_source_rows(source,contexts,(*self.alphabet,None))
        self.EOS_lower_bound = min(self.probabilities[context,None] for context in contexts)
        self.automaton = ReversedSpellingAutomaton([s for s,u in self.rules])
