"""Counts only: held expanded identities are never compared to fitted predictions."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import lgamma, log
import json
from pathlib import Path

ROOT=Path("results/feasibility/abbr_direction")
OUT=Path("results/preparation/phase1/expansion_admission")


def load():
    commit=json.loads((ROOT/"custody_commitment.json").read_bytes())
    raw=(ROOT/"opened_custody_key.json").read_bytes()
    assert sha256(raw).hexdigest()==commit["key_sha256"]
    meta=json.loads(raw)
    mapped=defaultdict(dict)
    for ident,binding in meta["offers"].items():
        data=(Path("tmp/abbr_direction_blind")/(ident+".json")).read_bytes()
        assert sha256(data).hexdigest()==commit["offers"][ident]==binding["sha256"]
        offer=json.loads(data)
        assert ident==offer["id"]
        lookup={v:k for k,v in binding["groups"].items()}
        kind=binding["kind"]
        expanded=binding["expanded_side"] if kind!="unchanged" else 0
        runs=[{},{}]
        for side,tab in zip((1-expanded,expanded),runs):
            indices=Counter()
            for r in offer["sides"][side]["runs"]:
                group=lookup[r["group"]]
                index=indices[group];indices[group]+=1
                tab[group,index]=tuple(tuple(w) for w in r["words"])
        assert runs[0].keys()==runs[1].keys()
        mapped[binding["collection"]][kind]=runs
    return mapped,meta["support"],commit


def link(left,right):
    to_right,to_left={},{}
    assert left.keys()==right.keys()
    for key in left:
        for lword,rword in zip(left[key],right[key],strict=True):
            for x,y in zip(lword,rword,strict=True):
                assert to_right.setdefault(x,y)==y and to_left.setdefault(y,x)==x
    return len(to_right)


def collection(arms,support):
    counts=support["family_tokens"]
    assert set(arms)=={"true","sham","unchanged"}
    for source,expanded in arms.values():
        sizes=Counter()
        for key,ws in source.items():
            assert len(ws)==len(expanded[key])
            sizes[key[0]]+=len(ws)
        assert sizes==Counter(counts)
    fold={};total=[0,0]
    for g,n in sorted(counts.items(),key=lambda x:(-x[1],x[0])):
        i=int(total[0]>total[1]);fold[g]=i;total[i]+=n
    true,exp=arms["true"]
    fake,fexp=arms["sham"]
    twin,texp=arms["unchanged"]
    assert twin==texp
    sizes=dict(occurrence_sham=link(exp,fexp),unchanged=link(exp,texp))
    arm_data={"true":(true,exp),"occurrence_sham":(fake,fexp)}
    def words(src,f):
        return (w for (g,_),ws in src.items() if fold[g]==f for w in ws)
    def units(src,f):
        return {c for w in words(src,f) for c in w}
    private=sorted(units(true,0)-units(exp,0))
    rotate=dict(zip(private,private[1:]+private[:1])) if len(private)>1 else {}
    collision=len(rotate.keys() & units(exp,1))
    eligible_stable=bool(rotate) and not collision
    if eligible_stable:
        stable={key:tuple(tuple(rotate.get(c,c) for c in w) for w in ws) for key,ws in true.items()}
        arm_data["type_sham"]=(stable,exp)
    tab={}; wrong={}
    for arm,(src,target) in arm_data.items():
        freq=Counter(words(target,0))
        table=defaultdict(set)
        for key,ws in src.items():
            if fold[key[0]]==0:
                for x,y in zip(ws,target[key],strict=True):
                    table[x].add(y)
        bins=defaultdict(list)
        for y,n in freq.items():
            bins[len(y),n.bit_length()-1].append(y)
        alternate={}
        for b in bins.values():
            b.sort(key=lambda y:sha256(json.dumps(y,separators=(",",":")).encode()).digest())
            if len(b)>1:
                alternate.update(zip(b,b[1:]+b[:1]))
        moved_inputs={x for x,ys in table.items() if len(ys)==1 and next(iter(ys)) in alternate}
        wrong[arm]=dict(movable_bins=sum(len(b)>1 for b in bins.values()),movable_expansion_types=len(alternate),
            different_training_assignments=len(moved_inputs),log10_keys=sum(lgamma(len(b)+1)/log(10) for b in bins.values()))
        tab[arm]=(table,freq,moved_inputs)
    groups={};sum_types=defaultdict(set);opp=set()
    for group in sorted(g for g in counts if fold[g]==1):
        by=defaultdict(Counter); types=defaultdict(set)
        for run in sorted(k for k in true if k[0]==group):
            assert len(true[run])==len(fake[run])==len(exp[run])
            for j in range(len(true[run])):
                ok={}; moved={}; changed={}
                for arm,(src,target) in arm_data.items():
                    x,y=src[run][j],target[run][j]
                    table,freq,can_move=tab[arm]
                    changed[arm]=x!=y
                    manipulated=(arm!="type_sham" or any(c in rotate for c in true[run][j]))
                    by[arm]["slots"]+=1
                    ok[arm]=False
                    if not changed[arm]:
                        continue
                    by[arm]["changed"]+=1
                    by[arm]["changed_manipulated"]+=int(manipulated)
                    seen=x in table; seen_exp=y in freq
                    unique=seen and len(table[x])==1
                    for label,flag,item in (("input_seen",seen,x),("expansion_seen",seen_exp,y),
                                           ("unique_training_map",unique,x)):
                        if flag:
                            by[arm][label]+=1
                            types[arm,label].add(item);sum_types[arm,label].add(item)
                    ok[arm]=manipulated and unique and seen_exp
                    moved[arm]=x in can_move
                    if ok[arm]:
                        by[arm]["eligible"]+=1
                        by[arm]["movable_wrong_key"]+=int(moved[arm])
                pair=ok["true"] and ok["occurrence_sham"]
                by["common"]["true_and_occurrence"]+=int(pair)
                by["common"]["both_changed"]+=int(changed["true"] and changed["occurrence_sham"])
                by["common"]["all_three"]+=int(pair and ok.get("type_sham",False))
                if pair and ok.get("type_sham",False) and all(moved.values()):
                    by["common"]["all_three_wrong_key_movable"]+=1
                    opp.add(group)
        groups[group]=dict(counts=dict(by),distinct={a:{k:len(v) for (u,k),v in types.items() if u==a} for a in arm_data})
    combined=defaultdict(Counter)
    for row in groups.values():
        for a,n in row["counts"].items():
            combined[a].update(n)
    return dict(groups=groups,totals=dict(combined),distinct={a:{k:len(v) for (u,k),v in sum_types.items() if u==a} for a in arm_data},
        held_groups=len(groups),fit_groups=len(fold)-len(groups),tokens_by_fold=total,expanded_bijection_signs=sizes,
        shared_groups_with_movable_wrong_key=len(opp),legacy_common_groups=sum(g["counts"]["common"]["true_and_occurrence"]>0 for g in groups.values()),
        training_exclusive_symbols=len(private),held_expanded_inventory_conflicts=collision,stable_sham_supported=eligible_stable,
        wrong_key=wrong,source_groups=support["source_groups"],source_documents=sum(map(len,support["selected_family_documents"].values())))


if __name__=="__main__":
    pool,support,commit=load()
    output={name:collection(arms,support[name]) for name,arms in pool.items()}
    assert len(output)==2
    OUT.mkdir(exist_ok=True,parents=True)
    raw=json.dumps(dict(collections=output,source_commitment=commit["key_sha256"]),sort_keys=True,indent=2).encode()+b"\n"
    path=OUT/"counts.json"
    if path.exists():
        assert path.read_bytes()==raw
    else:
        path.write_bytes(raw)
    print(json.dumps({n:{k:d[k] for k in ("totals","held_groups","fit_groups","shared_groups_with_movable_wrong_key","legacy_common_groups",
        "training_exclusive_symbols","held_expanded_inventory_conflicts","expanded_bijection_signs","wrong_key","distinct","tokens_by_fold")} for n,d in output.items()},indent=2))
