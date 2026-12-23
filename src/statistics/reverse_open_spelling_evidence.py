"""Prospective exact evidence for an open order-two source and writing rules.

UNQUALIFIED until a separately registered exhaustive comparison passes.
This sums original words and labelled paths. It deliberately returns no word mode.
"""
from collections import deque, defaultdict
from fractions import Fraction as F
from itertools import product


class ReverseEvidenceResourceLimit(RuntimeError):
    """A computation stopped before complete evidence; never zero support."""


class ReversedSpellingAutomaton:
    def __init__(self, spellings):
        self.children = [{}]
        self.failure = [0]
        self.outputs = [set()]
        for index, spelling in enumerate(spellings):
            node = 0
            for char in reversed(spelling):
                if char not in self.children[node]:
                    self.children[node][char] = len(self.children)
                    self.children.append({}); self.failure.append(0); self.outputs.append(set())
                node = self.children[node][char]
            self.outputs[node].add(index)
        queue = deque(self.children[0].values())
        while queue:
            parent = queue.popleft()
            for char, child in self.children[parent].items():
                queue.append(child)
                fallback = self.failure[parent]
                while fallback and char not in self.children[fallback]:
                    fallback = self.failure[fallback]
                self.failure[child] = self.children[fallback].get(char, 0)
                self.outputs[child].update(self.outputs[self.failure[child]])
        self.outputs = tuple(tuple(sorted(values)) for values in self.outputs)
        self.transitions = {}

    def transition(self, node, char):
        key = node, char
        if key not in self.transitions:
            fallback = node
            while fallback and char not in self.children[fallback]:
                fallback = self.failure[fallback]
            self.transitions[key] = self.children[fallback].get(char, 0)
        return self.transitions[key]


class _Moment:
    """Unnormalized joint mass plus first-moment numerators."""
    def __init__(self, mass=F(), rules=(), background=(), contexts=None, literal=F()):
        self.mass = mass
        self.rules = tuple(rules)
        self.background = tuple(background)
        self.contexts = {} if contexts is None else dict(contexts)
        self.literal = literal

    def scaled(self, factor):
        return _Moment(self.mass*factor, tuple(n*factor for n in self.rules),
                       tuple(n*factor for n in self.background),
                       {key: n*factor for key,n in self.contexts.items()}, self.literal*factor)

    def add(self, other):
        self.mass += other.mass
        self.rules = tuple(a+b for a,b in zip(self.rules,other.rules))
        self.background = tuple(a+b for a,b in zip(self.background,other.background))
        self.literal += other.literal
        for key,n in other.contexts.items():
            self.contexts[key] = self.contexts.get(key,F()) + n

    def action(self, factor, context, rule=None, background=None, literal=False):
        value = self.scaled(factor)
        value.contexts[context] = value.contexts.get(context,F()) + value.mass
        if rule is not None:
            chosen = list(value.rules); chosen[rule] += value.mass; value.rules = tuple(chosen)
        if background is not None:
            chosen = list(value.background); chosen[background] += value.mass; value.background = tuple(chosen)
        if literal:
            value.literal += value.mass
        return value


class ReverseOpenSpellingEvidence:
    """Exact finite observation evidence under a supplied proper infinite source."""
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
        self.probabilities = {}
        for context in contexts:
            row = {c:source.next_probability(context,c) for c in (*self.alphabet,None)}
            if any(not isinstance(p,(F,int)) or isinstance(p,bool) or p<=0 for p in row.values()) or sum(row.values(),F())!=1:
                raise ValueError('source transitions must be positive exact rationals summing to one')
            for c,p in row.items():
                self.probabilities[context,c] = F(p)
        self.EOS_lower_bound = min(self.probabilities[context,None] for context in contexts)
        self.automaton = ReversedSpellingAutomaton([s for s,u in self.rules])

    def _prepend(self, state, char):
        node, head = state
        if not head:
            factor = F(1)
        elif len(head)==1:
            factor = self.probabilities[(char,head[0]),None]
        else:
            factor = self.probabilities[(char,head[0]),head[1]]
        return (self.automaton.transition(node,char),(char,*head[:1])),factor

    def _boundary(self, head):
        if not head:
            return self.probabilities[(None,None),None]
        first = self.probabilities[(None,None),head[0]]
        if len(head)==1:
            return first*self.probabilities[(None,head[0]),None]
        return first*self.probabilities[(None,head[0]),head[1]]

    def _empty(self):
        return _Moment(F(),(F(),)*len(self.rules),(F(),)*(len(self.units)*self.bound))

    def analyze(self, observed, moments=True):
        if not isinstance(observed,str) or not isinstance(moments,bool):
            raise ValueError('string observation and boolean moment option required')
        cells = [dict() for _ in range(len(observed)+1)]
        cells[0][0,0,()] = self._empty() if moments else F(1)
        if moments:
            cells[0][0,0,()].mass = F(1)
        states = 1; growth_states = 0
        length_mass = defaultdict(F)
        total = self._empty() if moments else F()
        for j,cell in enumerate(cells):
            if j==len(observed):
                for (length,node,head),value in cell.items():
                    factor = self._boundary(head)
                    mass = value.mass if moments else value
                    length_mass[length] += mass*factor
                    if moments:
                        total.add(value.scaled(factor))
                    else:
                        total += mass*factor
                continue
            remaining = len(observed)-j
            matching = [(ui,unit) for ui,unit in enumerate(self.units) if len(unit)<=remaining and observed.endswith(unit,0,remaining)]
            for (length,node,head),value in cell.items():
                grown = {(node,head):value}
                for k in range(1,self.bound+1):
                    extended = {}
                    for state,path in grown.items():
                        for char in self.alphabet:
                            newstate,factor = self._prepend(state,char)
                            contribution = path.scaled(factor) if moments else path*factor
                            if newstate not in extended:
                                growth_states += 1
                                if growth_states>self.max_growth_states:
                                    raise ReverseEvidenceResourceLimit('growth-state cap; evidence incomplete')
                                extended[newstate] = contribution
                            elif moments:
                                extended[newstate].add(contribution)
                            else:
                                extended[newstate] += contribution
                    grown = extended
                    for (newnode,newhead),path in grown.items():
                        mask = self.automaton.outputs[newnode]
                        available = min(self.bound,length+k)
                        denominator = F(1)+len(self.units)*available*self.background+sum((self.weights[ri] for ri in mask),F())
                        context = available,mask
                        options = []
                        for ui,unit in matching:
                            options.append((len(unit),self.background,None,ui*self.bound+k-1,False))
                        for ri in mask:
                            spelling,unit = self.rules[ri]
                            if len(spelling)==k and len(unit)<=remaining and observed.endswith(unit,0,remaining):
                                options.append((len(unit),self.weights[ri],ri,None,False))
                        if k==1 and newhead[0]==observed[remaining-1]:
                            options.append((1,F(1),None,None,True))
                        for emitted,numerator,rule,bg,literal in options:
                            target = cells[j+emitted]
                            key = length+k,newnode,newhead
                            contribution = path.action(numerator/denominator,context,rule,bg,literal) if moments else path*numerator/denominator
                            if key not in target:
                                states += 1
                                if states>self.max_states:
                                    raise ReverseEvidenceResourceLimit('action-state cap; evidence incomplete')
                                target[key] = contribution
                            elif moments:
                                target[key].add(contribution)
                            else:
                                target[key] += contribution
        evidence = total.mass if moments else total
        result = dict(evidence=evidence,supported=bool(evidence),complete=True,
                      action_states=states,growth_states=growth_states,
                      observation_derived_maximum_length=self.bound*len(observed),
                      length_posterior={n:p/evidence for n,p in sorted(length_mass.items())} if evidence else {},
                      supplied_source_and_literal_identities=True,no_word_mode=True)
        if moments:
            result.update(chosen_rules=tuple(n/evidence if evidence else F() for n in total.rules),
                          chosen_background=tuple(n/evidence if evidence else F() for n in total.background),
                          context_counts={key:n/evidence for key,n in total.contexts.items()} if evidence else {},
                          chosen_literals=total.literal/evidence if evidence else F())
        return result
