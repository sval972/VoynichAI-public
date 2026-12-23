"""Test input-specific replacement fragments outside their exact shorter word."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2031 as replacement

spans, bridge, base, page, encode = (replacement.spans,replacement.bridge,replacement.base,
                                   replacement.page,replacement.encode)
ref, markers, roles = replacement.ref,replacement.markers,replacement.roles
SOURCE,VIEWS,MAPS = replacement.SOURCE,replacement.VIEWS,replacement.MAPS
OUT = "results/E2037"
REG = "data/metadata/E2037_registration.json"
PROTOCOL = "experiments/E2037_REPLACEMENT_FRAGMENT_TRANSFER_PROTOCOL.md"
CODE = "tools/E2037.py"
HARD_SECONDS = 600
STRENGTH = 20
ANCHORS = (((30633,699),(30633,1043)),((220169,4712),(220169,6694)))


def sites(short,longer,audit):
    n=len(short)
    assert len(longer)==n+1
    if audit:
        ix=[i for i in range(n) if short[:i]==longer[:i] and short[i+1:]==longer[i+2:]]
    else:
        left=next((i for i,(a,b) in enumerate(zip(short,longer)) if a!=b),n)
        right=next((i for i,(a,b) in enumerate(zip(reversed(short),reversed(longer))) if a!=b),n)
        ix=range(max(0,n-1-right),min(left+1,n))
    return tuple((short[i],longer[i:i+2]) for i in ix)


def shape_graph(graph, units, widths, audit):
    table = defaultdict(dict)
    possible=set()
    for a,b in graph.edges[-1]:
        short,longer=(a,b) if len(units[a])<len(units[b]) else (b,a)
        permitted=sites(units[short],units[longer],audit)
        assert permitted and longer not in table[short]
        table[short][longer]=permitted
        possible.update(y for _,y in permitted)
    neighborhoods=defaultdict(dict)
    for short,edges in table.items():
        for longer,edith in edges.items():
            neighborhoods[short,widths[longer]][longer]=edith
    return table,neighborhoods,possible


def count_pairs(target, graph, audit):
    counts=Counter()
    output = defaultdict(lambda:defaultdict(Counter))
    for r in target:
        output[r.line][r.cell[1]][r.word] += 1
    if audit:
        total=0
        for one,two in combinations(output.values(),2):
            for a, al in one.items():
                for b, bl in two.items():
                    if a==b:
                        continue
                    total+=al.total()*bl.total()
                    for u,n in al.items():
                        for v,k in bl.items():
                            if v in graph.get(u,()):
                                counts[u,v,a,b]+=n*k
                            if u in graph.get(v,()):
                                counts[v,u,b,a]+=n*k
    else:
        combined=defaultdict(Counter)
        for line in output.values():
            for r,words in line.items():
                combined[r].update(words)
        total=0
        for a,al in combined.items():
            for b,bl in combined.items():
                if a==b:
                    continue
                across=al.total()*bl.total()-sum(line[a].total()*line[b].total() for line in output.values()
                                                if a in line and b in line)
                total+=across
                for u,n in al.items():
                    for v in graph.get(u,()):
                        if bl[v]:
                            x=n*bl[v]-sum(line[a][u]*line[b][v] for line in output.values() if a in line and b in line)
                            if x:
                                counts[u,v,a,b]+=x
        assert total%2==0
        total//=2
    assert 0<=sum(counts.values())<=total
    return total,counts


class Transfer:
    def __init__(self, data, graph, possible):
        self.transitions=Counter()
        self.removals=Counter()
        self.outputs=Counter()
        self.excluded=defaultdict(Counter)
        for (a,b),n in data.items():
            labels=graph[a][b]
            amount=Fraction(n,len(labels))
            for u,y in labels:
                self.transitions[u,y]+=amount
                self.removals[u]+=amount
                self.outputs[y]+=amount
                self.excluded[a][u,y]+=amount
        self.grand=self.outputs.total()
        self.uniform=Fraction(1,max(1,len(possible)))
        self.cache={}

    def count(self, shorter):
        if shorter not in self.cache:
            exclusion=self.excluded[shorter]
            u_totals,y_totals=Counter(),Counter()
            for (u,y),n in exclusion.items():
                u_totals[u]+=n
                y_totals[y]+=n
            self.cache[shorter]=exclusion,u_totals,y_totals,exclusion.total()
        return self.cache[shorter]

    def rate(self, shorter, site):
        exact,removed,produced,all_=self.count(shorter)
        u,y=site
        y_total=self.outputs[y]-produced[y]
        u_total=self.removals[u]-removed[u]
        pair=self.transitions[u,y]-exact[u,y]
        assert 0<=pair<=min(y_total,u_total) and 0<=y_total<=self.grand-all_
        out=(y_total+self.uniform)/(1+self.grand-all_)
        shared=(pair+STRENGTH*out)/(STRENGTH+u_total)
        return out,shared


def model(q, index, shorter, transfer):
    weights=[{}, {}, {}]
    for longer, proposed in index.items():
        across = [transfer.rate(shorter,s) for s in proposed]
        values = [Fraction(1),*(sum(row[k] for row in across)/len(across) for k in (0,1))]
        for row,weight in zip(weights,values,strict=True):
            row[longer]=q[longer]*weight
    return [{v:p/row_total for v,p in row.items()}
            for row in weights if (row_total:=sum(row.values()))]


def assess(ledger, m, seed, audit):
    raw={g:[p for page_ in subset.values() for p in page_] for g,subset in ledger.items()}
    groups={}
    for group,parts in raw.items():
        logs=[log for p in parts for log in p[m]["records"] if log[1]>=2]
        if not logs:
            continue
        n=sum(r[0] for r in logs)
        groups[group]=dict(choices=n,mechanism=sum(r[0] for r in logs if r[2]),
            gain=[fsum(r[0]*log2(r[j]/r[3]) for r in logs)/n for j in (4,5)])
    choices=sum(r["choices"] for r in groups.values())
    mech=sum(r["mechanism"] for r in groups.values())
    support=dict(pairs=sum(p[m]["pairs"] for ps in raw.values() for p in ps),
                 observed=sum(p[m]["events"] for ps in raw.values() for p in ps),
                 choices=choices,groups=len(groups),mechanism=mech,
                 mechanism_groups=sum(r["mechanism"]>0 for r in groups.values()))
    support["passes"]=(choices>=100 and len(groups)>=20 and mech>=50 and support["mechanism_groups"]>=15)
    if not support["passes"]:
        return dict(groups=groups,support=support,status="UNASSESSABLE")
    contrasts=("OUTPUT_BASE","PAIR_BASE","PAIR_OUTPUT","OUTPUT_PAIR")
    def values(record):
        a,b=record["gain"]
        return a,b,b-a,a-b
    effects={name:roles.inference.interval({g:values(z)[i] for g,z in groups.items()},seed+i,audit,.01)
             for i,name in enumerate(contrasts)}
    status="OPEN"
    if effects["PAIR_BASE"]["positive"] and effects["PAIR_OUTPUT"]["positive"]:
        status="PAIR"
    if effects["OUTPUT_BASE"]["positive"] and effects["OUTPUT_PAIR"]["positive"]:
        status="OUTPUT"
    return dict(groups=groups,support=support,status=status,effects=effects)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        pages=defaultdict(lambda:defaultdict(list))
        for locus,row in sorted(entries[v].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus,row["tokens"]))
        typed={w:tuple(w) for w in canonical}
        widths={w:(len(typed[w]),len(c)) for w,c in canonical.items()}
        alphabet={c:chr(0xe000+i) for i,c in enumerate(sorted({a for w in canonical.values() for a in w}))}
        frames={g:{p:ref.parity.divide(rows,audit) for p,rows in b.items()} for g,b in pages.items()}
        ledger, metadata={},{}
        for f in sorted({folds[g] for g in pages}):
            other={g for g in pages if folds[g]!=f}
            fit=ref.hidden.WidthFit([x for g,b in pages.items() if g in other for rows in b.values() for x in rows])
            words=sorted(fit.familiar)
            old,fig=bridge.graph_pair(words,canonical,alphabet,audit)
            data={}
            for m,units in zip(MAPS,(typed,canonical),strict=True):
                graph=spans.new_graph(old[m],words,units,audit,budget)
                assignments,options,possible=shape_graph(graph,units,widths,audit)
                counts=Counter()
                for g in sorted(other):
                    for parity in frames[g].values():
                        for raw_side in parity:
                            side=replacement.admit(raw_side,fit,False)
                            _,events=count_pairs(side,assignments,audit)
                            for (a,b,_,_),n in events.items():
                                counts[a,b]+=n
                    budget()
                data[m]=(assignments,options,Transfer(counts,assignments,possible))
            metadata[str(f)]=fig|dict(training_groups=sorted(other),training_events={m:str(obj.grand) for m,(_,_,obj) in data.items()})
            checkpoint(dict(view=v,stage="FRAGMENT_MODELS",fold=f,types=len(words)))
            for g,book in sorted(frames.items()):
                if folds[g]!=f:
                    continue
                dest=ledger[g]={}
                for p,halves in book.items():
                    dest[p]=[]
                    admitted=[replacement.admit(x,fit,False) for x in halves]
                    for i,target in enumerate(admitted):
                        events={m:count_pairs(target,gs,audit) for m,(gs,_,_) in data.items()}
                        active_roles={b for _,case in events.values() for _,_,_,b in case}
                        packed={r:bridge.bound.fitpack.integer_law(q,audit) for r,q in
                                ref.local_profiles(admitted[1-i],fit,sorted(active_roles),audit).items()}
                        part={}
                        for m,(n,case) in events.items():
                            assn,options,transfer=data[m]
                            records=[]
                            cached={}
                            for (short,longer,_,rl),amount in sorted(case.items()):
                                key=short,widths[longer]
                                k=key,rl
                                if k not in cached:
                                    laws=model(packed[rl],options[key],short,transfer)
                                    assert len(laws)==3 and all(sum(law.values())==1 for law in laws)
                                    cached[k]=laws
                                laws=cached[k]
                                records.append([amount,len(options[key]),int(laws[1]!=laws[2]),
                                     *(float(q[longer]) for q in laws),len(assn[short][longer])])
                            part[m]=dict(pairs=n,events=sum(case.values()),records=records)
                        assert part[MAPS[0]]["pairs"]==part[MAPS[1]]["pairs"]
                        dest[p].append(part)
                        budget()
                checkpoint(dict(view=v,stage="GROUP_COMPLETE",group=g,fold=f,pages=len(book)))
        panels={}
        for mi,m in enumerate(MAPS):
            panel=assess(ledger,m,2037000+100*vi+10*mi,audit)
            if not owned:
                assert tuple(panel["support"][k] for k in ("pairs","observed"))==ANCHORS[vi][mi]
            panels[m]=panel
        views[v]=dict(panels=panels,ledger=ledger,fits=metadata)
    statuses=[p["status"] for v in views.values() for p in v["panels"].values()]
    outcome=("UNASSESSABLE" if "UNASSESSABLE" in statuses else
             "INPUT_SPECIFIC" if all(s=="PAIR" for s in statuses) else
             "OUTPUT_ONLY" if all(s=="OUTPUT" for s in statuses) else "OPEN")
    return dict(outcome=outcome,views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    from itertools import product
    words = [tuple(x) for n in range(2,6) for x in product("ab",repeat=n)]
    for a in words:
        for b in words:
            if len(b)==len(a)+1:
                assert sites(a,b,False)==sites(a,b,True)
    assignments = {
        "uav":{"ubcv":(("a",tuple("bc")),),"uefv":(("a",tuple("ef")) ,)},
        "maz":{"mbcz":(("a",tuple("bc")),)},
        "mdz":{"mefz":(("d",tuple("ef")),)},
    }
    source={("uav","uefv"):500,("maz","mbcz"):100,("mdz","mefz"):100}
    model_fit=Transfer(source,assignments,{tuple("bc"),tuple("ef")})
    base_law,output,paired=model({"ubcv":1,"uefv":1},assignments["uav"],"uav",model_fit)
    assert base_law==output=={"ubcv":Fraction(1,2),"uefv":Fraction(1,2)}
    assert paired["ubcv"]==Fraction(11,12) and sum(paired.values())==1
    empty=Transfer({},assignments,{tuple("bc"),tuple("ef")})
    assert len({tuple(x.items()) for x in model({"ubcv":1,"uefv":1},assignments["uav"],"uav",empty)})==1
    sample = [r for i,line in enumerate((("uav","a","ubcv"),("uefv","uav","a")))
              for r in ref.half.span(f"toy.{i+1}",line)]
    a=count_pairs(sample,assignments,False)
    assert a==count_pairs(sample,assignments,True)
    assert a==(6,Counter({("uav","ubcv",1,2):1}))
    for audit in (False,True):
        scopes={f"g{i}":{"p":[{"TYPED":dict(pairs=10,events=5,records=[[5,2,1,.5,.5,.9,1]])}]}
                for i in range(25)}
        assert assess(scopes,"TYPED",2037000,audit)["status"]=="PAIR"
        assert assess({},"TYPED",2037000,audit)["status"]=="UNASSESSABLE"


def fixture():
    from tools import E2013 as prior

    for row,split,folds in prior.fixture():
        p,_=row["locus_id"].split(".",1)
        folio=int(p[1:-1])
        left,right=("hx","ko","lw","mp")[(folio//2)%4]
        base_unit,added=("d","ef") if p.endswith("v") else ("a","bc")
        short,longer=left+base_unit+right,left+added+right
        words,units,offsets=(row[k].copy() for k in ("tokens","units","spans"))
        for i,w in ((0,short),(1,short),(4,longer),(6,longer)):
            words[i]=w
            units[i]=["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in w]
            offsets[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
        yield row|dict(tokens=words,units=units,spans=offsets),split,folds


def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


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
        assert len(encode(result)) < 8 * 1024**2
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
        qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(x["support"]["passes"] for v in result["views"].values() for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact site masks and normalized transfer probabilities","short-source exclusion and missing-family fallback",
                                "real producer receipt and decision branches","both full invented record and scoring paths"]))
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
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
