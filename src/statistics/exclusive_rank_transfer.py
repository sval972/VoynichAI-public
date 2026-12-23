"""Transport frozen rewrite rules to genuinely different two-reading TRAIN locations."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations
from src.statistics import native_rewrite_transfer as model
from src.statistics.triple_rank_substitutions import MASKED,VIEWS,project


def select(ledger,profile,split,owned=False):
    # Checks all original source roles and identities before any test spelling selection.
    training,loss,roster=project(ledger,profile,split,owned=owned)
    if not owned:
        assert loss=={"masked":1,"unequal_counts":179}
    fitted_keys={tuple(r[:2]) for r in roster}
    fg={tuple(r["key"]):r for r in ledger if r["disposition"]=="ACCEPT"}
    eva=[{(r["page"],r["locus"]):r for r in profile["views"][v]["frames"]} for v in VIEWS[:2]]
    targets={}
    dispositions={}
    for i,view in enumerate(VIEWS[:2]):
        target={}
        dispositions[view]=[]
        for key in sorted((fg.keys() & eva[i].keys())-eva[1-i].keys()):
            assert key not in fitted_keys and key!=MASKED
            entry=fg[key]
            group=entry["group"]
            other=eva[i][key]
            assert group==other["group"] and split[group]["split"]=="train" and key[0] in split[group]["pages"]
            fw=entry["words"]
            ew=other["text"].split(" ")
            assert all(fw) and all(ew)
            equal=len(fw)==len(ew)
            dispositions[view].append([*key,group,len(fw),len(ew),equal])
            if equal:
                target[key]=(group,list(zip(fw,ew,strict=True)))
        targets[view]=target
    assert not (targets[VIEWS[0]].keys() & targets[VIEWS[1]].keys())
    return training,targets,dispositions


def evaluate(group,training,targets,view,audit):
    words=(t for (g,p),lines in training.items() if g!=group for line in lines for t in line)
    memory,sign,blind,donors=model.fit(words,view,audit)

    @lru_cache(maxsize=None)
    def forecast(fsource,ftarget,anchor):
        key=model.relation(fsource,ftarget)
        return tuple(map(model.word_id,(model.vote(anchor,sign.get(key,{})),model.vote(anchor,blind.get(key[2],{})),anchor,memory.get(ftarget))))

    rows=[]
    for (page,locus),(g,line) in sorted(targets.items()):
        if group!=g:continue
        for i,j in combinations(range(len(line)),2):
            (a,x),(b,y)=line[i],line[j]
            if not model.relation(a,b):continue
            left=forecast(a,b,x)
            right=forecast(b,a,y)
            exclusive=model.relation(x,y) is None
            rows.extend(([page,locus,i,j,exclusive,b not in memory,model.word_id(b),model.word_id(y),*left],
                         [page,locus,j,i,exclusive,a not in memory,model.word_id(a),model.word_id(x),*right]))
    return dict(training_types=len(memory),resolved_types=sum(v is not None for v in memory.values()),donors=donors,records=rows)


def report(groups):
    result={k:model.summarize(groups,k) for k in ("ALL","ONLY","ONLY_UNSEEN")}
    different=Counter()
    for row in groups.values():
        for r in row["records"]:
            if r[4] and r[8]!=r[11]:
                different["different_forecasts"]+=1
                different["sign_only_correct"]+=int(r[8]==r[7])
                different["memory_only_correct"]+=int(r[11]==r[7])
    result["sign_vs_memory_discordant"]=dict(different)
    return result
