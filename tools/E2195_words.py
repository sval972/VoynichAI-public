"""Proper word-event laws with shared first letters and causal source pieces."""
from collections import Counter
from math import fsum, log2
from itertools import accumulate

import numpy as np

from tools import E2194_span as previous

END = "\x03"
SPACE = " "
ADDRESS_CAP = 512
EM_STEPS = 12



MIN_WORDS = 3


def ending_counts(lines,index,start):
    counts = np.zeros((start+1,start+1,2),dtype=np.int64)
    for line in lines:
        words = line.split(SPACE)
        assert len(words)>=MIN_WORDS and all(words) and END not in line
        context = start,start
        for j,word in enumerate(words):
            for c in word:
                context = context[1],index[c]
            if j>=MIN_WORDS-1:
                counts[context+(int(j==len(words)-1),)] += 1
            context = context[1],index[SPACE]
    return counts


class RecordLaw:
    """Off-group spelling plus termination odds at eligible word boundaries."""

    def __init__(self,lines,alphabet,audit=False):
        base_alphabet = tuple(c for c in alphabet if c!=END)
        assert SPACE in base_alphabet and END not in base_alphabet
        assert all(END not in line and len(line.split(SPACE))>=MIN_WORDS for line in lines)
        self.speller = previous.SignLaw([line+SPACE for line in lines],base_alphabet,audit)
        self.alphabet = base_alphabet+(END,)
        self.index = {c:i for i,c in enumerate(self.alphabet)}
        self.start = self.speller.start
        self.p = self.speller.p
        self.count = self.speller.count
        self.end_counts = ending_counts(lines,self.index,self.start)
        rate = (int(self.end_counts[:,:,1].sum())+1)/(int(self.end_counts.sum())+2)
        self.end_p = (self.end_counts[:,:,1]+20*rate)/(self.end_counts.sum(axis=2)+20)
        assert np.min(self.end_p)>0 and np.max(self.end_p)<1


class PageLaw:
    """Fixed-per-record spelling and eligible-end posteriors over one record law."""

    def __init__(self,global_law):
        self.global_law = global_law
        self.alphabet = global_law.alphabet
        self.index = global_law.index
        self.start = global_law.start
        self.counts = np.zeros_like(global_law.p,dtype=np.int64)
        self.end_counts = np.zeros_like(global_law.end_counts,dtype=np.int64)
        self.letters = np.array([c not in (SPACE,END) for c in self.alphabet])
        self.boundary = np.array([c in (SPACE,END) for c in self.alphabet])
        self._rows = {}
        self._row_owners = {}
        self._cumulative = {}

    def matrix(self):
        self._rows.clear()
        self._row_owners.clear()
        self._cumulative.clear()
        spelling = (self.counts+20*self.global_law.p)/(self.counts.sum(axis=2,keepdims=True)+20)
        ending = (self.end_counts[:,:,1]+20*self.global_law.end_p)/(self.end_counts.sum(axis=2)+20)
        return spelling,ending

    def observe(self,emitted):
        assert emitted.endswith(END) and emitted.count(END)==1
        text = emitted[:-1]
        tape = [self.start,self.start]+[self.index[c] for c in text+SPACE]
        a,b,c = np.array(tape[:-2]),np.array(tape[1:-1]),np.array(tape[2:])
        np.add.at(self.counts,(a,b,c),1)
        self.end_counts += ending_counts([text],self.index,self.start)

    def row(self,matrix,context,word_start=False,boundary_only=False,allow_end=True):
        spelling,ending = matrix
        key = (id(spelling),id(ending),context,word_start,boundary_only,allow_end)
        if key in self._rows:
            return self._rows[key]
        self._row_owners[(id(spelling),id(ending))] = matrix
        values = np.zeros(len(self.alphabet))
        values[:self.start] = spelling[context]
        stop = float(ending[context]) if allow_end else 0.
        boundary_mass = values[self.index[SPACE]]
        values[self.index[END]] = boundary_mass*stop
        values[self.index[SPACE]] = boundary_mass*(1-stop)
        if word_start:
            values *= self.letters
        if boundary_only:
            values *= self.boundary
        total = float(values.sum())
        assert total>0
        probabilities = values/total
        self._rows[key] = probabilities
        return probabilities

    def choose(self,rng,probabilities):
        key = id(probabilities)
        if key not in self._cumulative:
            self._cumulative[key] = (probabilities,tuple(accumulate(probabilities)))
        return rng.choices(range(len(probabilities)),cum_weights=self._cumulative[key][1],k=1)[0]

    def event(self,word,delimiter,context,matrix,allow_end=True):
        assert word and not any(c in word for c in (SPACE,END))
        assert delimiter in (SPACE,END)
        q = []
        now = context
        boundary_probability = None
        for j,c in enumerate(word+delimiter):
            p = self.row(matrix,now,word_start=j==0,allow_end=allow_end)
            q.append(float(p[self.index[c]]))
            if j==len(word):
                boundary_probability = float(p[self.index[c]]/p[self.boundary].sum())
            now = now[1],self.index[c]
        return np.array(q),boundary_probability,now


def source_arrays(symbols, law):
    text = symbols[-ADDRESS_CAP:]
    codes = np.fromiter((law.index[c] for c in text),dtype=np.intp,count=len(text))
    letters = (codes!=law.index[SPACE]) & (codes!=law.index[END])
    following = np.zeros(len(codes),dtype=bool)
    following[:-1] = letters[:-1] & letters[1:]
    return codes,following


def filter_plan(text,pool,index):
    codes,valid = pool
    masks = {c:codes==index[c] for c in set(text)}
    seeds = {c:np.flatnonzero(mask & valid) for c,mask in masks.items()}
    steps = []
    for j,c in enumerate(text):
        pairs = (np.flatnonzero(valid[:-1] & (codes[:-1]==index[text[j-1]]) & masks[c][1:])+1
                 if j else np.array([],dtype=np.intp))
        steps.append((masks[c],seeds[c],pairs))
    return steps,np.flatnonzero(valid)


def parts_filter(text,q,pool,onset,persistence,index,audit=False,moments=False,redraw=False,plan=None):
    """Activate a source continuation after a fresh matching letter."""
    codes,valid = pool
    m = len(codes)
    assert text and len(text)==len(q) and 0<onset<1 and 0<persistence<1
    if not m:
        return np.log2(q),np.zeros(4)
    plan_steps,valid_positions = filter_plan(text,pool,index) if plan is None else plan
    free = 1.
    active = np.zeros(m)
    increments = []
    steps = []
    for position,(c,probability) in enumerate(zip(text,q,strict=True)):
        mask,seeds,all_pairs = plan_steps[position]
        fresh = free*probability
        copying = active*mask
        following = np.zeros(m)
        if len(seeds):
            stopped = fresh*(1-onset)
            following[seeds+1] = fresh*onset/len(seeds)
        else:
            stopped = fresh
        pairs = np.array([],dtype=np.intp)
        if redraw and position:
            pairs = all_pairs
        if redraw:
            mass = float(copying.sum())
            assert not mass or len(pairs)
            if len(pairs):
                continuing = pairs[valid[pairs]]
                following[continuing+1] += mass*persistence/len(pairs)
                stopped += mass*(1-persistence*float(valid[pairs].mean()))
            scale = fresh + mass
        elif audit:
            np.add.at(following,valid_positions+1,copying[valid]*persistence)
            stopped += fsum(copying[~valid]) + (1-persistence)*fsum(copying[valid])
            scale = stopped + fsum(following)
        else:
            following[1:] += copying[:-1]*valid[:-1]*persistence
            stopped += float(np.dot(copying,1-persistence*valid))
            scale = fresh + float(copying.sum())
        assert scale>0 and np.isfinite(scale)
        if moments:
            steps.append((free,active,mask,seeds,pairs,float(probability),scale))
        increments.append(log2(scale))
        free,active = stopped/scale,following/scale
        assert abs(free+float(active.sum())-1)<1e-11
    if not moments:
        return np.array(increments),np.zeros(4)
    backward_free = 1.
    backward_active = np.ones(m)
    expected = np.zeros(4)
    for free,active,mask,seeds,pairs,probability,scale in reversed(steps):
        seed_mean = float(backward_active[seeds+1].mean()) if len(seeds) else 0.
        fresh_after = (1-onset)*backward_free+onset*seed_mean if len(seeds) else backward_free
        copy_after = np.full(m,backward_free)
        copy_after[valid] = ((1-persistence)*backward_free
                            +persistence*backward_active[valid_positions+1])
        if len(seeds):
            expected[0] += free*probability*onset*seed_mean/scale
            expected[1] += free*probability*fresh_after/scale
        if redraw:
            mass = float(np.dot(active,mask))
            after = float(copy_after[pairs].mean()) if len(pairs) else 0.
            if len(pairs):
                live = pairs[valid[pairs]]
                expected[2] += mass*persistence*float(backward_active[live+1].sum())/len(pairs)/scale
                expected[3] += mass*float(copy_after[live].sum())/len(pairs)/scale
            backward_active = mask*after/scale
        else:
            expected[2] += persistence*float(np.dot((active*mask)[valid],
                                 backward_active[valid_positions+1]))/scale
            expected[3] += float(np.dot((active*mask)[valid],copy_after[valid]))/scale
            backward_active = mask*copy_after/scale
        backward_free = probability*fresh_after/scale
    assert abs(backward_free-1)<1e-9 and np.min(expected)>=-1e-12
    assert expected[0]<=expected[1]+1e-9 and expected[2]<=expected[3]+1e-9
    return np.array(increments),expected


def whole_density(base_log, first_probability, boundary_probability, count, head_count, onset):
    """Exact complete-word mixture, with the observed first letter charged once."""
    assert 0<onset<1 and 0<first_probability<=1 and 0<boundary_probability<=1
    assert 0<=count<=head_count
    if not head_count:
        return base_log,0.,False
    copy_log = log2(first_probability)+log2(count/head_count)+log2(boundary_probability) if count else -np.inf
    result = float(np.logaddexp2(base_log+log2(1-onset),copy_log+log2(onset)))
    posterior = 2**(copy_log+log2(onset)-result) if count else 0.
    assert result<=1e-10 and 0<=posterior<=1+1e-12
    return result,posterior,True


def fit(cases,model,audit,budget):
    assert model in ("WHOLE","PAIR")
    sizes = Counter()
    for case in cases:
        sizes[case["group"]] += len(case["event"])
    assert len(sizes)>=6 and sum(sizes.values())>=300
    onset,persistence = .125,.5
    plans = [filter_plan(case["event"],case["pool"],case["index"]) for case in cases] if model=="PAIR" else None
    trace = []
    for iteration in range(EM_STEPS+1):
        objective = []
        expected = np.zeros(4)
        for j,case in enumerate(cases):
            weight = 1000/sizes[case["group"]]
            if model=="WHOLE":
                value,posterior,tried = whole_density(case["base_log"],case["q"][0],
                    case["boundary_probability"],case["count"],case["head_count"],onset)
                expected += weight*np.array((posterior,int(tried),0.,0.))
            else:
                results = [parts_filter(case["event"],case["q"],case["pool"],onset,persistence,
                           case["index"],audit,moments=iteration<EM_STEPS,redraw=redraw,plan=plans[j]) for redraw in (False,True)]
                value = fsum(fsum(bits) for bits,_ in results)/2
                expected += weight*(results[0][1]+results[1][1])/2
            objective.append(weight*value*np.log(2))
            if j%64==0:
                budget()
        prior = np.log(onset)+np.log1p(-onset)
        if model=="PAIR":
            prior += np.log(persistence)+np.log1p(-persistence)
        score = fsum(objective)+float(prior)
        if trace:
            assert score>=trace[-1]["objective"]-1e-7
        trace.append(dict(iteration=iteration,onset=onset,persistence=persistence if model=="PAIR" else None,
                          objective=score))
        if iteration<EM_STEPS:
            onset = (expected[0]+1)/(expected[1]+2)
            if model=="PAIR":
                persistence = (expected[2]+1)/(expected[3]+2)
        budget()
    return dict(onset=onset,persistence=persistence if model=="PAIR" else None,
                trace=trace,group_symbols=dict(sizes),steps=EM_STEPS)


def draw_word(model,pool,bank,style,matrix,context,params,rng,room,allow_end=True,head_counts=None):
    """Draw one complete word and delimiter, or preserve a censored prefix."""
    index,alphabet = style.index,style.alphabet
    letters = []
    now = context
    address = None
    codes,valid = pool
    for used in range(room):
        word_start = not letters
        if address is None:
            p = style.row(matrix,now,word_start=word_start,allow_end=allow_end)
            pick = style.choose(rng,p)
            c = alphabet[pick]
            next_address = None
            if model in ("PARTS","LOCAL") and c not in (SPACE,END):
                seeds = np.flatnonzero((codes==pick)&valid)
                if len(seeds) and rng.random()<params["onset"]:
                    next_address = int(rng.choice(seeds))+1
            address = next_address
        else:
            pick = int(codes[address])
            c = alphabet[pick]
            if model=="LOCAL":
                pair = np.flatnonzero(valid[:-1] & (codes[:-1]==now[1]) & (codes[1:]==pick))+1
                assert len(pair)
                source_position = int(rng.choice(pair))
                address = source_position+1 if valid[source_position] and rng.random()<params["persistence"] else None
            else:
                address = address+1 if valid[address] and rng.random()<params["persistence"] else None

        now = now[1],pick
        if c in (SPACE,END):
            assert letters
            return "".join(letters),c,now,False
        letters.append(c)
        if model=="WHOLE" and word_start:
            available = head_counts[c] if head_counts is not None else any(w[0]==c for w in bank)
            if available and rng.random()<params["onset"]:
                choices = [(word,n) for word,n in sorted(bank.items()) if word[0]==c]
                word = rng.choices([w for w,_ in choices],weights=[n for _,n in choices],k=1)[0]
                rest = word[1:]
                if len(letters)+len(rest)+1>room:
                    available = room-len(letters)
                    return "".join(letters)+rest[:available],None,now,True
                for char in rest:
                    now = now[1],index[char]
                p = style.row(matrix,now,boundary_only=True,allow_end=allow_end)
                pick = style.choose(rng,p)
                delimiter = alphabet[pick]
                return word,delimiter,(now[1],pick),False
    return "".join(letters),None,now,True
