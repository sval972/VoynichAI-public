"""Run the admitted conditional U2 and two simple controls on a known manuscript."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
import random
from time import perf_counter
from types import SimpleNamespace

import numpy as np

from src.statistics.campaign_books import ROOT, observation
from src.statistics.campaign_generators import check
from src.statistics.campaign_panel import summarize
from src.statistics.naibbe_table_audit import source_functions
from tools.campaign_known_book import load_book,save


def helpers(fit):
    root=ROOT/"literature/raw/campaign_w1/u2"
    gm=root/"generate_model.py"
    tournament=root/"generation_tournament.py"
    check(gm,"2611506e65576dc5ee607d562108c5699ca57d1f4ab93bd667daf7fd6f19313c")
    check(tournament,"a99f9e03e05adaf6534eca000d3b0d6603e7a64c3ceccac51f3208c6a006c19d")
    env={"np":np,"Counter":Counter,"MAXLEN":40}
    model=source_functions(gm,["fit_iid","gen_iid","fit_markov","gen_markov"],env)
    extra=dict(env,GM=SimpleNamespace(gen_markov=model["gen_markov"]),KDIST=[.15,.55,.30],
               VOY_LENS=np.array(list(map(len,fit))))
    u2=source_functions(tournament,["fit_cont","gen_lenlock","mutate","gen_u2"],extra)
    return model,u2


def arrange(output,sections,schedule):
    by_section=defaultdict(list)
    for w,s in zip(output,sections,strict=True):
        by_section[s].append(w)
    offsets=Counter()
    result=[]
    for page,s,n in schedule:
        start=offsets[s]
        line=by_section[s][start:start+n]
        if len(line)!=n:
            raise ValueError("Short conditional output")
        result.append((page,line))
        offsets[s]+=n
    if offsets!={s:len(seq) for s,seq in by_section.items()}:
        raise ValueError("Unconsumed conditional output")
    return result


def main():
    start=perf_counter()
    file=ROOT/"results/E2359/calibration_v1/reference/timm_0/known_book.json.gz"
    rows,_=observation(load_book(file),"ZL")
    fit=[w for r in rows if r["fold"]==0 for w in r["words"]]
    held=[r for r in rows if r["fold"]==1]
    if {r["group"] for r in held}&{r["group"] for r in rows if r["fold"]==0}:
        raise ValueError("Group leakage")
    schedule=[(r["page"],r["section"],len(r["words"])) for r in held]
    sizes=Counter()
    for _,section,n in schedule:
        sizes[section]+=n
    labels=sorted(sizes,key=str)
    actual=[(r["page"],r["words"]) for r in held]
    source,u2=helpers(fit)
    mk=source["fit_markov"](fit)
    seed=1492
    output,codes=u2["gen_u2"](mk,u2["fit_cont"](mk),np.random.default_rng(seed),
                              [sizes[s] for s in labels],10,.20,.68)
    sections=[labels[int(c[1:])] for c in codes]
    iid=source["gen_iid"](source["fit_iid"](fit),np.random.default_rng(seed),sum(sizes.values()))
    rng=random.Random(seed)
    mixed=[(page,rng.sample(words,k=len(words))) for page,words in actual]
    cases=dict(target=actual,conditional_u2=arrange(output,sections,schedule),
               conditional_iid=arrange(iid,sections,schedule),order_shuffle=mixed)
    folder=ROOT/"results/E2359/conditional_controls"
    folder.mkdir(parents=True,exist_ok=True)
    summaries={}
    for k,book in cases.items():
        summaries[k]=summarize(book)
        save(folder/(k+".json.gz"),book,True)
    result=dict(source_sha256=sha256(file.read_bytes()).hexdigest(),numpy=np.__version__,seed=seed,
                fit_tokens=len(fit),fit_groups=sorted({r["group"] for r in rows if r["fold"]==0}),
                held_groups=sorted({r["group"] for r in held}),supplied_section_sizes=sizes,
                markov_states=len(mk),transition_cells=sum(len(k) for k,_ in mk.values()),
                unigram_cells=len(set("".join(fit))),sampled_length_observations=len(fit),
                summaries=summaries,seconds=perf_counter()-start)
    save(folder/"results.json",result)
    for k,s in summaries.items():
        print(k,*(round(s["statistics"][n],5) for n in (2,7,8,26,27)))


if __name__=="__main__":
    main()
