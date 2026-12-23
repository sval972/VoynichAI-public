"""Predict a second transcription from the source spelling alone on held leaves."""
from collections import Counter,defaultdict
from functools import lru_cache
import string
import numpy as np
from src.statistics.triple_rank_substitutions import MASKED
from src.statistics.native_rewrite_transfer import majority
from src.statistics.page_edit_support import edit_distance

VIEWS=("ZL_EVA","IT_EVA")
MODELS=("WIDTH","NEAREST","SIGN","PREVIOUS")
PANELS=("UNSEEN_SOURCE","BOTH_UNSEEN","UNEQUAL_LINES")


def projection(ledger,profile,split,fold_doc):
    folds=fold_doc["folds"]
    assert {g for g,r in split.items() if r["split"]=="train"}==set(folds) and set(folds.values())==set(range(5))
    assert profile["source_role"]=="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE" and not profile["protected_access"]
    books={}
    for v in ("FG_FSG",*VIEWS):
        if v=="FG_FSG":
            records=((r["group"],*r["key"],r) for r in ledger if r["disposition"]=="ACCEPT")
            alphabet=set(string.ascii_letters+string.digits)
        else:
            records=((r["group"],r["page"],r["locus"],r) for r in profile["views"][v]["frames"])
            alphabet=set(string.ascii_lowercase)
        rows={}
        seen=set()
        for g,p,k,r in records:
            assert g in folds and p in split[g]["pages"] and (p,k) not in seen
            seen.add((p,k))
            if (p,k)==MASKED:
                continue
            words=r["words"] if v=="FG_FSG" else r["text"].split(" ")
            if words and all(w and set(w)<=alphabet for w in words):
                rows[g,p,k]=words
        books[v]=rows
    return books,folds


def best(c):
    return min(c,key=lambda z:(-c[z],z)) if c else "?"


def candidates(aligned,audit):
    # A strict-majority rendering is required for every word used in an equation.
    anchors={w:y for w,c in aligned.items() if (y:=majority(c)) is not None}
    anchors[""]=""
    mono=defaultdict(Counter)
    pairs=defaultdict(Counter)
    for w,target in sorted(anchors.items()):
        for j,c in enumerate(w):
            left,right=w[:j],w[j+1:]
            if left not in anchors or right not in anchors:
                continue
            prefix,suffix=anchors[left],anchors[right]
            stop=len(target)-len(suffix)
            if stop<len(prefix) or not target.startswith(prefix) or not target.endswith(suffix):
                continue
            piece=target[len(prefix):stop]
            if audit:
                assert target==prefix+piece+suffix
                # The two anchored lengths fix the unique residual even when a sign is silent.
                assert len(piece)==len(target)-len(prefix)-len(suffix)
            mono[c][piece]+=1
            pairs[w[j-1] if j else "",c][piece]+=1
    return mono,pairs


def distance_fn(word):
    # Myers' bit-vector recurrence, with the source word as the fixed pattern.
    masks=defaultdict(int)
    for j,c in enumerate(word):
        masks[c] |= 1<<j
    def distance(other):
        positive,negative=-1,0
        score=len(word)
        top=1<<(len(word)-1)
        for c in other:
            eq=masks[c]
            x=eq|negative
            d=(((eq&positive)+positive)^positive)|eq
            hp=negative|~(d|positive)
            hn=positive&d
            score+=bool(hp&top)-bool(hn&top)
            hp=(hp<<1)|1
            positive=(hn<<1)|~(x|hp)
            negative=hp&x
        return score
    return distance


class Translator:
    def __init__(self,aligned,audit):
        self.aligned=aligned
        self.mono,self.prev=candidates(aligned,audit)
        self.width=defaultdict(Counter)
        self.global_counts=Counter()
        for w,c in aligned.items():
            self.width[len(w)].update(c)
            self.global_counts.update(c)
        self.audit=audit

    def predict(self,word):
        prior=self.width.get(len(word),self.global_counts)
        if word in self.aligned:
            neighbors=self.aligned[word]
        else:
            neighbors=Counter()
            nearest=len(word)+max(map(len,self.aligned),default=0)
            dist=distance_fn(word)
            for v,c in self.aligned.items():
                if abs(len(v)-len(word))>nearest:
                    continue
                d=dist(v)
                if d<nearest:
                    nearest=d
                    neighbors.clear()
                if d==nearest:
                    neighbors.update(c)
            if self.audit and self.aligned:
                checked=Counter()
                # Direct distance inside the exact feasible width band, including every tie.
                for v,c in self.aligned.items():
                    if abs(len(v)-len(word))<=nearest:
                        d=edit_distance(word,v)
                        assert d>=nearest
                        if d==nearest:
                            checked.update(c)
                assert checked==neighbors
        mono=[]
        prev=[]
        for i,c in enumerate(word):
            base=self.mono.get(c,{})
            mono.append(best(base))
            local=self.prev.get((word[i-1] if i else "",c),{})
            denom=sum(base.values())
            # Four pooled pseudo-occurrences, no dependence on the held target.
            combined={z:denom*local.get(z,0)+4*n for z,n in base.items()}
            prev.append(best(combined))
        return best(prior),best(neighbors),"".join(mono),"".join(prev)


def fold_records(books,folds,v,fold,audit):
    fg,eva=books["FG_FSG"],books[v]
    fitting_fg={w for (g,p,k),ws in fg.items() if folds[g]!=fold for w in ws}
    fitting_eva={w for (g,p,k),ws in eva.items() if folds[g]!=fold for w in ws}
    shared=sorted(fg.keys()&eva.keys())
    aligned=defaultdict(Counter)
    for key in shared:
        if folds[key[0]]!=fold and len(fg[key])==len(eva[key]):
            for w,y in zip(fg[key],eva[key]):
                aligned[w][y]+=1
    learner=Translator(aligned,audit)
    predict=lru_cache(maxsize=None)(learner.predict)
    out=defaultdict(lambda:{t:[] for t in PANELS})
    for key in shared:
        g,p,k=key
        if folds[g]!=fold:
            continue
        words,truth=fg[key],eva[key]
        if len(words)==len(truth):
            for w,y in zip(words,truth):
                if w in fitting_fg:
                    continue
                pred=predict(w)
                r=[w,y,*[int(z==y) for z in pred]]
                out[g]["UNSEEN_SOURCE"].append(r)
                if y not in fitting_eva:
                    assert all(not c for c in r[2:4])
                    out[g]["BOTH_UNSEEN"].append(r)
        else:
            guesses=list(zip(*(predict(w) for w in words)))
            target="".join(truth)
            errors=[edit_distance("".join(parts),target) for parts in guesses]
            if audit:
                assert all(err==edit_distance(target,"".join(parts)) for parts,err in zip(guesses,errors))
            out[g]["UNEQUAL_LINES"].append([p,k,len(target),*errors])
    evidence=dict(sign={c:dict(z) for c,z in learner.mono.items()},
                  previous=[[list(k),dict(z)] for k,z in sorted(learner.prev.items())],
                  aligned_types=len(aligned),source_stock=len(fitting_fg),target_stock=len(fitting_eva))
    return dict(out),evidence


def evaluate(groups,tag,seed):
    data={g:panels[tag] for g,panels in groups.items() if panels[tag]}
    count=sum(map(len,data.values()))
    if len(data)<2:
        return dict(status="INSUFFICIENT_SUPPORT",groups=len(data),cases=count)
    line=tag=="UNEQUAL_LINES"
    matrix=[]
    for rows in data.values():
        if line:
            denominator=sum(r[2] for r in rows)
            matrix.append(-np.sum([r[3:] for r in rows],axis=0)/denominator)
        else:
            matrix.append(np.mean([r[2:] for r in rows],axis=0))
    x=np.array(matrix)
    extended=np.column_stack((x,x[:,2]-x[:,0],x[:,2]-x[:,1],x[:,3]-x[:,2]))
    n=len(x)
    mean=extended.mean(axis=0)
    loo=[mean,*((extended.sum(axis=0)-extended)/(n-1))]
    types=set()
    if not line:
        # Leave out each complete source spelling, recomputing the equal-group estimator.
        changes=defaultdict(list)
        for i,rs in enumerate(data.values()):
            affected=defaultdict(list)
            for r in rs:
                affected[r[0]].append(r[2:])
            for w,counts in affected.items():
                changes[w].append((i,len(rs),len(counts),np.sum(counts,axis=0)))
        types=set(changes)
        for delta in changes.values():
            numerator=x.sum(axis=0).copy()
            denominator=n
            for i,total,removed,amount in delta:
                numerator-=x[i]
                if removed<total:numerator+=(x[i]*total-amount)/(total-removed)
                else:denominator-=1
            if denominator:
                m=numerator/denominator
                loo.append(np.r_[m,m[2]-m[0],m[2]-m[1],m[3]-m[2]])
    low=np.min(loo,axis=0)
    boot=np.random.default_rng(seed).integers(n,size=(2000,n))
    ci=np.quantile(extended[boot].mean(axis=1),[.025,.975],axis=0)
    if line:
        enough=n>=8 and count>=40
        absolute=low[2]>-.35 and ci[0,2]>-.40
    else:
        enough=n>=8 and count>=(80 if tag=="BOTH_UNSEEN" else 100) and len(types)>=(40 if tag=="BOTH_UNSEEN" else 20)
        absolute=low[2]>(.20 if tag=="BOTH_UNSEEN" else .25) and ci[0,2]>(.10 if tag=="BOTH_UNSEEN" else .15)
    wins=low[4]>.10 and low[5]>.10 and min(ci[0,4:6])>0
    context=bool(enough and low[6]>.03 and ci[0,6]>0)
    if not enough:status="INSUFFICIENT_SUPPORT"
    elif absolute and wins:status="COMPOSITION_GENERALIZES"
    else:status="UNRESOLVED"
    return dict(status=status,context_adds=context,groups=n,cases=count,source_types=len(types) if not line else None,
                means=mean.tolist(),omission_low=low.tolist(),interval=ci.tolist())
