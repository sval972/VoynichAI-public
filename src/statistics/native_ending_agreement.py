"""Apply the frozen observable ending reader to whole and physically matched TRAIN lines."""
from collections import Counter,defaultdict
import string
from src.statistics import ending_agreement as reader
from src.statistics.triple_rank_substitutions import VIEWS,MASKED

PANELS=("ALL_LINES","COMMON_LINES")


def project(ledger,profile,split,fold_doc):
    assert profile["source_role"]=="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE" and not profile["protected_access"]
    folds=fold_doc["folds"]
    assert {g for g,r in split.items() if r["split"]=="train"}==set(folds) and set(folds.values())==set(range(5))
    accepted={}
    logs={}
    for v in VIEWS:
        if v=="FG_FSG":
            records=((r["group"],*r["key"],r) for r in ledger if r["disposition"]=="ACCEPT")
            alphabet=set(string.ascii_letters+string.digits)
        else:
            records=((r["group"],r["page"],r["locus"],r) for r in profile["views"][v]["frames"])
            alphabet=set(string.ascii_lowercase)
        rows={}
        seen=set()
        log=Counter()
        for g,p,k,r in records:
            assert g in folds and p in split[g]["pages"] and (p,k) not in seen
            seen.add((p,k))
            if (p,k)==MASKED:
                log["masked"]+=1
                continue
            words=r["words"] if v=="FG_FSG" else r["text"].split(" ")
            if not words or any(not w or set(w)-alphabet for w in words):
                log["outside_alphabet_record"]+=1
                continue
            eligible=[]
            for i,(a,b) in enumerate(zip(words,words[1:])):
                if len(a)<2 or len(b)<3 or reader.one_edit(a,b):
                    log["short_or_close"]+=1
                    continue
                eligible.append(reader.Edge((p,k),a,b,i+2==len(words),"","",(),(),False))
            rows[g,p,k]=eligible
            log["accepted_records"]+=1
        accepted[v]=rows
        logs[v]=dict(log)
    common=set.intersection(*(set(r) for r in accepted.values()))
    panels={}
    for v,rows in accepted.items():
        panels[v]={m:defaultdict(list) for m in PANELS}
        for key,edges in rows.items():
            panels[v]["ALL_LINES"][key[0]].extend(edges)
            if key in common:
                panels[v]["COMMON_LINES"][key[0]].extend(edges)
    logs["common"]=sorted(common)
    return panels,folds,logs


def analyze(groups,folds,audit,checkpoint,seed):
    pool={i:[] for i in range(5)}
    for g,edges in groups.items():
        pool[folds[g]].extend(edges)
    out={}
    for f in range(5):
        predict=reader.model(reader.fitting(pool,f),audit)
        for g in sorted(groups):
            if folds[g]==f:
                out[g]=reader.block_result(groups[g],predict,annotated=False)
                checkpoint(g,out[g])
    return reader.summary(dict(sorted(out.items())),reader.PANELS[:2],seed)
