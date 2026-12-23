"""Independent reconstruction with direct candidate filtering; no predictor, fit or grading."""
from collections import Counter, defaultdict
from pathlib import Path
import json

from tools.abbr_direction_custody import fontenay, french, form, sample
from tools.new_stem_expansion import candidates, units


def direct(counts, all_expanded):
    full = defaultdict(set)
    for g,a,b in counts:
        if a==b:
            full[units(b,"exact")].add(g)
    words_by_len = defaultdict(set)
    vocab=({units(b,"exact") for g,a,b in counts} if all_expanded else set(full))
    for w in vocab:
        words_by_len[len(w)].add(w)
    admitted=set()
    for g,raw_a,raw_b in counts:
        a,b=units(raw_a,"exact"),units(raw_b,"exact")
        if not full.get(b,set()).difference({g}):continue
        for i in range(len(a)):
            width=len(b)-len(a)+1
            if not 2<=width<=4:continue
            middle=b[i:i+width]
            if a[:i]+middle+a[i+1:]!=b:continue
            alts={w for w in words_by_len[len(b)] if w!=b and a[:i]+w[i:i+width]+a[i+1:]==w}
            if len(alts)>=2:admitted.add(b)
    return len(admitted)


if __name__=="__main__":
    synt={("A","x̄","abcdef"):1,("B","abcdef","abcdef"):1}
    assert units("x̄k","exact")==("x̄","k")
    assert candidates(synt,synt,"exact")[0]["distinct_full_forms"]==0
    synt={("A","āb","acdb"):1,("B","acdb","acdb"):1,
          ("B","aefb","aefb"):1,("B","aghb","aghb"):1}
    assert candidates(synt,synt,"exact")[0]["distinct_full_forms"]==1
    all_same={("A",a,b):n for (g,a,b),n in synt.items()}
    assert candidates(all_same,all_same,"exact")[0]["distinct_full_forms"]==0
    report=json.loads(Path("results/feasibility/new_stem_expansion/support.json").read_bytes())
    for name,extract in [("Fontenay",fontenay),("BnF24432",french)]:
        docs,_,_=extract()
        counts=Counter((g,form(p,0),form(p,1)) for g,r in sample(docs) for p in r)
        for all_expanded,suffix in [(False,"unchanged"),(True,"expanded")]:
            expected=report[name]["comparison"]["exact_"+suffix+"_pool"]["distinct_full_forms"]
            observed=direct(counts,all_expanded)
            assert observed==expected
            print(name,suffix,observed)
