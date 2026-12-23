"""Groupwise scores, independent-face assignments and full simulated panels."""
from hashlib import sha256
from math import fsum
from random import Random
import string
import numpy as np
from src.statistics import leaf_word_generation as law

REPLICATES=99


def seed(label):
    return int.from_bytes(sha256(label.encode()).digest()[:8],"big")


def stratum(books,names,view,audit,checkpoint,replicates=REPLICATES):
    background=(w for (g,s),rows in books.items() if g not in names for row in rows for w in row)
    alphabet=string.ascii_letters+string.digits if view=="FG_FSG" else string.ascii_lowercase
    base=law.Background(background,alphabet)
    donors={g:law.Stock(w for row in books[g,"r"] for w in row) for g in names}
    result={}
    for leaf in names:
        rows=books[leaf,"v"]
        targets=[w for row in rows for w in row]
        sizes=list(map(len,rows))
        scores={g:law.evidence(base,d,targets,audit) for g,d in donors.items()}
        matched=donors[leaf]
        native=law.diagnostics(rows,base,matched,audit)
        generated={}
        for name in law.MODELS:
            counts=[]
            hashes=[]
            for rep in range(replicates):
                rng=Random(seed(f"E2271/{view}/{leaf}/{name}/{rep}"))
                sample=law.generate(base,matched,sizes,name,rng)
                hashes.append(sha256("\n".join(" ".join(words) for words in sample).encode()).hexdigest())
                c=law.diagnostics(sample,base,matched,audit)
                assert c[5:]==native[5:]
                counts.append(c[:5])
            generated[name]=dict(counts=counts,corpus_hashes=hashes)
        result[leaf]=dict(background_tokens=base.n,background_types=len(base.counts),recto_tokens=matched.n,
            scores=scores,native=native,generated=generated)
        checkpoint(leaf,result[leaf])
    return result


def deltas(data,names,k):
    output=[]
    for leaf in names:
        scores=data[leaf]["scores"]
        correct=scores[leaf][k]
        other=fsum(scores[wrong][k] for wrong in names if wrong!=leaf)/(len(names)-1)
        output.append((correct,correct-other))
    return output


def compare(panels,view,k):
    full=[x for data in panels for x in deltas(data,list(data),k)]
    if not full:return dict(status="INSUFFICIENT_SUPPORT")
    groups=sorted(g for d in panels for g in d)
    def center(z):
        return [fsum(v[i] for v in z)/len(z) for i in (0,1)]
    means=center(full)
    cases=[means]
    for omitted in groups:
        trial=[]
        for panel in panels:
            names=[g for g in panel if g!=omitted]
            if len(names)>1:trial.extend(deltas(panel,names,k))
        if trial:cases.append(center(trial))
    rng=np.random.default_rng(seed("E2271/placement/"+view))
    null=np.zeros(1999)
    for d in panels:
        ns=list(d)
        cells=np.array([[d[g]["scores"][s][k] for s in ns] for g in ns])
        for j in range(len(null)):
            null[j]+=cells[np.arange(len(ns)),rng.permutation(len(ns))].sum()
    # Ties in the statistic are common for the identity assignment.
    p=(1+np.count_nonzero(null>=len(full)*means[0]-1e-10))/(len(null)+1)
    lower=[min(v[i] for v in cases) for i in (0,1)]
    upper=[max(v[i] for v in cases) for i in (0,1)]
    if len(groups)<8 or len(panels)<3:status="INSUFFICIENT_SUPPORT"
    elif lower[0]>.01 and lower[1]>.01 and p<=.025:status="PREDICTIVE_AND_LEAF_SPECIFIC"
    elif lower[0]>.01:status="PREDICTIVE_SPECIFICITY_OPEN"
    elif lower[1]>.01 and p<=.025:status="SPECIFIC_ABSOLUTE_GAIN_OPEN"
    else:status="UNRESOLVED_OR_SMALL"
    return dict(status=status,leaves=len(groups),strata=len(panels),gain=means[0],specificity=means[1],
                omission_min=lower,omission_max=upper,upper_tail=float(p))


def summary(panels,view):
    rows=[r for p in panels for r in p.values()]
    if not rows:return dict(status="INSUFFICIENT_SUPPORT")
    observed=np.zeros(5)
    num=len(rows[0]["generated"]["BASE"]["counts"])
    generated={k:np.zeros((num,5)) for k in law.MODELS}
    for r in rows:
        obs=r["native"]
        denom=np.array([obs[5],obs[5],obs[6],obs[6],obs[7]])
        observed+=np.array(obs[:5])/denom
        for k in law.MODELS:
            generated[k]+=np.array(r["generated"][k]["counts"])/denom
    observed/=len(rows)
    adequacy={}
    lo=int(.025*(num-1))
    for k,a in generated.items():
        values=np.sort(a/len(rows),axis=0)
        low,high=values[lo],values[-1-lo]
        covers=(low-1e-12<=observed)&(observed<=high+1e-12)
        adequacy[k]=dict(low=low.tolist(),high=high.tolist(),covers=covers.tolist(),all_five=bool(covers.all()))
    base_loss=-fsum(p[g]["scores"][g][0] for p in panels for g in p)/len(rows)
    return dict(shape=compare(panels,view,1),interior=compare(panels,view,2),
                background_bits_per_word=base_loss,observed=observed.tolist(),adequacy=adequacy,leaves=len(rows),
                verso_words=sum(r["native"][5] for r in rows),replicates=num)
