"""Fitting-only cross-validation of mark identity against its conditional permutation mean."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import permutations
import json
import sys
from tools.mark_identity_fit_custody import fit_pairs,OUT
from tools.phase1_productive_expansion import Reader,frame,location,substitution
from tools.actual_line_roster import put


def modal(train):
    reader=Reader(train)
    counts=defaultdict(Counter);support=defaultdict(lambda:(set(),set()))
    for g,x,y in train:
        loc=location(x,reader.marks)
        if len(loc)!=1:continue
        j=loc[0];mark=x[j];v=substitution(x,y,j)
        counts[mark][v]+=1
        stems,groups=support[mark,v];stems.add((x[:j],x[j+1:]));groups.add(g)
    rules={}
    for m,tab in counts.items():
        leaders=[k for k in tab if tab[k]==max(tab.values())]
        if len(leaders)==1:
            v=leaders[0];stems,groups=support[m,v]
            if v is not None and min(len(stems),len(groups))>=2:rules[m]=v
    return reader,rules


def call(x,j,repl):
    return None if repl is None else x[:j]+repl+x[j+1:]


def utility(x,y,z):
    return 0 if z is None or x==z else 1 if y==z else -1


def cell_mean(items,rules):
    # Every site has the cell's empirical mark distribution under a uniform permutation.
    tab=Counter(x[j] for x,y,j in items)
    return Fraction(sum(count*utility(x,y,call(x,j,rules.get(m))) for x,y,j in items for m,count in tab.items()),len(items))


def fixtures():
    for s in ("abc","aaa","abac"):
        items=[((v,"z"),(("a","z") if i%2 else ("b","z")),0) for i,v in enumerate(s)]
        rules={s[0]:("a",),s[-1]:("b",)}
        grades=[sum(utility(x,y,call(x,j,rules.get(m))) for (x,y,j),m in zip(items,p)) for p in permutations(s)]
        assert cell_mean(items,rules)==Fraction(sum(grades),len(grades))
    train=[(g,tuple(x),tuple(y)) for g,x,y in (("g","a#","aer"),("h","b#","ber"),("g","c#","XXX"),("g","cd","cd"))]
    assert modal(train)[1]["#"]==tuple("er")
    assert "#" not in modal(train+[("g",tuple("d#"),tuple("XXX"))])[1]
    assert not modal([("g",x,y) for _,x,y in train])[1]


def group_result(train,query):
    reader,rules=modal(train);seen={frame(x,reader.marks) for _,x,_ in train}
    cells=defaultdict(list);counts=Counter(queries=len(query))
    summaries={name:Counter() for name in ("identity","position","copy")}
    for _,x,y in query:
        sk=frame(x,reader.marks)
        if sk in seen:counts["seen_skeleton"]+=1;continue
        loc=location(x,reader.marks)
        if len(loc)!=1:
            counts["unseen_without_one_mark"]+=1;continue
        j=loc[0];counts["eligible"]+=1;counts["changed"]+=x!=y
        cells[len(x),j].append((x,y,j))
        true=call(x,j,rules.get(x[j]));position=call(x,j,reader.positions.get((len(x),j)))
        counts["different_noncopy_from_position"]+=true not in (None,x) and position not in (None,x) and true!=position
        for name,z in (("identity",true),("position",position),("copy",x)):
            a=summaries[name];score=utility(x,y,z);a["net"]+=score
            a["correct_noncopy"]+=score==1;a["wrong_noncopy"]+=score==-1
            a["false_change_on_unchanged"]+=x==y and score==-1
            a["copy"]+=z==x;a["abstain"]+=z is None
    expected=Fraction()
    for items in cells.values():
        expected+=cell_mean(items,rules)
        alt={rules[x[j]] for x,_,j in items if x[j] in rules}
        counts["multi_prediction_cells"]+=len(alt)>=2
        counts["singleton_cells"]+=len(items)==1
    counts["cells"]=len(cells)
    assert counts["queries"]==counts["eligible"]+counts["seen_skeleton"]+counts["unseen_without_one_mark"]
    return dict(counts=counts,calls=summaries,expected_permuted_net=str(expected))


def decide(name,rows,receipt):
    ids=receipt["fit_groups"];groups={}
    for g in ids:
        groups[g]=group_result([r for r in rows if r[0]!=g],[r for r in rows if r[0]==g])
    usable=[g for g in ids if groups[g]["counts"]["eligible"]]
    def avg(gs,rival):
        gains=[]
        for g in gs:
            r=groups[g];n=r["counts"]["eligible"]
            base=Fraction(r["expected_permuted_net"]) if rival=="permute" else r["calls"][rival]["net"]
            gains.append(Fraction(r["calls"]["identity"]["net"]-base,n))
        return sum(gains,Fraction())/len(gains)
    informative=sum(bool(groups[g]["counts"]["multi_prediction_cells"]) for g in usable)
    gain={r:{"all":str(avg(usable,r)),**{g:str(avg([h for h in usable if h!=g],r)) for g in usable if len(usable)>1}} for r in ("copy","position","permute")} if usable else {}
    passed=informative>=2 and len(usable)>=2 and all(Fraction(v)>0 for z in gain.values() for v in z.values())
    put(OUT/(name+".json"),dict(groups=groups,equal_group_gains=gain,informative_groups=informative,
                                groups_without_sites=sorted(set(ids)-set(usable)),passed=passed))
    print(name,len(usable),informative,passed,[(r,float(Fraction(z["all"]))) for r,z in gain.items()])


if __name__=="__main__":
    fixtures()
    custody=json.loads((OUT/"fit_custody.json").read_bytes())
    for n,rows,rec in fit_pairs():
        assert rec==custody[n]
        decide(n,rows,rec)

