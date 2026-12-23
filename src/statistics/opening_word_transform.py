"""Score the whole remaining spelling under a prepended or overwritten first sign."""
from collections import Counter, defaultdict
from math import log2, prod
from random import Random
from statistics import mean
import re

from src.corpus.ivtff import BASIC_EVA
from src.statistics.marked_opener_returns import ordinary
from src.statistics.marked_line_parity import SIGNS


def first_word(row):
    if row["locus_id"]=="f111r.14" or not ordinary(row) or row["alphabet"] not in ("Eva-","EvaT"):
        return None
    if any(x in row["flags"] for x in ("drawing_interruption","truncated")):
        return None
    if any(c not in ("%","$") and not re.fullmatch(r"@[A-Z]=.",c) for c in row["inline_annotations"]):
        return None
    first=row["segments"][0] if row["segments"] else ""
    if not BASIC_EVA.fullmatch(first) or "." in first or row["boundaries"][:1] not in ([],["certain"]):
        return None
    return first


def select(rows,split):
    pages=defaultdict(list)
    for r in rows:
        g,p,v=r["folio_group"],r["page"],r["source_id"]
        assert split[g]["split"]==r["split"]=="train" and p in split[g]["pages"] and v in ("ZL","IT")
        if g not in ("f1","f116"):
            pages[v,p].append(r)
    views={v:{} for v in ("ZL","IT")}
    losses={v:Counter() for v in views}
    for (v,p),records in sorted(pages.items()):
        records.sort(key=lambda r:r["source_line_start"])
        for i,anchor in enumerate(records):
            if not ordinary(anchor) or "$" not in anchor["inline_annotations"]:
                continue
            w=records[i:i+4]
            n=anchor["locus_number"]
            reason=None
            if len(w)!=4:
                reason="page_edge"
            elif p=="f111r" and 14 in [r["locus_number"] for r in w]:
                reason="mask"
            elif [r["locus_number"] for r in w]!=list(range(n,n+4)):
                reason="coordinates"
            elif not all(ordinary(r) for r in w[1:]):
                reason="role"
            elif any("$" in r["inline_annotations"] for r in w[1:]) or any("%" in r["inline_annotations"] for r in w[2:]):
                reason="intervening_mark"
            if reason:
                losses[v][reason]+=1
                continue
            words=tuple(first_word(r) for r in w[1:])
            if None in words:
                losses[v]["unclear_first_word"]+=1
                continue
            views[v][p,n]=dict(group=anchor["folio_group"],page=p,anchor=n,words=words)
    views["common"]={k:e for k,e in views["ZL"].items() if e==views["IT"].get(k)}
    return views,{v:dict(c) for v,c in losses.items()}


class WordModel:
    def __init__(self,words,alphabet=SIGNS):
        self.alphabet=sorted(alphabet)
        self.words=Counter(words)
        self.tails=Counter(w[1:] for w in words)
        self.lengths=Counter(map(len,words))
        self.n=len(words)
        chars=Counter(c for w in words for c in w)
        counts=defaultdict(Counter)
        for w in words:
            assert w and all(c in self.alphabet for c in w)
            for a,b in zip("^"+w,w):
                counts[a][b]+=1
        total=sum(chars.values())+len(self.alphabet)
        priors={c:(chars[c]+1)/total for c in self.alphabet}
        self.trans={a:{c:(counts[a][c]+8*priors[c])/(sum(counts[a].values())+8)
                       for c in self.alphabet} for a in ["^",*self.alphabet]}

    def length(self,n):
        assert n>=1
        return (self.lengths[n]+4*.2*.8**(n-1))/(self.n+4)

    def spelling(self,w):
        probability=prod(self.trans[a][b] for a,b in zip("^"+w,w))
        return (self.words[w]+4*probability)/(self.lengths[len(w)]+4)

    def erased(self,tail,audit):
        if audit:
            return sum(self.spelling(c+tail) for c in self.alphabet)
        first=sum(self.trans["^"][c]*self.trans[c][tail[0]] for c in self.alphabet)
        rest=prod(self.trans[a][b] for a,b in zip(tail,tail[1:]))
        return (self.tails[tail]+4*first*rest)/(self.lengths[len(tail)+1]+4)

    def predict(self,tail,audit):
        add=self.spelling(tail)
        overwrite=self.erased(tail,audit)
        return ((self.length(len(tail))*add,add),
                (self.length(len(tail)+1)/(1-self.length(1))*overwrite,overwrite))


def analyze(panel,audit):
    raw=list(panel.values())
    short=[r for r in raw if len(r["words"][0])==1]
    records=[r for r in raw if len(r["words"][0])>=2]
    groups=sorted({r["group"] for r in records})
    scores={}
    for g in groups:
        train=[r["words"] for r in records if r["group"]!=g]
        held=[r["words"] for r in records if r["group"]==g]
        lexical=WordModel([w[0][1:] for w in train])
        refs=[WordModel([w[i] for w in train]) for i in (1,2)]
        contrasts=defaultdict(list)
        for w in held:
            tail=w[0][1:]
            lexical_spell=lexical.spelling(tail)
            lexical_joint=lexical.length(len(tail))*lexical_spell
            for k,ref in enumerate(refs,2):
                add,over=ref.predict(tail,audit)
                for j,scale in enumerate(("joint","spelling")):
                    specific=(lexical_joint,lexical_spell)[j]
                    for label,p,q in (("add_minus_overwrite",add[j],over[j]),
                                      ("stock_minus_add",specific,add[j]),
                                      ("stock_minus_overwrite",specific,over[j])):
                        contrasts[f"line{k}_{scale}_{label}"].append(log2(p/q))
        scores[g]={k:round(mean(s),11) for k,s in contrasts.items()}
    metrics={}
    if groups:
        rng=Random(2357)
        draws=[rng.choices(groups,k=len(groups)) for _ in range(2000)]
        for key in scores[groups[0]]:
            values=[scores[g][key] for g in groups]
            boots=sorted(sum(scores[h][key] for h in sample)/len(groups) for sample in draws)
            omit=[mean(values[:i]+values[i+1:]) for i in range(len(values))] if len(groups)>1 else []
            metrics[key]=dict(mean=mean(values),interval=[boots[49],boots[1949]],omit_range=[min(omit,default=None),max(omit,default=None)])
    supported=len(records)>=60 and len(groups)>=12
    def wins(label,direction):
        if not supported:
            return False
        for k in (2,3):
            for scale,margin in (("joint",.10),("spelling",.05)):
                m=metrics[f"line{k}_{scale}_{label}"]
                if not (direction*m["mean"]>margin and min(direction*x for x in m["interval"])>0
                        and min(direction*x for x in m["omit_range"])>0):
                    return False
        return True
    return dict(n=len(records),groups=len(groups),one_sign=len(short),metrics=metrics,by_group=scores,
                enough=supported,addition_favored=wins("add_minus_overwrite",1),
                overwritten_or_unchanged_favored=wins("add_minus_overwrite",-1),
                stock_beats_both=wins("stock_minus_add",1) and wins("stock_minus_overwrite",1))


def measure(rows,split,audit):
    views,losses=select(rows,split)
    return dict(summary={v:analyze(p,audit) for v,p in views.items()},eligibility=losses,
                ledger={v:list(p.values()) for v,p in views.items()})
