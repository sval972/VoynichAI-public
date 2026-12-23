"""Test centered replacement triples under arbitrary isolated pair laws."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2019 as geometry, E2028 as spans

bridge, base, page, encode = spans.bridge, spans.base, spans.page, spans.encode
ref, markers, roles = spans.ref, spans.markers, spans.roles
SOURCE, VIEWS, Q, MAPS = spans.SOURCE, spans.VIEWS, spans.Q, spans.MAPS
ROLE_IDS = (0, 1, 2)
SCALE = Q**2
CUBIC = Q**5
MARGIN = 100
OUT = "results/E2030"
REG = "data/metadata/E2030_registration.json"
PROTOCOL = "experiments/E2030_REPLACEMENT_TRIPLE_PROTOCOL.md"
CODE = "tools/E2030.py"
HARD_SECONDS = 600


def role_degrees(q, links):
    d = {r:{w:sum(q[r][y] for y in neighbors) for w,neighbors in links.items()} for r in ROLE_IDS}
    m = {}
    for r,s in combinations(ROLE_IDS,2):
        expected = sum(p*d[s].get(w,0) for w,p in q[r].items())
        assert expected == sum(p*d[r].get(w,0) for w,p in q[s].items())
        m[r,s] = m[s,r] = expected
    return d,m


def kernels(q, links, degrees, moments, middle, audit):
    left,right = [r for r in ROLE_IDS if r != middle]
    d,m = degrees,moments
    by_middle = q[middle]
    l_degree = d[left]
    r_degree = d[right]
    s_degree = d[middle]
    n1,n2 = m[left,middle],m[middle,right]
    mean_product = Q**2*sum(p*l_degree.get(w,0)*r_degree.get(w,0) for w,p in by_middle.items())
    empty = frozenset()
    if not audit:
        weighted_l = {x:sum(by_middle[y]*r_degree.get(y,0) for y in nbr) for x,nbr in links.items()}
        weighted_r = {z:sum(by_middle[y]*l_degree.get(y,0) for y in nbr) for z,nbr in links.items()}

    @cache
    def h_left(x,y):
        return SCALE*(y in links.get(x,empty))-Q*(s_degree.get(x,0)+l_degree.get(y,0))+n1

    @cache
    def h_right(y,z):
        return SCALE*(y in links.get(z,empty))-Q*(s_degree.get(z,0)+r_degree.get(y,0))+n2

    @cache
    def outer(x,z):
        a = links.get(x,empty)
        b = links.get(z,empty)
        c = Q*s_degree.get(x,0)-n1
        e = Q*s_degree.get(z,0)-n2
        if audit:
            baseline = mean_product + Q*(e*n1+c*n2+c*e)
            correction = 0
            for v in a | b:
                first = SCALE*(v in a)
                second = SCALE*(v in b)
                d1 = -Q*l_degree.get(v,0)-c
                d2 = -Q*r_degree.get(v,0)-e
                correction += by_middle[v]*(first*d2+second*d1+first*second)
            return baseline+correction
        return (SCALE**2*sum(by_middle[v] for v in a & b)
                - Q**3*(weighted_l.get(x,0)+weighted_r.get(z,0)) + mean_product-Q*c*e)
    return (left,middle,right),h_left,h_right,outer


def leave_first(left,right):
    """Total over distinct partner lines, minus terms touching each middle line."""
    total_l,total_r = sum(left.values()),sum(right.values())
    shared = sum(val*right.get(line,0) for line,val in left.items())
    def answer(line):
        a,b = left.get(line,0),right.get(line,0)
        return (total_l-a)*(total_r-b) - (shared-a*b)
    return answer


def production_moment(book,sizes,links,k,budget):
    (r,s,t),hl,hr,outer = k
    empty = frozenset()
    empirical=raw=correction=0
    for y,where in book[s].items():
        left,right,events_l,events_r = Counter(),Counter(),Counter(),Counter()
        neighbors=links.get(y,empty)
        for z,lines in book[r].items():
            value=hl(z,y)
            event=z in neighbors
            for line,n in lines.items():
                left[line]+=n*value
                events_l[line]+=n*event
        for z,lines in book[t].items():
            value=hr(y,z)
            event=z in neighbors
            for line,n in lines.items():
                right[line]+=n*value
                events_r[line]+=n*event
        centered=leave_first(left,right)
        incidence=leave_first(events_l,events_r)
        empirical+=sum(n*centered(line) for line,n in where.items())
        raw+=sum(n*incidence(line) for line,n in where.items())
    center_size=sizes[s].total()
    for i,(x,px) in enumerate(book[r].items()):
        for z,pz in book[t].items():
            reps=geometry.weighted_projection(px,pz,sizes[s],center_size,False)
            if reps:
                correction+=reps*outer(x,z)
        if i%64==0:
            budget()
    return dict(empirical=empirical*Q,outer=correction,numerator=empirical*Q-correction,raw=raw)


def audit_moment(target,links,k,budget):
    (r,s,t),hl,hr,outer=k
    slots={j:[(x.line,x.word) for x in target if x.cell[1]==j] for j in ROLE_IDS}
    empirical=raw=correction=count=0
    empty=frozenset()
    for i,(a,x) in enumerate(slots[r]):
        for b,y in slots[s]:
            if b==a:
                continue
            h=hl(x,y)
            adjacent=links.get(y,empty)
            starts=x in adjacent
            for c,z in slots[t]:
                if c==a or c==b:
                    continue
                count+=1
                empirical+=h*hr(y,z)
                correction+=outer(x,z)
                raw+=starts and z in adjacent
        if i%64==0:
            budget()
    return dict(empirical=empirical*Q,outer=correction,numerator=empirical*Q-correction,raw=raw),count


def score_part(target,donors,fit,graphs,audit,budget):
    sizes,book=geometry.index_slots(target)
    pair_total=sum(sizes[r].total()*sizes[s].total()-geometry.dot(sizes[r],sizes[s])
                   for r,s in combinations(ROLE_IDS,2))
    n=geometry.aligned_triples(*sizes,audit)
    info=dict(pairs=pair_total,triples=n,familiar=len(target),forms={},
              geometry_sha=sha256(encode([[(x.line,x.index,x.cell[1]) for x in grp]
                                          for grp in (target,donors)])).hexdigest())
    if not n:
        return info
    for r,s,t in ((0,1,2),(1,2,0),(0,2,1)):
        assert geometry.weighted_projection(sizes[r],sizes[s],sizes[t],sizes[t].total(),audit)==n
    prob=ref.local_profiles(donors,fit,ROLE_IDS,audit)
    q={r:bridge.bound.fitpack.integer_law(p,audit) for r,p in prob.items()}
    info["marginal_sha"]=sha256(encode([(r,sorted(q[r].items())) for r in ROLE_IDS])).hexdigest()
    for m, graph in graphs.items():
        links={w:frozenset(y) for w,y in graph.neighbors[-1].items()}
        degrees,expected=role_degrees(q,links)
        answers=[]
        for center in ROLE_IDS:
            k=kernels(q,links,degrees,expected,center,audit)
            if audit:
                term,den=audit_moment(target,links,k,budget)
                assert den==n
            else:
                term=production_moment(book,sizes,links,k,budget)
            assert 0<=term["raw"]<=n
            assert abs(term["numerator"])<=8*n*CUBIC
            answers.append(term)
        assert sum(x["raw"] for x in answers)<=n
        info["forms"][m]=dict(centers=answers,pair_products=[expected[r,s] for r,s in combinations(ROLE_IDS,2)])
    return info

def group_totals(parts, label):
    selected=[p for p in parts if p["triples"]]
    if not selected:
        return None
    records=[p["forms"][label]["centers"] for p in selected]
    return dict(triples=sum(p["triples"] for p in selected),parts=len(selected),
                raw=[sum(r[i]["raw"] for r in records) for i in ROLE_IDS],
                numerators=[sum(r[i]["numerator"] for r in records) for i in ROLE_IDS])


def panel(ledger,label,seed,audit):
    groups={}
    for g,data in ledger.items():
        row=group_totals([p for d in data.values() for p in d["parts"]],label)
        if row:
            groups[g]=row
    s=dict(groups=len(groups),triples=sum(r["triples"] for r in groups.values()),
           parts=sum(r["parts"] for r in groups.values()),
           raw_chains=sum(sum(r["raw"]) for r in groups.values()),
           chain_groups=sum(sum(r["raw"])>0 for r in groups.values()))
    s["passes"]=(s["groups"]>=20 and s["triples"]>=5000 and s["raw_chains"]>=50 and s["chain_groups"]>=15)
    result=dict(support=s,groups=groups,decision="UNASSESSABLE")
    if not s["passes"]:
        return result
    values={g:Fraction(10**6*sum(r["numerators"]),3*r["triples"]*CUBIC) for g,r in groups.items()}
    summary=roles.statistic({g:[v,v] for g,v in values.items()},seed,audit,MARGIN)
    sign=next((value for key,value in (("positive","POSITIVE"),("negative","NEGATIVE"),
                ("equivalent","EQUIVALENT")) if summary[key]),"OPEN")
    return result|dict(decision=sign,effect=summary)


def evaluate(raw,split,fold_of,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,fold_of,audit,budget,owned)
    views={}
    for v_i,view in enumerate(VIEWS):
        canonical,inverse={},{}
        pages=defaultdict(lambda:defaultdict(list))
        for locus,row in sorted(entries[view].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        typed={w:tuple(w) for w in canonical}
        alphabet={c:chr(0xe000+i) for i,c in enumerate(sorted({c for w in canonical.values() for c in w}))}
        ledger,meta={},{}
        for f in sorted({fold_of[g] for g in pages}):
            fit=ref.hidden.WidthFit([x for g,b in pages.items() if fold_of[g]!=f for p in b.values() for x in p])
            words=sorted(fit.familiar)
            graph,stats=bridge.graph_pair(words,canonical,alphabet,audit)
            graphs={m:spans.new_graph(graph[m],words,u,audit,budget)
                    for m,u in zip(MAPS,(typed,canonical),strict=True)}
            meta[str(f)]=stats|dict(extra_edges={m:len(g.edges[-1]) for m,g in graphs.items()})
            checkpoint(dict(view=view,stage="FROZEN_FOLD_GRAPHS",fold=f,types=len(words)))
            for g,book in sorted(pages.items()):
                if fold_of[g]!=f:
                    continue
                result=ledger[g]={}
                for p,slots in book.items():
                    frame=ref.parity.divide(slots,audit)
                    eligible=[[x for x in side if x.word in fit.familiar] for side in frame] if frame else []
                    result[p]=dict(original_slots=len(slots),parts=[
                        score_part(seq,eligible[1-i],fit,graphs,audit,budget) for i,seq in enumerate(eligible)
                    ])
                checkpoint(dict(view=view,stage="GROUP_COMPLETE",group=g,fold=f,pages=len(book)))
        panels={m:panel(ledger,m,2030000+100*v_i+50*i,audit) for i,m in enumerate(MAPS)}
        pair_total=sum(x["pairs"] for b in ledger.values() for p in b.values() for x in p["parts"])
        if not owned:
            known={"ZL_EVA":(30633,75910,27),"IT_EVA":(220169,1422324,38)}[view]
            assert all((pair_total,x["support"]["triples"],x["support"]["groups"])==known for x in panels.values())
        views[view]=dict(ledger=ledger,panels=panels,fits=meta,pair_total=pair_total,
                         mapping_sha=sha256(encode(sorted(canonical.items()))).hexdigest())
    verdicts=[a["decision"] for v in views.values() for a in v["panels"].values()]
    outcome=("UNASSESSABLE" if "UNASSESSABLE" in verdicts else
             "ISOLATED_EXCLUDED_"+verdicts[0] if len(set(verdicts))==1 and verdicts[0] in ("POSITIVE","NEGATIVE") else
             "EQUIVALENT_FOUR_PANELS" if set(verdicts)=={"EQUIVALENT"} else "OPEN")
    return dict(outcome=outcome,views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    words=sorted(("ay","cby","dby","xy","xf"))
    units={w:tuple(w) for w in words}
    graph=spans.new_graph(ref.Graph(words,False),words,units,False,lambda:None)
    links={w:frozenset(y) for w,y in graph.neighbors[-1].items()}
    rows=((2,3,1,1,3),(1,2,4,2,1),(3,1,2,3,1))
    q={r:{w:n*Q//10 for w,n in zip(words,row,strict=True)} for r,row in enumerate(rows)}
    d,m=role_degrees(q,links)
    a,b=[[kernels(q,links,d,m,s,audit) for s in ROLE_IDS] for audit in (False,True)]
    for test,verified in zip(a,b,strict=True):
        (r,s,t),hl,hr,k=test
        assert verified[0]==(r,s,t)
        for x,z in product(words,repeat=2):
            answer=sum(q[s][y]*hl(x,y)*hr(y,z) for y in words)
            assert answer==k(x,z)==verified[3](x,z)
    values={}
    for trio in product(words,repeat=3):
        total=0
        for (r,s,t),hl,hr,k in a:
            x,y,z=(trio[j] for j in (r,s,t))
            total+=Q*hl(x,y)*hr(y,z)-k(x,z)
        values[trio]=total
    assert max(map(abs,values.values()))<=24*CUBIC
    for slot in ROLE_IDS:
        for x,y in product(words,repeat=2):
            assert sum(q[slot][w]*values[tuple((x,y)[:slot])+(w,)+tuple((x,y)[slot:])]
                       for w in words)==0
    normalizer=48*CUBIC
    squared=0
    norm=Fraction(0)
    for (x,y,z),term in values.items():
        ordinary=q[0][x]*q[1][y]*q[2][z]
        tilted=Fraction(ordinary,Q**3)*(1+Fraction(term,normalizer))
        norm+=tilted
        assert tilted>=0
        squared+=tilted*term
    assert norm==1 and squared>0
    for r,s in combinations(ROLE_IDS,2):
        x,y=words[:2]
        shift=min(q[r][x]*q[s][y],q[r][y]*q[s][x])
        def joint(a,b):
            if a in (x,y) and b in (x,y):
                return q[r][a]*q[s][b]+(shift if a==b else -shift)
            return q[r][a]*q[s][b]
        assert sum(joint(trio[r],trio[s])*q[3-r-s][trio[3-r-s]]*term
                   for trio,term in values.items())==0
    from types import SimpleNamespace
    target=[SimpleNamespace(line=line,cell=(0,r), word=words[(line+2*r)%len(words)])
            for line,r in product(range(8),ROLE_IDS)]
    sizes,book=geometry.index_slots(target)
    n=geometry.aligned_triples(*sizes,False)
    raw=0
    for k,l in zip(a,b,strict=True):
        chosen=production_moment(book,sizes,links,k,lambda:None)
        verify,den=audit_moment(target,links,l,lambda:None)
        assert chosen==verify and den==n
        raw+=chosen["raw"]
    assert raw>0
    return dict(exact_unit_corrections=3*len(words)**2, precise_triples=len(values),
                isolated_cases=3, raw_control=raw, planted_positive=True)


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise





def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        checks=qualify()
        path=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/path,"xb") as file:
            for r,split,folds in spans.fixture():
                file.write(encode(r))
        for audit in (False,True):
            receipt=run_once(path,base.sha(path),split,folds,out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(p["support"]["passes"] for v in result["views"].values() for p in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=checks, full_owned=True))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, "--audit" in sys.argv, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
