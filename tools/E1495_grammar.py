"""Finite normal-word acceptor and exact intersection with a stopped order2 law."""
from collections import deque,defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import exp,fsum,log
import time
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E1491 as prior
START,EOS=prior.prior.prior.START,prior.prior.prior.EOS


def compile_rules(rules,root,nfa_cap=100000,dfa_cap=20000,seconds=120):
    start=time.monotonic();epsilon=[];edges=[]
    def vertex():
        assert len(edges)<nfa_cap and time.monotonic()-start<seconds
        epsilon.append([]);edges.append([]);return len(edges)-1
    active=set()
    def build(name):
        assert name in rules and name not in active
        active.add(name);entry,exit=vertex(),vertex()
        for rhs in rules[name]:
            here=entry
            for token in rhs:
                if token[0].isupper():
                    a,b=build(token);epsilon[here].append(a);here=b
                else:
                    for c in token:
                        target=vertex();edges[here].append((c,target));here=target
            epsilon[here].append(exit)
        active.remove(name);return entry,exit
    entry,exit=build(root)
    @lru_cache(None)
    def closure(v):
        return (1<<v)|__import__('functools').reduce(int.__or__,(closure(w) for w in epsilon[v]),0)
    first=closure(entry);subsets=[first];indices={first:0};transitions=[];accepting=[]
    for subset in subsets:
        assert len(subsets)<=dfa_cap and time.monotonic()-start<seconds
        moves=defaultdict(int);bits=subset
        while bits:
            low=bits&-bits;v=low.bit_length()-1;bits-=low
            for c,w in edges[v]:moves[c]|=closure(w)
        row={}
        for c,target in sorted(moves.items()):
            if target not in indices:indices[target]=len(subsets);subsets.append(target)
            row[c]=indices[target]
        transitions.append(row);accepting.append(bool(subset&(1<<exit)))
    state=[0]*len(transitions);summaries={}
    def visit(v):
        assert state[v]!=1
        if state[v]==2:return summaries[v]
        state[v]=1;ds=[visit(w) for w in transitions[v].values()]
        lows=([0] if accepting[v] else [])+[d[1]+1 for d in ds]
        highs=([0] if accepting[v] else [])+[d[2]+1 for d in ds]
        assert lows
        result=(int(accepting[v])+sum(d[0] for d in ds),min(lows),max(highs))
        summaries[v]=result;state[v]=2;return result
    count,minimum,maximum=visit(0)
    return dict(transitions=transitions,accepting=accepting,root=0,nfa_states=len(edges),dfa_states=len(transitions),
        distinct_words_including_epsilon=count,length_bounds=[minimum,maximum],alphabet=sorted({c for row in transitions for c in row}))


def accepts(dfa,word):
    if not word:return False
    v=0
    for c in word:
        if c not in dfa['transitions'][v]:return False
        v=dfa['transitions'][v][c]
    return dfa['accepting'][v]


class Conditional:
    def __init__(self,component,dfa,audit,budget=lambda:None):
        self.component,self.dfa,self.audit=component,dfa,audit
        self.transitions=dfa['transitions'];self.final=dfa['accepting'];self.cdfs={}
        self.max_row_error=0.
        @lru_cache(None)
        def mass(v,context):
            budget()
            row=component.row(context)
            terms=[float(row[EOS])] if self.final[v] else []
            terms.extend(float(row[c])*mass(w,(context[-1],c)) for c,w in self.transitions[v].items())
            return fsum(terms)
        self.mass=mass
        self.Z=fsum(float(component.initial[c])*mass(w,(START,c)) for c,w in self.transitions[0].items())
        assert 0<self.Z<1
        layers={(0,()):1.};terminal=[];states=set();max_length=dfa['length_bounds'][1]
        for length in range(max_length+1):
            budget()
            next_layer=defaultdict(list)
            for (v,h),p in sorted(layers.items()):
                states.add((v,h))
                if h:
                    row=component.row(h)
                    if self.final[v]:terminal.append(p*float(row[EOS]))
                else:row=component.initial
                for c,w in self.transitions[v].items():
                    context=(START,c) if not h else (h[-1],c)
                    next_layer[w,context].append(p*float(row[c]))
            layers={key:fsum(values) for key,values in next_layer.items()}
        assert not layers
        self.forward=fsum(terminal);self.error=abs(self.forward-self.Z)
        assert self.error<1e-10 and self.error/self.Z<1e-10
        self.certificate=dict(Z=self.Z,forward=self.forward,absolute_error=self.error,relative_error=self.error/self.Z,
            product_states=len(states),backward_states=mass.cache_info().currsize,epsilon_mass_under_word_law=0.)

    def options(self,v,context):
        row=self.component.initial if not context else self.component.row(context)
        choices=[];weights=[]
        if context and self.final[v]:choices.append(EOS);weights.append(float(row[EOS]))
        for c,w in self.transitions[v].items():
            h=(START,c) if not context else (context[-1],c)
            weight=float(row[c])*self.mass(w,h)
            if weight>0:choices.append(c);weights.append(weight)
        total=self.Z if not context else self.mass(v,context)
        error=abs(fsum(weights)/total-1);self.max_row_error=max(self.max_row_error,error)
        assert error<1e-10
        return choices,[w/total for w in weights]

    def draw(self,rng):
        word='';v=0;h=()
        for _ in range(self.dfa['length_bounds'][1]+1):
            key=(v,h)
            if key not in self.cdfs:
                options,ps=self.options(v,h);running=0.;cdf=[]
                for p in ps:running+=p;cdf.append(running)
                assert abs(running-1)<1e-10;cdf[-1]=1.;self.cdfs[key]=options,cdf
            options,cdf=self.cdfs[key];u=rng.random();c=options[next(i for i,p in enumerate(cdf) if u<p)]
            if c==EOS:
                assert accepts(self.dfa,word);return word
            v=self.transitions[v][c];h=(START,c) if not h else (h[-1],c);word+=c
        raise AssertionError('Finite grammar word-length bound exceeded')


class Component:
    def __init__(self,baseline,dfa,counts,audit,budget=lambda:None):
        self.baseline,self.dfa,self.alphabet=baseline,dfa,baseline.alphabet;self.conditional=Conditional(baseline,dfa,audit,budget)
        z=self.conditional.Z;n=sum(counts.values());u=sum(c for w,c in counts.items() if not accepts(dfa,w))
        self.escape=min(1.,(u+1-z)/((n+1)*(1-z)))
        assert 0<self.escape<=1
        self.certificate=self.conditional.certificate|dict(tokens=n,rejected=u,escape=self.escape,
            fitted_accepted_mass=1-self.escape*(1-z),normalizer=self.escape+(1-self.escape),conditioned_row_error=0.)
    def word_log(self,word):
        factor=self.escape+(1-self.escape)/self.conditional.Z if accepts(self.dfa,word) else self.escape
        return self.baseline.word_log(word)+log(factor)
    def draw(self,rng):
        if rng.random()<self.escape:return self.baseline.draw(rng)
        word=self.conditional.draw(rng)
        self.certificate['conditioned_row_error']=self.conditional.max_row_error
        return word


def direct_language(rules,root):
    @lru_cache(None)
    def expand(nt):
        output=set()
        for rhs in rules[nt]:
            sets=[expand(x) if x[0].isupper() else {x} for x in rhs]
            output.update(''.join(p) for p in product(*sets))
        return output
    return expand(root)


def selfcheck(audit):
    toy={'S':[['a','A'],['aa'],[]],'A':[['a'],[],['b']]}
    dfa=compile_rules(toy,'S');language=direct_language(toy,'S')
    assert dfa['distinct_words_including_epsilon']==len(language)==4
    for n in range(5):
        for chars in product('ab',repeat=n):
            word=''.join(chars);assert accepts(dfa,word)==bool(word and word in language)
    counts=prior.Counter(a=4,aa=3,ab=2,bb=1)
    baseline=prior.prior.ProfileLaw(counts,counts,('a','b'),audit)
    conditioned=Conditional(baseline,dfa,audit)
    exact=fsum(exp(baseline.word_log(w)) for w in language if w)
    assert abs(exact-conditioned.Z)<1e-12
    for w in language- {''}:
        v=0;h=();p=1.
        for c in w:
            options,ps=conditioned.options(v,h);p*=ps[options.index(c)];v=dfa['transitions'][v][c];h=(START,c) if not h else (h[-1],c)
        options,ps=conditioned.options(v,h);p*=ps[options.index(EOS)]
        assert abs(p-exp(baseline.word_log(w))/exact)<1e-12
    model=Component(baseline,dfa,counts,audit)
    mixture=prior.prior.MixtureLaw([model,model],__import__('fractions').Fraction(2,5),audit)
    assert abs(mixture.word_log('aa')-model.word_log('aa'))<1e-12
    assert abs(model.escape+(1-model.escape)/exact*exact-1)<1e-12
    for seed in range(50):assert accepts(dfa,conditioned.draw(prior.Random(seed)))
    # A finite-difference optimum and upper boundary for coverage escape.
    z=conditioned.Z;n=sum(counts.values());u=sum(c for w,c in counts.items() if not accepts(dfa,w))
    e=model.escape
    def objective(t):return (n-u+z)*log(t+(1-t)/z)+(u+1-z)*log(t)
    if e<1:assert objective(e)>=max(objective(e-1e-6),objective(e+1e-6))
    rejected=Component(baseline,dfa,prior.Counter(bb=10),audit);assert rejected.escape==1
    return dict(ambiguous_surface_deduplicated=True,epsilon_nonempty_interface=True,direct_language_enumeration=True,
        exact_weighted_acceptance=True,forward_backward=True,conditioned_word_probabilities=True,
        conditional_sampling=True,escape_interior_and_boundary=True)


if __name__=='__main__':
    import json,subprocess,sys
    from pathlib import Path
    base=prior.base;root=Path(__file__).resolve().parents[1]
    regpath='data/metadata/E1495_compile_registration.json';reg=base.load(regpath)
    checks=selfcheck(False);assert checks==reg['scientific_checks']
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    if '--preflight' in sys.argv:
        print('Compiler entrypoint and mathematical checks pass; no source/native reads')
        sys.exit(0)
    commit=sys.argv[sys.argv.index('--freeze-commit')+1]
    assert len(commit)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()==commit
    for p in (regpath,'tools/E1495_grammar.py','experiments/E1495_COMPLETE_NORMAL_GRAMMAR_PROTOCOL.md'):
        assert sha256(subprocess.check_output(['git','show',f'{commit}:{p}'],cwd=root)).hexdigest()==base.sha(p)
    base.write('results/E1495/compile_started.json',dict(source=reg['source'],freeze_commit=commit))
    try:
        path=reg['source'];raw=(root/path).read_bytes();assert sha256(raw).hexdigest()==reg['source_sha256']
        g=json.loads(raw);dfa=compile_rules(g['rules'],g['root'])
        assert dfa['length_bounds']==g['length_bounds'][g['root']]
        count=g['derivation_counts'][g['root']]
        assert dfa['distinct_words_including_epsilon']<=count
        dfa.update(source_structure_sha256=reg['source_sha256'],derivation_count=count,
            structurally_unambiguous=dfa['distinct_words_including_epsilon']==count)
        base.write('results/E1495/dfa.json',dfa)
        base.write('results/E1495/compile_complete.json',dict(status='COMPLETE',freeze_commit=commit,
            outputs={'results/E1495/dfa.json':base.sha('results/E1495/dfa.json')},
            nfa_states=dfa['nfa_states'],dfa_states=dfa['dfa_states'],length_bounds=dfa['length_bounds'],
            distinct_words_including_epsilon=dfa['distinct_words_including_epsilon'],structurally_unambiguous=dfa['structurally_unambiguous']))
        print(base.load('results/E1495/compile_complete.json'))
    except BaseException as error:
        base.write('results/E1495/compile_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
            source=reg['source'],source_passes_remaining=0,cap_increase_forbidden=True));raise
