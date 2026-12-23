"""Known-language radius calibration across named books and unseen external works."""
from collections import Counter,defaultdict
from fractions import Fraction
from src.statistics.genre_line_calibration import histograms,impose,distance,mean,locations

LANGS=("Arabic","Latin")
BOOKS=("GEN","EXO")
EXTERNAL={"MED":"Arabic","ITTB":"Latin","GOTHIC":"absent"}


def evaluate(matrix,names):
    index=defaultdict(list)
    for i,name in enumerate(names):
        index[name].append(i)
    def score(i,lang,books):
        return mean([mean([matrix[i][j] for j in index[lang+"_"+b]]) for b in books])
    calibrators=[]
    ranks=Counter()
    radii={lang:Fraction(0) for lang in LANGS}
    for lang in LANGS:
        for b in BOOKS:
            name=lang+"_"+b
            other=[book for book in BOOKS if book!=b]
            for i in index[name]:
                ds={l:score(i,l,other) for l in LANGS}
                ranks[name]+=int(all(ds[lang]<val for l,val in ds.items() if l!=lang))
                radii[lang]=max(radii[lang],ds[lang])
                calibrators.append((i,ds))
    tests={}
    per_class={}
    for source,truth in EXTERNAL.items():
        records=[]
        for i in index[source]:
            ds={l:score(i,l,BOOKS) for l in LANGS}
            tests[i]=ds
            admitted=[l for l in LANGS if ds[l]<=radii[l]]
            records.append((truth in ds and all(ds[truth]<d for l,d in ds.items() if l!=truth),
                            admitted==[truth],bool(admitted),len(admitted)==2))
        per_class[source]=dict(n=len(records),nearest_correct=sum(r[0] for r in records),
                               accepted_correct=sum(r[1] for r in records),any_eligible=sum(r[2] for r in records),
                               ambiguous=sum(r[3] for r in records))
    ceiling={}
    for l in LANGS:
        negatives=[ds[l] for i,ds in tests.items() if EXTERNAL[names[i]]!=l]
        positives=[ds[l] for i,ds in tests.items() if EXTERNAL[names[i]]==l]
        limit=min(negatives)
        ceiling[l]=dict(positive=len(positives),negative=len(negatives),max_zero_false_eligible=sum(d<limit for d in positives),
                        first_negative=[limit.numerator,limit.denominator])
    adequate=all(len(index[l+"_"+b])>=2 and 3*ranks[l+"_"+b]>=2*len(index[l+"_"+b]) for l in LANGS for b in BOOKS)
    for source in ("MED","ITTB"):
        r=per_class[source]
        adequate &= r["n"]>=8 and 5*r["accepted_correct"]>=4*r["n"]
    adequate &= per_class["GOTHIC"]["n"]>=6 and per_class["GOTHIC"]["any_eligible"]==0
    return dict(calibration_correct=dict(ranks),counts={k:len(v) for k,v in index.items()},
                radii={k:[v.numerator,v.denominator] for k,v in radii.items()},challenge=per_class,
                zero_false_per_class_ceiling=ceiling,passes=bool(adequate),
                distances=[(i,{l:[v.numerator,v.denominator] for l,v in ds.items()}) for i,ds in calibrators+list(tests.items())])


def assess(lengths,streams,audit):
    labels=[]
    cats=[]
    starts={}
    for name,ws in streams.items():
        starts[name]=locations(len(ws),sum(lengths)+len(lengths))
        for start in starts[name]:
            cats.append(histograms(impose(ws,start,lengths,audit),audit))
            labels.append(name)
    result={}
    for mode in ("ORDERED","BAG"):
        matrix=[[distance(a[mode],b[mode],audit) for b in cats] for a in cats]
        result[mode]=dict(matrix=matrix,assessment=evaluate(matrix,labels))
    return dict(labels=labels,starts=starts,results=result)
