"""Predict a fixed number of recorded junction marks on each held page."""
from collections import Counter, defaultdict
from itertools import groupby
from math import exp, fsum, log, log1p, sqrt
from random import Random
from statistics import mean

SLOPES = (.5, 1., 2., 4.)
MODELS = ("FLAT", "WIDTH", "WORD", "BOTH")
CONTRASTS = (("WIDTH","FLAT"),("WORD","FLAT"),("BOTH","WIDTH"),("BOTH","WORD"))


def addlog(a,b):
    if a == float("-inf"): return b
    if b == float("-inf"): return a
    return max(a,b) + log1p(exp(-abs(a-b)))


def log_partition(weights, count, audit):
    # Complementary elementary symmetric polynomial gives an independent sum.
    if audit:
        return fsum(weights) + log_partition([-x for x in reversed(weights)],len(weights)-count,False)
    row = [0.] + [float("-inf")]*count
    for x in weights:
        for k in range(count,0,-1):
            row[k] = addlog(row[k],row[k-1]+x)
    return row[count]


def score_page(rows, train_words, totals, audit):
    labels = [r[1] for r in rows]
    m = sum(labels)
    assert 0 < m < len(rows)
    lengths = [r[2] for r in rows]
    center = mean(lengths)
    sd = max(1., sqrt(mean((v-center)**2 for v in lengths)))
    widths = [(center-v)/sd for v in lengths]
    prior = (totals[1]+.5)/(sum(totals)+1)
    word_odds=[]
    known=0
    for _,_,_,word in rows:
        counts=train_words.get(word,(0,0))
        known += int(sum(counts)>0)
        word_odds.append(log((counts[1]+8*prior)/(counts[0]+8*(1-prior))))
    scores={}
    for model in MODELS:
        use_width = model in ("WIDTH","BOTH")
        use_word = model in ("WORD","BOTH")
        terms=[]
        for slope in SLOPES if use_width else (0.,):
            weights=[slope*w + (lex if use_word else 0.) for w,lex in zip(widths,word_odds,strict=True)]
            logz=log_partition(weights,m,audit)
            terms.append(fsum(w for w,y in zip(weights,labels,strict=True) if y)-logz)
        best=max(terms)
        scores[model]=round((best+log(fsum(exp(t-best) for t in terms)/len(terms)))/log(2),9)
    # Rankings of WIDTH and WORD do not depend on the unknown slope. Split tied
    # last available places uniformly. These descriptive calls use no labels.
    def expected_hits(scores):
        taken=0
        hits=0.
        for _,pairs in groupby(sorted(zip(scores,labels),reverse=True),key=lambda r:r[0]):
            block=list(pairs)
            slots=min(m-taken,len(block))
            hits+=slots*sum(y for _,y in block)/len(block)
            taken+=slots
            if taken==m:break
        return round(hits,9)
    return dict(n=len(rows),marked=m,minority=min(m,len(rows)-m),known_words=known,
                bits=scores,hits=dict(WIDTH=expected_hits(widths),WORD=expected_hits(word_odds),
                                      FLAT=round(m*m/len(rows),9)))


def panel(book, roster, index, audit):
    pages=defaultdict(list)
    for loc in sorted(roster):
        g,p,_,marked,word,*_=book[loc]
        pages[g,p].append((loc,marked,sum(book[loc][index].values()),word))
    result={}
    for (group,page),rows in pages.items():
        if len({r[1] for r in rows})<2:
            continue
        stock=defaultdict(lambda:[0,0])
        totals=[0,0]
        for (other,_),fit in pages.items():
            if other!=group:
                for _,marked,_,word in fit:
                    stock[word][int(marked)]+=1
                    totals[int(marked)]+=1
        result[page]=dict(group=group,**score_page(rows,stock,totals,audit))
    return result


def summarize(pages):
    groups=defaultdict(list)
    for r in pages.values():groups[r["group"]].append(r)
    minority=sum(r["minority"] for r in pages.values())
    result=dict(pages=len(pages),groups=len(groups),rows=sum(r["n"] for r in pages.values()),minority=minority,
                marked=sum(r["marked"] for r in pages.values()),known_words=sum(r["known_words"] for r in pages.values()),
                hits={m:sum(r["hits"][m] for r in pages.values()) for m in ("FLAT","WIDTH","WORD")},contrasts={})
    for a,b in CONTRASTS:
        values=[sum(r["bits"][a]-r["bits"][b] for r in rows)/sum(r["minority"] for r in rows) for rows in groups.values()]
        if len(values)<2:continue
        point=mean(values)
        deletions=[(sum(values)-x)/(len(values)-1) for x in values]
        rng=Random(2351000)
        draws=sorted(mean(rng.choices(values,k=len(values))) for _ in range(2000))
        margin=.25 if b=="FLAT" else .10
        enough=len(groups)>=8 and minority>=25
        status="UNASSESSABLE" if not enough else ("GAIN" if min([point,*deletions])>margin and draws[49]>0 else
               "LOSS" if max([point,*deletions]) < -margin and draws[1949]<0 else "OPEN")
        result["contrasts"][a+"-"+b]=dict(point=point,interval=[draws[49],draws[1949]],
                                          deletions=[min(deletions),max(deletions)],status=status)
    return result
