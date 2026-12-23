"""Predictive panel measurements. Entire physical groups stay together in every fold."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, pairwise
from math import exp, fsum, log, log2
from statistics import mean

from src.statistics.campaign_panel import entropy
from src.statistics.opening_word_transform import WordModel
from src.statistics.qy_compression import QYModel


ALPHABET = tuple("abcdefghijklmnopqrstuvxyz")


def section_divergence(rows):
    strata = defaultdict(lambda:defaultdict(lambda:defaultdict(Counter)))
    for r in rows:
        if r["hand"] in (None,"@","?") or r["section"] in (None,"@","?"):
            continue
        for w in r["words"]:
            key = r["hand"],len(w)
            strata[key][r["section"]][r["group"]][w] += 1
    total = weight = 0
    for key,sections in strata.items():
        for a,b in combinations(sorted(sections),2):
            ga,gb = sections[a],sections[b]
            left = Counter()
            right = Counter()
            for group in ga.keys()-gb.keys():
                left.update(ga[group])
            for group in gb.keys()-ga.keys():
                right.update(gb[group])
            if not left or not right:
                continue
            na,nb = left.total(),right.total()
            mixture = {w:(left[w]/na+right[w]/nb)/2 for w in left.keys()|right.keys()}
            w = min(na,nb)
            total += w*(entropy(mixture)-(entropy(left)+entropy(right))/2)
            weight += w
    return (total/weight if weight else None),weight


def boundaries(words):
    for i,(a,b) in enumerate(pairwise(words)):
        yield {"x":a[-1],"y":b[0],"c":(min(3,len(a)),min(3,len(b)),min(i,2))}


def junctions(word):
    for i,(a,b) in enumerate(pairwise(word)):
        yield (min(len(word),10),min(i+1,6)),a,b


def position_triples(records):
    lookup = {(r["page"],r["ordinal"]):r for r in records}
    for r in records:
        if not r["end"]:
            continue
        following = [lookup.get((r["page"],r["ordinal"]+j)) for j in (1,2,3)]
        if all(following) and not any(s["end"] for s in following) and not any(s["start"] for s in following[1:]):
            words = tuple(s["words"][0] for s in following)
            if len(words[0])>1:
                yield words


def log_mixture(a,b,p):
    maximum=max(a,b)
    return maximum+log(p*exp(a-maximum)+(1-p)*exp(b-maximum))


def word_laws(train):
    # Reuse the historical six laws, including the fitted lexical unseen-word gate.
    from tools import E1480, E1491, E1549_core
    counts = Counter(w for r in train for w in r["words"][1:])
    classes = {c:Counter(w for r in train if r["class"]==c for w in r["words"][1:]) for c in ("A","B")}
    groups = {c:{r["group"] for r in train if r["class"]==c} for c in ("A","B")}
    if not all(classes.values()) or groups["A"] & groups["B"]:
        return None
    prior = Fraction(len(groups["A"])+1,len(groups["A"])+len(groups["B"])+2)
    models = {c:E1480.ProfileLaw(counts,classes[c],list(ALPHABET),False) for c in ("A","B")}
    mixed = E1480.MixtureLaw(list(models.values()),prior,False)
    gate = E1491.Lexical(mixed,classes,False).certificate["unseen_gate"]
    return models,prior,E1549_core.Profiles(models,prior,classes,gate,False,lambda:None)


def spell_fit(train):
    base,prev = defaultdict(Counter),defaultdict(Counter)
    vocab = set()
    for r in train:
        for word in r["words"]:
            vocab.add(word)
            for cell,a,b in junctions(word):
                base[cell][b] += 1
                prev[cell,a][b] += 1
    return vocab,base,prev


def evaluate_fold(train,held,with_laws=True,opening_train=None,opening_held=None):
    from tools import E1549_core
    if {r["group"] for r in train} & {r["group"] for r in held}:
        raise ValueError("Physical group overlaps evaluation")
    vocab,base,prev = spell_fit(train)
    model = QYModel([e for r in train for e in boundaries(r["words"])])
    triples = list(position_triples(train)) if opening_train is None else [r["words"] for r in opening_train]
    pos_models = [WordModel([w[0][1:] if i==0 else w[i] for w in triples]) for i in range(3)] if triples else []
    laws = word_laws(train) if with_laws else None
    by_group = defaultdict(list)
    for r in held:
        by_group[r["group"]].append(r)
    opener_groups = defaultdict(list)
    if opening_held is not None:
        for r in opening_held:
            opener_groups[r["group"]].append(r["words"])
            by_group.setdefault(r["group"],[])
    output = {}
    for group,records in by_group.items():
        gains,den = Counter(),Counter()
        new_types = {w for r in records for w in r["words"]}
        gains[16],den[16] = len(new_types-vocab),len(new_types)
        page_logs = defaultdict(list)
        for r in records:
            words=r["words"]
            for w in words:
                if w in vocab:
                    continue
                for cell,a,b in junctions(w):
                    c,t = base[cell],prev[cell,a]
                    p = (c[b]+.5)/(c.total()+.5*len(ALPHABET))
                    q = (t[b]+8*p)/(t.total()+8)
                    gains[14] += log2(q/p)
                    den[14] += 1
            for e in boundaries(words):
                pred = model.probabilities(model.base.ids.get(e["y"],0),e["c"],e["x"])
                gains[22] += log2(pred["QY"]/pred["CTX"])
                den[22] += 1
            if laws:
                models,prior,profiles = laws
                tail = words[1:]
                if not tail:
                    continue
                page_logs[r["page"]].append(tuple(fsum(models[c].word_log(w) for w in tail) for c in ("A","B")))
                den[17] += len(tail)
                obs = E1549_core.tail(tail,profiles,False,lambda:None)
                gains[19] += obs["observed_repeat_events"]-obs["upper_expected"]["six"]
                den[19] += obs["opportunities"]
        if laws:
            for lines in page_logs.values():
                doc = log_mixture(*map(fsum,zip(*lines)),float(prior))
                independent = fsum(log_mixture(a,b,float(prior)) for a,b in lines)
                gains[17] += (doc-independent)/log(2)
        if pos_models:
            evaluation = position_triples(records) if opening_held is None else opener_groups[group]
            for opening,_,_ in evaluation:
                tail=opening[1:]
                p=pos_models[0].spelling(tail)
                for ref in pos_models[1:]:
                    # Fixed-length remainder score; both position controls and both transformations.
                    gains[25] += mean([log2(p/ref.spelling(tail)),log2(p/ref.erased(tail,False))])
                    den[25] += 1
        output[group] = {k:(gains[k],den[k]) for k in (14,16,17,19,22,25)}
    return output


def predict(rows,with_laws=True,openings=None):
    group_folds = {}
    for r in [*rows,*(openings or [])]:
        if group_folds.setdefault(r["group"],r["fold"])!=r["fold"]:
            raise ValueError("A physical group has two folds")
    folds = sorted(set(group_folds.values()))
    if len(folds)<2:
        raise ValueError("At least two group folds required")
    groups = {}
    for fold in folds:
        held=[r for r in rows if r["fold"]==fold]
        training_open = None if openings is None else [r for r in openings if r["fold"]!=fold]
        held_open = None if openings is None else [r for r in openings if r["fold"]==fold]
        groups.update(evaluate_fold([r for r in rows if r["fold"]!=fold],held,with_laws,training_open,held_open))
    values,support = {},{}
    for k in (14,16,17,19,22,25):
        rates = [r[k][0]/r[k][1] for r in groups.values() if r[k][1]]
        values[k] = mean(rates) if rates else None
        support[k] = dict(groups=len(rates),events=sum(r[k][1] for r in groups.values()))
    values[18],matched = section_divergence(rows)
    support[18] = dict(matched_weight=matched)
    return values,support,groups
