"""Test whether the outside word boundaries improve a held swap forecast."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2034 as inventory, E2053 as packing, E2037 as invented

base, page, encode = inventory.base, inventory.page, inventory.encode
bridge, markers = inventory.bridge, inventory.markers
SOURCE, VIEWS, MAPS = inventory.SOURCE, inventory.VIEWS, inventory.MAPS
OUT = "results/E2057"
REG = "data/metadata/E2057_registration.json"
PROTOCOL = "experiments/E2057_OUTSIDE_BOUNDARY_ORDER_PROTOCOL.md"
CODE = "tools/E2057.py"
HARD_SECONDS = 240
ALPHA = 16
ESTIMATORS = ("POSITION","INNER","FULL")
CONTRASTS = (("FULL_INNER",2,1),("FULL_POSITION",2,0),("INNER_POSITION",1,0))
UNKNOWN = ""


def qy(word):
    return int(word.startswith("q"))+2*int(word.endswith("y"))


def role(i, n):
    return 0 if i==0 else 2 if i==n-1 else 1


def state(word, i, width, n):
    return (role(i,n),*width[word],qy(word))


def bin_for(i,n):
    return 8*i//n


def observe(lines, units, widths, budget):
    stock, positions, edges = Counter(), Counter(), [Counter(),Counter()]
    for i,(locus,words) in enumerate(lines):
        if i%128==0:
            budget()
        n=len(words)
        states=[state(w,j,widths,n) for j,w in enumerate(words)]
        for j in range(1,n-1):
            key=states[j][1:]
            stock[key,words[j]]+=1
            positions[key,bin_for(j,n),words[j]]+=1
        for j,(a,b) in enumerate(zip(words,words[1:])):
            key=states[j],states[j+1]
            for axis, form in enumerate(units):
                edges[axis][key,form[a][-1],form[b][0]]+=1
    return [stock,positions,*edges]


class Fit:
    def __init__(self, tallies):
        stock,self.slot,*edges=tallies
        self.word = defaultdict(Counter)
        for (key,w),count in stock.items():
            self.word[key][w] = count
        self.words={k:(x.total()+len(x)+1) for k,x in self.word.items()}
        self.boundaries=[Boundary(x) for x in edges]

    def placement(self,w,i,n,width):
        key=(*width[w],qy(w))
        pool=self.word.get(key,Counter())
        prior=F(pool[w]+1,self.words.get(key,1))
        return self.slot[key,bin_for(i,n),w]+ALPHA*prior


class Boundary:
    def __init__(self, tallies):
        self.joint=defaultdict(Counter)
        self.left=defaultdict(Counter)
        self.right=defaultdict(Counter)
        self.totals=Counter()
        self.global_joint,self.global_left,self.global_right=Counter(),Counter(),Counter()
        vocabulary={UNKNOWN}
        for (key,x,y),n in tallies.items():
            self.joint[key][x,y]+=n
            self.left[key][x]+=n
            self.right[key][y]+=n
            self.totals[key]+=n
            self.global_joint[x,y]+=n
            self.global_left[x]+=n
            self.global_right[y]+=n
            vocabulary.update((x,y))
        self.alphabet=frozenset(vocabulary)
        self.a=len(self.alphabet)
        self.smooth_total=self.global_joint.total()+self.a**2

    def odds(self,key,x,y,audit):
        x = x if x in self.alphabet else UNKNOWN
        y = y if y in self.alphabet else UNKNOWN
        j,l,r = self.joint.get(key,Counter()),self.left.get(key,Counter()),self.right.get(key,Counter())
        n = self.totals[key]+ALPHA
        z = self.smooth_total
        bg = self.global_joint[x,y]+1
        bx = self.global_left[x]+self.a
        by = self.global_right[y]+self.a
        if audit:
            joint = (j[x,y]+ALPHA*F(bg,z))/n
            left = (l[x]+ALPHA*F(bx,z))/n
            right = (r[y]+ALPHA*F(by,z))/n
            return joint/(left*right)
        return F((j[x,y]*z+ALPHA*bg)*n*z,(l[x]*z+ALPHA*bx)*(r[y]*z+ALPHA*by))


def predict(words,i,model,units,widths,axis,audit):
    n=len(words)
    x,a,b,y=words[i-1:i+3]
    assert a!=b and widths[a]==widths[b] and qy(a)==qy(b)
    form=units[axis]
    edge=model.boundaries[axis]
    keys=[(state(left,j,widths,n),state(right,j+1,widths,n))
          for j,(left,right) in enumerate(zip((x,a,b),(a,b,y)),i-1)]

    def factors(q):
        w=(x,*q,y)
        return [edge.odds(k,form[p][-1],form[r][0],audit)
                for k,p,r in zip(keys,w[:-1],w[1:],strict=True)]

    aa=model.placement(a,i,n,widths)
    ab=model.placement(a,i+1,n,widths)
    ba=model.placement(b,i,n,widths)
    bb=model.placement(b,i+1,n,widths)
    candidate=factors((a,b))
    alternate=factors((b,a))
    if audit:
        base_odds=aa*bb/(ab*ba)
        factor_odds=[p/q for p,q in zip(candidate,alternate,strict=True)]
        inside=base_odds*factor_odds[1]
        values=(base_odds,inside,inside*factor_odds[0]*factor_odds[2])
        ans=[x/(1+x) for x in values]
    else:
        anchor,reverse=aa*bb,ab*ba
        forward=(anchor,anchor*candidate[1],anchor*prod(candidate))
        backward=(reverse,reverse*alternate[1],reverse*prod(alternate))
        ans=[p/(p+q) for p,q in zip(forward,backward,strict=True)]
    assert all(0<x<1 for x in ans)
    return ans


def assess(ledger,axis,audit,seed):
    rows={g:[tuple(F(x) for x in row[2][axis]) for row in r["windows"]]
          for g,r in ledger.items() if r["windows"]}
    contrasts={}
    for i,(tag,left,right) in enumerate(CONTRASTS):
        informative={g:sum(row[left]!=row[right] for row in z) for g,z in rows.items()}
        support=dict(queries=sum(map(len,rows.values())),groups=len(rows),
                     responsive=sum(informative.values()),responsive_groups=sum(n>0 for n in informative.values()))
        passes=(support["queries"]>=100 and support["groups"]>=20 and
                support["responsive"]>=50 and support["responsive_groups"]>=15)
        test=contrasts[tag]=dict(status="UNASSESSABLE",support=support|dict(passes=passes))
        if passes:
            sample={g:packing.pack(F(fsum(log2(z[left]/z[right]) for z in vals)/len(vals)))
                    for g,vals in rows.items()}
            effect=inventory.roles.statistic(sample,seed+i,audit,F(1,100))
            test.update(status=inventory.replacement.decision(effect),effect=effect)
    flips=sum((p[1]-F(1,2))*(p[2]-F(1,2))<0 for z in rows.values() for p in z)
    mean_scores={}
    if rows:
        mean_scores={name:fsum(fsum(log2(z[i]) for z in zs)/len(zs) for zs in rows.values())/len(rows)
                     for i,name in enumerate(ESTIMATORS)}
    return dict(contrasts=contrasts,mean_log_scores=mean_scores,strict_flips=flips,
                roster={k:sum(row["counts"][k] for row in ledger.values())
                        for k in ("windows","identical","matched","different")})


def verdict(panels):
    states=[p["contrasts"][k]["status"] for p in panels for k in ("FULL_INNER","FULL_POSITION")]
    if all(s=="POSITIVE" for s in states):
        return "OUTSIDE_BOUNDARY_GAIN"
    if "UNASSESSABLE" in states:
        return "UNASSESSABLE"
    return "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        canonical,inverse={},{}
        groups=defaultdict(list)
        for locus,row in sorted(entries[v].items()):
            bridge.remember(zip(row["tokens"],row["units"],strict=True),canonical,inverse)
            groups[row["group"]].append((locus,tuple(row["tokens"])))
        units=({w:tuple(w) for w in canonical},canonical)
        widths={w:(len(w),len(u)) for w,u in canonical.items()}
        all_lines=[r for z in groups.values() for r in z]
        token_count=sum(len(words) for _,words in all_lines)
        if not owned:
            assert (len(all_lines),token_count)==((682,5682),(1575,14251))[vi]
        full=observe(all_lines,units,widths,budget) if audit else None
        records,binding={},{}
        for f in sorted({folds[g] for g in groups}):
            train=sorted(g for g in groups if folds[g]!=f)
            held=sorted(g for g in groups if folds[g]==f)
            if audit:
                local=observe([row for g in held for row in groups[g]],units,widths,budget)
                tally=[x-y for x,y in zip(full,local,strict=True)]
                assert all(y.total()+n.total()==x.total() for x,y,n in zip(full,local,tally,strict=True))
            else:
                tally=observe([row for g in train for row in groups[g]],units,widths,budget)
            binding[str(f)]=dict(train=train,held=held,
                                 fits_sha=sha256(encode([sorted(t.items()) for t in tally])).hexdigest())
            fit=Fit(tally)
            for g in held:
                counts=dict.fromkeys(("windows","identical","matched","different"),0)
                windows=[]
                for locus,words in groups[g]:
                    tag=sha256(encode(locus)).hexdigest()
                    for i in range(1,len(words)-2):
                        a,b=words[i:i+2]
                        counts["windows"]+=1
                        if widths[a]!=widths[b] or qy(a)!=qy(b):
                            counts["different"]+=1
                        elif a==b:
                            counts["identical"]+=1
                        else:
                            counts["matched"]+=1
                            p=[list(map(str,predict(words,i,fit,units,widths,m,audit))) for m in range(2)]
                            windows.append([tag,i,p])
                    budget()
                assert counts["windows"]==counts["identical"]+counts["matched"]+counts["different"]
                records[g]=dict(counts=counts,windows=windows)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,fold=f,group=g,scored=counts["matched"]))
        panels={m:assess(records,i,audit,2057000+100*vi+10*i) for i,m in enumerate(MAPS)}
        views[v]=dict(ledger=records,panels=panels,fits=binding,lines=len(all_lines),words=token_count)
    return dict(outcome=verdict([x for v in views.values() for x in v["panels"].values()]),
                views=views,source_policy_counts=policy,protected_access=False)


def qualify():
    words=("x","ab","cd","y")
    units={w:tuple(w) for w in words}
    widths={w:(len(w),len(w)) for w in words}
    edges=Counter()
    for i,(a,b) in enumerate(zip(words,words[1:])):
        key=state(a,i,widths,4),state(b,i+1,widths,4)
        edges[key,units[a][-1],units[b][0]]=10
    fit=Fit([Counter(),Counter(),edges,edges])
    a=predict(words,1,fit,(units,units),widths,0,False)
    b=predict(words,1,fit,(units,units),widths,0,True)
    assert a==b and a[0]==F(1,2) and F(1,2)<a[1]<a[2]
    flipped=(words[0],words[2],words[1],words[3])
    assert all(x+y==1 for x,y in zip(a,predict(flipped,1,fit,(units,units),widths,0,False),strict=True))
    neutral=Fit([Counter()]*4)
    assert predict(words,1,neutral,(units,units),widths,1,True)==[F(1,2)]*3
    for audit in (False,True):
        assert assess({},0,audit,2057000)["contrasts"]["FULL_INNER"]["status"]=="UNASSESSABLE"
        t=[["1/2","1/2","3/4"],["1/2","1/2","3/4"]]
        ledger={str(g):dict(windows=[["a",i,t] for i in range(6)],
                            counts=dict(windows=6,identical=0,matched=6,different=0)) for g in range(20)}
        q=assess(ledger,0,audit,2057000)
        assert q["contrasts"]["FULL_INNER"]["status"]=="POSITIVE"
        assert q["contrasts"]["FULL_POSITION"]["status"]=="POSITIVE"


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
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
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
        qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r,split,folds in invented.fixture():
                tokens,units,spans=(r[k].copy() for k in ("tokens","units","spans"))
                for i,word in enumerate(("xx","ab","cd","yy")):
                    tokens[i]=word
                    units[i]=["A"+"123456789abcdefghijklmnopq"[ord(c)-ord("a")] for c in word]
                    spans[i]=[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
                f.write(encode(r | dict(tokens=tokens,units=units,spans=spans)))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(x["roster"]["matched"]>=100
                   for v in result["views"].values() for x in v["panels"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["proper dual orientations, reverse complement and neutral law",
                "outside boundary advantage, direct and odds product algebra, fold identities and fixed support",
                "complete normal-path invented archive passes and real receipt"]))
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
