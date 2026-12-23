from hashlib import sha256
from math import fsum
from random import Random
import string
import numpy as np
from src.statistics import leaf_word_generation as marks, leaf_return_process as process
from src.statistics.leaf_word_evaluation import seed

NAMES=("STATIC","COUNT","RECENT")


def segment(words,sizes):
    index=0
    result=[]
    for n in sizes:
        result.append(words[index:index+n])
        index+=n
    assert index==len(words)
    return result


def diagnostics(words,sizes,base,donor,audit):
    d=marks.diagnostics(segment(words,sizes),base,donor,audit)
    _,near=process.labels_and_close(words)
    return [*d[:5],len(set(words)),near,*d[5:]]


def stratum(books,names,v,audit,checkpoint,replicates=99):
    alphabet=string.ascii_letters+string.digits if v=="FG_FSG" else string.ascii_lowercase
    base=marks.Background((w for (g,s),rs in books.items() if g not in names for row in rs for w in row),alphabet)
    output={}
    for g in names:
        rows=books[g,"v"]
        words=[w for row in rows for w in row]
        sizes=list(map(len,rows))
        donor=marks.Stock(w for row in books[g,"r"] for w in row)
        scores=process.score(words,base,donor,audit)
        native=diagnostics(words,sizes,base,donor,audit)
        obs,null=process.conditional(words,seed("E2272/conditional/"+v+"/"+g))
        assert scores["near"]==obs==native[6]
        generated={m:[] for m in NAMES}
        for rep in range(replicates):
            prefix=f"E2272/{v}/{g}/{rep}/"
            plan=process.innovations(len(words),base,donor,Random(seed(prefix+"births")))
            for m in NAMES:
                rng=Random(seed(prefix+m))
                if m=="STATIC":
                    sample=[process.draw_mark(base,donor,rng) for _ in words]
                else:
                    sample=process.realize(plan,m=="RECENT",rng)
                    assert process.labels_and_close(sample)[0]==plan
                digest=sha256(" ".join(sample).encode()).hexdigest()
                generated[m].append([digest,diagnostics(sample,sizes,base,donor,audit)[:7]])
        row=dict(scores=scores,native=native,conditional_near_counts=null,generated=generated)
        output[g]=row
        checkpoint(g,row)
    return output


def evaluate(rows):
    data=list(rows.values())
    usable=[r for r in data if r["scores"]["informative"]]
    if not usable:return dict(status="INSUFFICIENT_SUPPORT")
    changes=np.array([r["scores"]["recency_gain_bits"]/r["scores"]["informative"] for r in usable])
    mean=float(changes.mean())
    cases=[mean]+([(changes.sum()-x)/(len(changes)-1) for x in changes] if len(changes)>1 else [])
    count=sum(r["scores"]["informative"] for r in usable)
    rec=[r for r in data if r["scores"]["returns"]]
    obs=float(np.mean([r["scores"]["near"]/r["scores"]["returns"] for r in rec]))
    counts=np.mean([np.array(r["conditional_near_counts"])/r["scores"]["returns"] for r in rec],axis=0)
    p=(1+int(sum(counts>=obs-1e-12)))/(len(counts)+1)
    pminus=(1+int(sum(counts<=obs+1e-12)))/(len(counts)+1)
    if len(usable)<8 or count<100:status="INSUFFICIENT_SUPPORT"
    elif mean>.02 and min(cases)>0 and p<=.025:status="RECENCY_WITH_CONDITIONAL_EXCESS"
    elif mean<-.02 and max(cases)<0:status="CUMULATIVE_FREQUENCY_PREFERRED"
    else:status="SCORES_OR_TIMING_UNRESOLVED"
    observed=np.zeros(7)
    replicas=len(data[0]["generated"]["COUNT"])
    samples={m:np.zeros((replicas,7)) for m in NAMES}
    for r in data:
        x=r["native"]
        den=np.array([x[7],x[7],x[8],x[8],x[9],x[7],x[7]])
        observed+=np.array(x[:7])/den
        for m in NAMES:samples[m]+=np.array([z[1] for z in r["generated"][m]])/den
    observed/=len(data)
    adequacy={}
    lo=int(.025*(replicas-1))
    for m,a in samples.items():
        ordered=np.sort(a/len(data),axis=0)
        lower,upper=ordered[lo],ordered[-1-lo]
        covers=((lower-1e-12<=observed)&(observed<=upper+1e-12)).tolist()
        adequacy[m]=dict(low=lower.tolist(),high=upper.tolist(),covers=covers,all_seven=all(covers))
    return dict(status=status,leaves=len(usable),slots=sum(r["scores"]["words"] for r in data),informative=count,
                returns=sum(r["scores"]["returns"] for r in data),gain_per_informative=mean,
                gain_omission_range=[float(min(cases)),float(max(cases))],
                count_vs_static_bits_per_word=float(np.mean([r["scores"]["frequency_gain_bits"]/r["scores"]["words"] for r in data])),
                recent_vs_count_bits_per_word=float(np.mean([r["scores"]["recency_gain_bits"]/r["scores"]["words"] for r in data])),
                observed_close_return_share=obs,conditional_share_mean=float(counts.mean()),conditional_positive=p,
                conditional_negative=pminus,observed=observed.tolist(),adequacy=adequacy)
