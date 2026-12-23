"""Construct alternative divisions and novel-word witnesses from released Hand 2 only."""
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path

from tools.hand2_capacity import constructions, expand, verify

OUT=Path("results/feasibility/hand2_capacity")
CAPACITY=44


def reserve(stocks, width):
    padded=[r|{""} for r in stocks]
    if any(len(r)>width for r in padded):
        raise ValueError("empty partners cannot be reserved")
    return padded, [width-len(r) for r in padded]


def full(stocks,assign):
    return dict(stocks=[sorted(r) for r in stocks],assignments=assign)


def prescribed(stocks, choices, replacements, counts, width):
    assert len(replacements)<=width-max(map(len,stocks))
    assert replacements.keys()<=choices.keys()
    roles=[set(r) for r in stocks]
    used={**choices}
    for w,(i,j) in replacements.items():
        assert 0<=i<=j<=len(w)
        parts=[w[:i],w[i:j],w[j:]]
        used[w]=parts
        for bank,p in zip(roles,parts,strict=True):
            bank.add(p)
    assert max(map(len,roles))<=width
    verify(roles,used,counts)
    return full(roles,used)


def batch(stocks,choices,counts,novel,width):
    roles,slots=reserve(stocks,width)
    assert len(set(novel))==len(novel)<=sum(slots) and not set(novel)&counts.keys()
    assignments={**choices}
    free=[r for r,count in enumerate(slots) for _ in range(count)]
    for word,r in zip(novel,free):
        roles[r].add(word)
        parts=["","",""]
        parts[r]=word
        assignments[word]=parts
    assert max(map(len,roles))<=width
    verify(roles,assignments,{**counts,**dict.fromkeys(novel,1)})
    return full(roles,assignments)


def artificial_batch(length,n):
    # Two uninterpreted alphabet values rendered as two legal, non-compounding
    # literal units. Domain and order pre-specified, independent of word matches.
    result=[]
    for i in range(n):
        bits=f"{i:06b}"+"0"*(length-6)
        result.append(bits.translate(str.maketrans("01","ao")))
    return result


def main():
    covers=constructions()
    counts=covers["compound"][2]
    pool=sorted((w for w in counts if len(w)>=4),key=lambda w:(-counts[w],expand(w)))
    # All novel strings exceed the longest possible output of any original table.
    longest=max(sum(max(map(len,role)) for role in stocks) for stocks,_,_ in covers.values())
    new=artificial_batch(max(6,longest+1),33)
    summary={}
    OUT.mkdir(parents=True,exist_ok=True)
    for u,(stocks,choices,counts) in covers.items():
        k=CAPACITY-max(map(len,stocks))
        chosen=[w if u=="compound" else expand(w) for w in pool[:k]]
        _,slots=reserve(stocks,CAPACITY)
        a={w:(1,2) for w in chosen}
        b={w:(len(w)-2,len(w)-1) for w in chosen}
        paths={"A":prescribed(stocks,choices,a,counts,CAPACITY),
               "B":prescribed(stocks,choices,b,counts,CAPACITY),
               "novel":batch(stocks,choices,counts,new[:sum(slots)],CAPACITY)}
        payload=dict(unit=u,counts=counts,selected=chosen,novel=new[:sum(slots)],witnesses=paths)
        raw=gzip.compress(json.dumps(payload,sort_keys=True,separators=(",",":")).encode(),mtime=0)
        dest=OUT/(u+".json.gz")
        if dest.exists():assert dest.read_bytes()==raw
        else:dest.write_bytes(raw)
        first=chosen[0]
        summary[u]=dict(initial_sizes=list(map(len,stocks)),initial_empty=["" in r for r in stocks],
            free_recuts=k,free_novel_slots=slots,novel_count=sum(slots),selected_occurrences=sum(counts[w] for w in chosen),
            first=dict(word=first,tokens=counts[first],A=paths["A"]["assignments"][first],B=paths["B"]["assignments"][first]),
            final_role_sizes={n:list(map(len,v["stocks"])) for n,v in paths.items()},
            original_max_output=sum(max(map(len,r)) for r in stocks),novel_length=len(new[0]),
            sha256=hashlib.sha256(raw).hexdigest())
    (OUT/"summary.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n")
    print(json.dumps(summary))


if __name__=="__main__":
    main()
