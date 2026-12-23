"""Headword-labeled capacity and held-block scores for a one-letter dictionary."""
from collections import Counter, defaultdict
from itertools import combinations

from src.statistics import canonical_families as star
from src.statistics import lemma_control as earlier


def labeled_edges(tokens,audit):
    same=Counter()
    different=Counter()
    if audit:
        for first,second in combinations(tokens,2):
            a,b=sorted((first,second),key=lambda t:len(t[1]))
            if earlier.insertion(a[1],b[1]):
                target=same if a[2]==b[2] else different
                target[a[1],b[1]]+=1
    else:
        forms=defaultdict(Counter)
        for _,form,lemma,_,_ in tokens:
            forms[form][lemma]+=1
        for long,labels in forms.items():
            for short in {long[:i]+long[i+1:] for i in range(len(long))} & forms.keys():
                p=sum(n*forms[short][lemma] for lemma,n in labels.items())
                total=sum(labels.values())*sum(forms[short].values())
                if p:same[short,long]+=p
                if total>p:different[short,long]+=total-p
    return [[a,b,same[a,b],different[a,b]] for a,b in sorted(same.keys()|different.keys())]


def labeled_sentences(raw,audit):
    result=[]
    seen=set()
    for i,(comments,rows) in enumerate(earlier.sentences(raw)):
        ids=[s[12:] for s in comments if s.startswith("# sent_id = ")]
        assert len(ids)==1 and ids[0] not in seen and rows
        seen.add(ids[0])
        tokens,dispositions=earlier.eligible(rows)
        result.append(dict(ordinal=i,source_id=ids[0],block=i//100,dispositions=dispositions,
                           edges=labeled_edges(tokens,audit)))
    assert result
    return result


def counts(sentences):
    blocks={}
    dispositions=Counter()
    ids=set()
    for i,row in enumerate(sentences):
        assert i==row["ordinal"] and row["block"]==i//100 and row["source_id"] not in ids
        ids.add(row["source_id"])
        dispositions.update(x[2] for x in row["dispositions"])
        positive,negative=blocks.setdefault(i//100,(Counter(),Counter()))
        seen=set()
        for a,b,p,n in row["edges"]:
            key=(a,b)
            assert key not in seen and earlier.insertion(a,b) and min(p,n)>=0 and p+n>0
            seen.add(key)
            if p:positive[key]+=p
            if n:negative[key]+=n
    return blocks,dict(dispositions)


def combined(blocks):
    p,n=Counter(),Counter()
    for pos,neg in blocks:
        p.update(pos)
        n.update(neg)
    return p,n


def predict_dictionary(edge,mapping):
    a,b=edge
    return mapping.get(a,a)==mapping.get(b,b)


def confusion(pos,neg,accept):
    tp=sum(n for e,n in pos.items() if accept(e))
    fp=sum(n for e,n in neg.items() if accept(e))
    p,n=sum(pos.values()),sum(neg.values())
    return dict(tp=tp,fn=p-tp,fp=fp,tn=n-fp,balanced_numerator=tp*n+(n-fp)*p,
                balanced_denominator=2*p*n)


def fit(pos,neg,audit):
    p,n=sum(pos.values()),sum(neg.values())
    assert min(p,n)>0
    edges=pos.keys()|neg.keys()
    gains=Counter({e:pos[e]*n-neg[e]*p for e in edges if pos[e]*n>neg[e]*p})
    certified=star.case(gains,audit)
    mapping={x:y for part in certified["components"] for x,y in part["mapping"].items()}
    lookup=confusion(pos,neg,gains.__contains__)
    found=confusion(pos,neg,lambda e:predict_dictionary(e,mapping))
    assert lookup["balanced_numerator"]==p*n+sum(gains.values())
    assert found["balanced_numerator"]==lookup["balanced_numerator"]-certified["upper"]
    assert not any(predict_dictionary(e,mapping) for e in edges if e not in gains)
    poscert=star.case(pos,audit)
    posmap={x:y for part in poscert["components"] for x,y in part["mapping"].items()}
    posfound=confusion(pos,neg,lambda e:predict_dictionary(e,posmap))
    assert posfound["fn"]==poscert["upper"]
    report=dict(positive=p,negative=n,edge_count=len(edges),mixed_label_edges=sum(e in neg for e in pos),
                unrestricted=lookup,constructed=found,price_lower=certified["lower"],
                price_upper=certified["upper"],price_denominator=2*p*n,balanced_certificate=certified,
                positive_only=posfound,positive_loss_lower=poscert["lower"],positive_loss_upper=poscert["upper"],
                positive_certificate=poscert)
    return report,gains,mapping


def decide(cases):
    if all(20*c["price_lower"]>c["price_denominator"] for c in cases):
        price="CONSISTENCY_COST_OVER_FIVE_POINTS"
    elif all(20*c["price_upper"]<=c["price_denominator"] for c in cases):
        price="CONSISTENCY_COST_AT_MOST_FIVE_POINTS"
    else:price="UNRESOLVED_CONSISTENCY_COST"
    if all(10*c["positive_loss_lower"]>c["positive"] for c in cases):
        sensitivity="NINETY_PERCENT_SENSITIVITY_EXCLUDED"
    elif all(10*c["positive_loss_upper"]<=c["positive"] for c in cases):
        sensitivity="NINETY_PERCENT_SENSITIVITY_CONSTRUCTIBLE"
    else:sensitivity="UNRESOLVED_NINETY_PERCENT_SENSITIVITY"
    return price,sensitivity


def evaluate(sentences,audit,checkpoint):
    blocks,mask_counts=counts(sentences)
    ids=sorted(blocks)
    pos,neg=combined(blocks.values())
    p,n=sum(pos.values()),sum(neg.values())
    bp=sum(bool(b[0]) for b in blocks.values())
    bn=sum(bool(b[1]) for b in blocks.values())
    support=dict(positive=p,negative=n,positive_blocks=bp,negative_blocks=bn,
                 distinct_edges=len(pos.keys()|neg.keys()),blocks=len(ids),sentences=len(sentences))
    base=dict(support=support,disposition=mask_counts)
    if min(p,n)<100 or min(bp,bn)<10 or support["distinct_edges"]<50 or any(
            sum(s.values())==p or sum(d.values())==n for s,d in blocks.values()):
        return dict(**base,outcome="INSUFFICIENT_ANNOTATED_GRAPH_SUPPORT")
    full,_,_=fit(pos,neg,audit)
    checkpoint("FULL")
    omissions={}
    for b in ids:
        omitted,_,_=fit(pos-blocks[b][0],neg-blocks[b][1],audit)
        omissions[str(b)]=omitted
        checkpoint("omit"+str(b))
    price,sensitivity=decide([full,*omissions.values()])
    folds={}
    for k in range(5):
        held=[b for b in ids if (5*b)//len(ids)==k]
        observed_pos,observed_neg=combined(blocks[b] for b in held)
        training_pos,training_neg=pos-observed_pos,neg-observed_neg
        if not training_pos or not training_neg:
            folds[str(k)]=dict(held_blocks=held,status="MISSING_TRAIN_CLASS")
            continue
        _,gains,mapping=fit(training_pos,training_neg,audit)
        known=training_pos.keys()|training_neg.keys()
        folds[str(k)]=dict(held_blocks=held,lookup=confusion(observed_pos,observed_neg,gains.__contains__),
                           dictionary=confusion(observed_pos,observed_neg,lambda e:predict_dictionary(e,mapping)),
                           unseen_positive=sum(w for e,w in observed_pos.items() if e not in known),
                           unseen_negative=sum(w for e,w in observed_neg.items() if e not in known),
                           status="ASSESSED" if observed_pos and observed_neg else "MISSING_HELD_CLASS")
        checkpoint("fold"+str(k))
    return dict(**base,outcome=price,positive_only_outcome=sensitivity,full=full,
                omissions=omissions,folds=folds)
