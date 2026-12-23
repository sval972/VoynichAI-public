"""Detect ending associations after position-dependent substitutions and layout sampling."""
from collections import Counter,defaultdict
from dataclasses import dataclass
from functools import lru_cache
import re
import string
import numpy as np
from src.statistics import ending_agreement as reader
from src.statistics import native_ending_agreement as native


@dataclass(frozen=True)
class Token:
    word: str
    sentence: int
    index: int


def historical(raw,owned):
    stream=[]
    groups=defaultdict(list)
    seen=set()
    drops=Counter()
    for i,(comments,rows) in enumerate(reader.sentences(raw)):
        sid,=[s[12:] for s in comments if s.startswith("# sent_id = ")]
        assert sid not in seen
        seen.add(sid)
        parsed,dispositions=reader.eligible(rows)
        drops.update(r[2] for r in dispositions)
        tokens=[Token(t[1],i,t[0]) for t in parsed]
        stream.extend(tokens)
        groups[i//100].extend(make_edges(tokens[1:],sid))
    if not owned:
        assert (len(seen),len(stream))==reader.COUNTS["Latin"]
    return stream,groups,dict(sentences=len(seen),tokens=len(stream),dispositions=dict(drops))


def make_edges(tokens,line):
    edges=[]
    for j,(a,b) in enumerate(zip(tokens,tokens[1:])):
        if (a.sentence!=b.sentence or a.index+1!=b.index or len(a.word)<2 or len(b.word)<3
            or abs(len(a.word)-len(b.word))==1 or reader.one_edit(a.word,b.word)):
            continue
        edges.append(reader.Edge(line,a.word,b.word,j+2==len(tokens),"","",(),(),False))
    return edges


def sort_key(identifier):
    return tuple((1,int(part)) if part.isdigit() else (0,part) for part in re.split(r"(\d+)",identifier))


def layouts(ledger,profile,split,folds):
    projected,ids,log=native.project(ledger,profile,split,folds)
    layouts={}
    for v in native.VIEWS:
        alphabet=set(string.ascii_letters+string.digits if v=="FG_FSG" else string.ascii_lowercase)
        if v=="FG_FSG":
            source=((r["group"],*r["key"],r) for r in ledger if r["disposition"]=="ACCEPT")
        else:
            source=((r["group"],r["page"],r["locus"],r) for r in profile["views"][v]["frames"])
        rows=[]
        for g,p,k,r in source:
            if (p,k)==native.MASKED:
                continue
            words=r["words"] if v=="FG_FSG" else r["text"].split(" ")
            if words and all(w and set(w)<=alphabet for w in words):
                rows.append((g,p,k,len(words)))
        assert len(rows)==log[v]["accepted_records"]
        layouts[v]=sorted(rows,key=lambda r:tuple(sort_key(k) for k in r[:3]))
    native_rows={v:{g:[e for e in es if abs(len(e.left)-len(e.word))!=1] for g,es in pp["ALL_LINES"].items()}
                 for v,pp in projected.items()}
    return layouts,native_rows,ids,log


def locations(size,required):
    count=min(12,size//required)
    starts=[]
    for i in range(count):
        a,b=i*size//count,(i+1)*size//count
        assert b-a>=required
        starts.append(a+(b-a-required)//2)
    return starts


def place(stream,start,layout):
    rows=defaultdict(list)
    offset=start
    for g,p,k,n in layout:
        end=offset+1+n
        assert end<=len(stream)
        rows[g].extend(make_edges(stream[offset+1:end],(p,k)))
        offset=end
    return rows,offset


def encoding(blocks):
    alphabet=sorted({c for edges in blocks.values() for edge in edges for w in (edge.left,edge.word) for c in w})
    index={c:i for i,c in enumerate(alphabet)}
    size=len(alphabet)
    @lru_cache(maxsize=None)
    def cipher(word):
        return "".join(alphabet[(index[c]+1+(17*len(word)+7*j)%max(1,size-1))%size] for j,c in enumerate(word))
    encrypted={}
    reverse={}
    for g,edges in blocks.items():
        converted=[]
        for e in edges:
            a,b=cipher(e.left),cipher(e.word)
            assert not reader.one_edit(a,b)
            prior=reverse.setdefault(b[:-1],e.word[:-1])
            assert prior==e.word[:-1]
            converted.append(e._replace(left=a,word=b))
        encrypted[g]=converted
    return encrypted,reverse


def measure(blocks,folds,seed,check=False):
    def score(rows,reverse=None):
        by_fold=defaultdict(list)
        for g,edges in rows.items():
            by_fold[folds[g]].extend(edges)
        output={}
        for fold in range(5):
            predict=reader.model(reader.fitting(by_fold,fold),False)
            for g in sorted(rows):
                if folds[g]!=fold:
                    continue
                stems=reader.block_result(rows[g],predict,annotated=False)["ALL"]
                if reverse is not None:
                    stems={reverse[s]:v for s,v in stems.items()}
                output[g]={"ALL":dict(sorted(stems.items()))}
        return dict(sorted(output.items()))
    records=score(blocks)
    if check:
        enc,rev=encoding(blocks)
        assert score(enc,rev)==records
    summary=reader.summary(records,("ALL",),seed)["ALL"]
    return records,summary


def paired(native_rows,known_rows,seed):
    diffs=[]
    support=[0,0]
    for g in sorted(set(native_rows)&set(known_rows)):
        values=[sum_rows(r[g]["ALL"]) for r in (native_rows,known_rows)]
        if any(v[0]==0 for v in values):
            continue
        for i,v in enumerate(values):
            support[i]+=int(v[0])
        a,b=values
        diffs.append(b[1:3]/b[0]-a[1:3]/a[0])
    n=len(diffs)
    if n<8 or min(support)<100:
        return dict(status="INSUFFICIENT_SUPPORT",groups=n,pairs=support)
    x=np.asarray(diffs)
    mean=x.mean(axis=0)
    omitted=np.vstack((mean,(x.sum(axis=0)-x)/(n-1)))
    boot=np.random.default_rng(seed).integers(n,size=(2000,n))
    ci=np.quantile(x[boot].mean(axis=1),[.025,.975],axis=0)
    success=bool((omitted.min(axis=0)>.05).all() and (ci[0]>0).all())
    return dict(status="LATIN_AHEAD" if success else "UNRESOLVED",groups=n,pairs=support,
                means=mean.tolist(),omission_low=omitted.min(axis=0).tolist(),interval=ci.tolist())


def sum_rows(stems):
    return np.asarray(list(stems.values())).sum(axis=0) if stems else np.zeros(4)


def decision(baseline,native_result,panels):
    eligible=[p for p in panels if p["status"]!="INSUFFICIENT_SUPPORT"]
    positives=sum(p["status"]=="ENDING_ASSIGNMENT_RECOVERED" for p in panels)
    total=len(panels)
    if baseline["status"]!="ENDING_ASSIGNMENT_RECOVERED":
        status="FULL_LATIN_BASELINE_UNESTABLISHED"
    elif total<8 or len(eligible)<8 or native_result["status"]=="INSUFFICIENT_SUPPORT":
        status="INADEQUATE_COMPARATIVE_SUPPORT"
    elif positives>=.75*total and native_result["status"]!="ENDING_ASSIGNMENT_RECOVERED":
        status="FREQUENT_LATIN_DETECTION_NATIVE_NONPASS"
    elif positives<=.25*total:
        status="INFREQUENT_LATIN_DETECTION"
    elif positives>=.75*total:
        status="FREQUENT_LATIN_AND_NATIVE_DETECTION"
    else:
        status="MIXED_LATIN_DETECTION"
    return dict(status=status,panels=total,supported=len(eligible),detections=positives)
