"""Choose a compatible source spelling prospectively and audit attested alternatives."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import pairwise
from math import prod
from src.statistics import unanchored_reading_code as reading
from src.statistics.inverse_recording_units import fixed_codes

CAP = 4096
MODELS = ("short", "long", "width", "unigram", "transition")


def paths(code, target, backward=False):
    if any(not any(cell) for cell in code.values()):
        return None
    if backward:
        code={s:tuple(t[::-1] for t in row) for s,row in code.items()}
        target=tuple(t[::-1] for t in target)
    @lru_cache(maxsize=None)
    def visit(pos):
        if pos==tuple(map(len,target)):
            return [""]
        result=[]
        for c,row in code.items():
            if all(t.startswith(piece,i) for t,i,piece in zip(target,pos,row)):
                nxt=tuple(i+len(piece) for i,piece in zip(pos,row))
                tails=visit(nxt)
                if tails is None or len(result)+len(tails)>CAP:
                    return None
                result.extend(c+w for w in tails)
        return result
    out=visit(tuple(0 for _ in target))
    return None if out is None else sorted(w[::-1] if backward else w for w in out)


class SourceModel:
    def __init__(self, words):
        self.mass=Counter()
        self.transitions=defaultdict(Counter)
        for w,n in words.items():
            self.mass.update({c:q*n for c,q in Counter(w+"$").items()})
            for a,b in pairwise("^"+w+"$"):
                self.transitions[a][b]+=n
        self.total=sum(self.mass.values())+len(self.mass)+1
        self.row_totals={c:sum(v.values()) for c,v in self.transitions.items()}

    @lru_cache(maxsize=1024)
    def probability(self,a,b):
        base=Fraction(self.mass[b]+1,self.total)
        return base,(self.transitions[a][b]+8*base)/(self.row_totals.get(a,0)+8)

    @lru_cache(maxsize=8192)
    def scores(self,w):
        steps=[self.probability(a,b) for a,b in pairwise("^"+w+"$")]
        return prod(x for x,_ in steps),prod(y for _,y in steps)


def scores(options, target, model, widths):
    candidates={}
    for w in options:
        candidates[w]=(-len(w),len(w),widths[len(w)],*model.scores(w))
    maxima=[max(column) for column in zip(*candidates.values())]
    return [[w for w,val in candidates.items() if val[i]==top] for i,top in enumerate(maxima)]


def fold_queries(books,folds,fold,audit):
    code=fixed_codes(books,folds,fold,audit)
    fg=books["FG_FSG"]
    fitting=Counter(w for k,ws in fg.items() if folds[k[0]]!=fold for w in ws)
    model=SourceModel(fitting)
    rows=[]
    for view,vt in [("ZL_EVA",("ZL_EVA",)),("IT_EVA",("IT_EVA",)),("JOINT",reading.VIEWS)]:
        common=sorted(set.intersection(*(set(code[v]) for v in vt)))
        table={s:tuple(code[v][s] for v in vt) for s in common}
        known=[{w for k,ws in books[v].items() if folds[k[0]]!=fold for w in ws} for v in vt]
        widths=defaultdict(Counter)
        global_width=Counter()
        attested=defaultdict(set)
        matched=[]
        for k,ws in sorted(fg.items()):
            if not all(k in books[v] and len(books[v][k])==len(ws) for v in vt):continue
            for i,w in enumerate(ws):
                t=tuple(books[v][k][i] for v in vt)
                if folds[k[0]]!=fold:
                    widths[tuple(map(len,t))][len(w)]+=1
                    global_width[len(w)]+=1
                    attested[t].add(w)
                else:
                    matched.append((k,i,w,t))
        @lru_cache(maxsize=None)
        def predict(t):
            opts=paths(table,t)
            if audit:
                assert opts==paths(table,t,True)
            if not opts:return opts,[]
            return opts,scores(opts,t,model,widths.get(tuple(map(len,t)),global_width))
        for key,i,w,t in matched:
            opts,guesses=predict(t)
            exact=all(c in table for c in w) and all("".join(table[c][j] for c in w)==s for j,s in enumerate(t))
            if opts is not None:assert (w in opts)==exact
            fresh=w not in fitting and all(s not in seen for s,seen in zip(t,known))
            r=dict(view=view,key=key,rank=i,w=w,t=t,exact=exact,fresh=fresh,n=None if opts is None else len(opts))
            if opts and len(opts)>1 and exact:
                r["earned"]=[(int(w in g),len(g)) for g in guesses]
                r["attested_source"]=any(x!=w and x in fitting for x in opts)
                r["attested_pair"]=any(x!=w and x in attested[t] for x in opts)
            rows.append(r)
        predict.cache_clear()
    return rows


def summarize(rows):
    result={}
    for view in ("ZL_EVA","IT_EVA","JOINT"):
        for fresh in (False,True):
            events=[r for r in rows if r["view"]==view and (not fresh or r["fresh"])]
            cases=[r for r in events if "earned" in r]
            groups=defaultdict(list)
            for r in cases:groups[r["key"][0]].append(r)
            bygroup={g:[float(sum(Fraction(*r["earned"][i]) for r in rs)/len(rs))
                        for i in range(len(MODELS))] for g,rs in groups.items()}
            def means(skip):
                a=[v for g,v in bygroup.items() if g!=skip]
                return [sum(col)/len(a) for col in zip(*a)] if a else []
            mean=means(None)
            projections=[m for skip in [None,*groups] if (m:=means(skip))]
            floor=min((m[-1] for m in projections),default=None)
            gain=min((m[-1]-max(m[:-1]) for m in projections),default=None)
            types=len({r["w"] for r in cases})
            success=len(cases)>=30 and types>=20 and len(groups)>=8 and floor>.60 and gain>.05
            repeated=defaultdict(lambda:defaultdict(set))
            for r in events:
                if r["exact"]:
                    repeated[tuple(r["t"])][r["w"]].add(tuple(r["key"]))
            conflicts={}
            for t,spellings in repeated.items():
                if len(spellings)>1 and len(set.union(*spellings.values()))>1:
                    conflicts[t]=spellings
            result[view+("/UNSEEN" if fresh else "/ALL")]=dict(
                events=len(events),censored=sum(r["n"] is None for r in events),cases=len(cases),types=types,
                groups=len(groups),mean=mean,least_accuracy=floor,least_gain=gain,passes=success,
                other_word_in_training=sum(r["attested_source"] for r in cases),
                other_pair_in_training=sum(r["attested_pair"] for r in cases),conflicting_targets=len(conflicts),
                cross_group_conflicting_targets=sum(len({k[0] for locs in sp.values() for k in locs})>1
                                                   for sp in conflicts.values()))
    return result
