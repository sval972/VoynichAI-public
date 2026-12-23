"""Only the original decoded-space segments. Export counts, never word identities."""
from collections import Counter
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path
import sys

from tools import decoded_practice_spaces as space

OUT=Path("results/preparation/phase1/exposed_corroboration_capacity")
NO_BREAK={"adjacent","punctuation_without_space"}


def pinned(path, digest):
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==digest
    return json.loads(raw)


def words(text, labels):
    assert len(labels)+1==len(text)
    boundaries=[i+1 for i,label in enumerate(labels) if label=="whitespace"]
    items=[text[a:b] for a,b in pairwise(boundaries)
           if b-a>=4 and all(x in NO_BREAK for x in labels[a:b-1])]
    # Independent scan: ambiguity invalidates the current run until a real opening space.
    checked=[]
    start=None
    for i,g in enumerate(labels):
        if g=="whitespace":
            if start is not None and i+1-start>=4: checked.append(text[start:i+1])
            start=i+1
        elif g not in NO_BREAK:
            start=None
    assert checked==items
    return Counter(items)


def tally(tokens, own, other):
    selections={"eligible":set(tokens),"own":set(tokens)&own,"other":set(tokens)&other,
                "both":set(tokens)&own&other,"own_only":(set(tokens)&own)-other}
    out={k:[sum(tokens[x] for x in types),len(types)] for k,types in selections.items()}
    for i in (0,1):
        assert out["own"][i]==out["own_only"][i]+out["both"][i]
    return out


def fixture():
    sample="edge xxxx a.bc.d xxxx foo xx\nz wwww end"
    assert words(*space.projection(sample))==Counter({"xxxx":2,"abcd":1,"wwww":1})
    for segment in ("xxxx end","start xxxx"," x!œx "):
        assert not words(*space.projection(segment))
    counts=tally(Counter({"xxxx":2,"abcd":1,"wwww":1}),{"xxxx","wwww"},{"wwww","abcd"})
    assert counts=={"eligible":[4,3],"own":[3,2],"other":[2,2],"both":[1,1],"own_only":[2,1]}


def calculate():
    c=space.c
    alloc=pinned(c.OUT/"allocation.json","da4d468a720699f214890e5d9f8ef6f3e9ad9daedae75e50e7174abd56c324e3")["addresses"]
    refs=pinned(c.BOX/"reference.json","cff27136a2b71f06218851dbdfa5dc8a7c75c2018f7dd7f99a683eebc128999c")
    truth=pinned(c.BOX/"practice_key.json","4cb1cd89db5d642606103aab115621b780916ac6512a0133acde670370529613")
    assert sha256(Path(space.__file__).read_bytes()).hexdigest()=="192b267cb00b1028daba5dd2dae80e34557d7f7070f57db17922423cc55bbff1"
    records={r["author"]:r for r in c.load(c.ROOT/"receipt.json") if r["author"] in ("Livy","Voltaire","Guizot","Sallust")}
    lex={}
    ref_counts={}
    for lang,name in (("F","Voltaire"),("L","Livy")):
        addresses=[s for t in alloc[name][:12] for s in t]
        targets=[s for t in refs[lang][:12] for s in t]
        assert len(addresses)==len(targets)==36
        pool=Counter()
        for text,labels in space.segments(records[name],addresses,targets):
            pool.update(words(text,labels))
        lex[lang]=set(pool)
        ref_counts[name]=[pool.total(),len(pool)]
    rows=[]
    authors={}
    for name,lang,other,spaces,assessed in (("Guizot","F","L",118,572),("Sallust","L","F",91,567)):
        addresses=[t[2] for t in alloc[name]]
        targets=[]
        for i in range(4):
            h=c.key(["query",name,i,"full"])[:24]
            a,j,arm,l,gold=truth[h]
            assert (a,j,arm,l)==(name,i,"full",lang) and len(gold)==144
            targets.append("".join(chr(97+x) for x in gold))
        assert len(addresses)==len(targets)==4
        pool=Counter()
        labels_total=Counter()
        for i,(text,labels) in enumerate(space.segments(records[name],addresses,targets)):
            labels_total.update(labels)
            tokens=words(text,labels)
            pool.update(tokens)
            rows.append(dict(author=name,suffix=i,counts=tally(tokens,lex[lang],lex[other])))
        assert labels_total["whitespace"]==spaces and sum(labels_total[k] for k in NO_BREAK|{"whitespace"})==assessed
        authors[name]=dict(counts=tally(pool,lex[lang],lex[other]),
                           qualifying=sum(r["counts"]["own_only"][1]>=2 for r in rows if r["author"]==name))
    return dict(references=ref_counts,rows=rows,authors=authors,passed=all(a["qualifying"]>=3 for a in authors.values()))


if __name__=="__main__":
    fixture()
    if sys.argv[1:]==["fixture"]: print("invented word and category count checks passed")
    elif sys.argv[1:]==["count"]:
        OUT.mkdir(parents=True,exist_ok=False)
        result=calculate()
        with (OUT/"counts.json").open("x") as f: json.dump(result,f,indent=2)
        print(json.dumps(result))
    else: raise SystemExit("expected fixture or count")
