"""All single transpositions on the released calibration decodings. No held input."""
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations, pairwise
from math import lcm
from string import ascii_lowercase
from tools import decoded_practice_spaces as s


def arms(language, letters, models):
    if language is None:
        rate=(models["F"][0]+models["L"][0])/2
        return {k:[rate]*(len(letters)-1) for k in ("own","global_rate","other","shifted")}
    assert language in ("F","L")
    return s.forecasts(letters,models[language],models["L" if language=="F" else "F"])


def scaled_models(models):
    unit=lcm(*(p.denominator for g,table,_ in models.values() for p in (g,*table.values())),
             ((models["F"][0]+models["L"][0])/2).denominator)
    return unit,{k:(int(unit*g),{pair:int(unit*p) for pair,p in table.items()},c)
                 for k,(g,table,c) in models.items()}


def squared(vectors,labels,unit):
    targets=[(i,unit if g=="whitespace" else 0) for i,g in enumerate(labels) if not g.startswith("ambiguous")]
    assert targets
    return {k:Fraction(sum((p[i]-y)**2 for i,y in targets),len(targets)*unit**2) for k,p in vectors.items()}


def diagnostics(rows):
    keys=rows[0].keys()
    blocks=[]
    for omit in (None,*range(len(rows))):
        use=[r for i,r in enumerate(rows) if i!=omit]
        mean={k:sum(r[k] for r in use)/len(use) for k in keys}
        blocks.append([int(mean["own"]<mean[k])-int(mean["own"]>mean[k]) for k in keys if k!="own"])
    return blocks


def fixture():
    models={"F":(Fraction(1,5),{("a","b"):Fraction(4,5)},{}),"L":(Fraction(1,3),{}, {})}
    x=list("aba")+[None]
    grades=["whitespace","ambiguous_markup","adjacent"]
    u,t=scaled_models(models)
    for lang in ("F","L",None):
        expected=arms(lang,x,models)
        if lang is None:
            assert all(set(v)=={Fraction(4,15)} for v in expected.values())
        else:
            assert squared(arms(lang,x,t),grades,u)==s.score(expected,grades)
    for a,b in combinations("abcd",2):
        swap={a:b,b:a}
        alt=[swap.get(h,h) for h in x]
        assert [swap.get(h,h) for h in alt]==x
        p=arms("F",alt,models)
        assert squared(arms("F",alt,t),grades,u)==s.score(p,grades)
        if (a,b)==("c","d"):assert p==arms("F",x,models)
        if (a,b)==("a","b"):assert p!=arms("F",x,models)


def inputs():
    c=s.c
    records={r["author"]:r for r in c.load(c.ROOT/"receipt.json") if r["author"] in ("Guizot","Sallust","Livy","Voltaire")}
    addresses=c.load(c.OUT/"allocation.json")["addresses"]
    reference=c.load(c.BOX/"reference.json")
    models={lang:s.train(s.segments(records[a],[p for t in addresses[a][:12] for p in t],
                                     [p for t in reference[lang][:12] for p in t])) for lang,a in c.MODEL.items()}
    seals=c.load(c.OUT/"practice.json")["sealed"]
    for name in ("predictions","calls"):
        assert s.sha256((c.BOX/(name+".json")).read_bytes()).hexdigest()==seals[name]
    calls=c.load(c.BOX/"calls.json")
    pred=c.load(c.BOX/"predictions.json")
    truth=c.load(c.BOX/"practice_key.json")
    commitment=c.load(s.OUT/"forecast_commitment.json")
    groups={}
    for a in ("Guizot","Sallust"):
        group=[]
        for i in range(4):
            h=c.key(["query",a,i,"full"])[:24]
            author,ordinal,arm,_,gold=truth[h]
            assert (author,ordinal,arm)==(a,i,"full")
            lang=calls[h][0]
            x=[None if z is None else chr(z+97) for z in pred[h][0]]
            p=arms(lang,x,models)
            assert c.key({k:list(map(str,v)) for k,v in p.items()})==commitment[f"{a}/{i}"]
            (_,grades),=s.segments(records[a],[addresses[a][i][2]],["".join(chr(z+97) for z in gold)])
            group.append((lang,x,grades))
        groups[a]=group
    return models,groups


def main():
    fixture()
    models,groups=inputs()
    unit,tables=scaled_models(models)
    expected=s.c.load(s.OUT/"comparison.json")["grades_and_scores"]
    results={}
    for author,group in groups.items():
        original=[arms(lang,x,tables) for lang,x,_ in group]
        original_scores=[squared(p,g,unit) for p,(_,_,g) in zip(original,group,strict=True)]
        prior=[r for r in expected if r["author"]==author]
        assert all({k:float(v) for k,v in row.items()}==r["decoded"] for row,r in zip(original_scores,prior,strict=True))
        counts=Counter(z for _,x,_ in group for z in x)
        rows=[]
        for a,b in combinations(ascii_lowercase,2):
            swap={a:b,b:a}
            scores=[]
            all_changed=graded_changed=0
            per_suffix=[]
            for (lang,x,grades),base,base_score in zip(group,original,original_scores,strict=True):
                ps=arms(lang,[swap.get(z,z) for z in x],tables)
                diffs=[i for i,(p,q) in enumerate(zip(ps["own"],base["own"],strict=True)) if p!=q]
                all_changed+=len(diffs)
                graded_changed+=sum(not grades[i].startswith("ambiguous") for i in diffs)
                score=squared(ps,grades,unit)
                scores.append(score)
                per_suffix.append(float(score["own"]-base_score["own"]))
            delta=sum(row["own"]-base["own"] for row,base in zip(scores,original_scores,strict=True))/4
            blocks=diagnostics(scores)
            rows.append(dict(swap=a+b,positions=counts[a]+counts[b],letter_counts=[counts[a],counts[b]],
                  changed_probabilities=all_changed,graded_changed=graded_changed,
                  own_brier_delta=float(delta),delta_sign=int(delta>0)-int(delta<0),suffix_deltas=per_suffix,
                  strict_comparisons=blocks,passes=all(all(i==1 for i in r) for r in blocks)))
        results[author]=rows
    out=s.OUT/"all_pair_swaps.json"
    with out.open("x",encoding="ascii") as f:json.dump(results,f,sort_keys=True,separators=(",",":"))


if __name__=="__main__":main()
