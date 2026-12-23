"""Forecast complete unfamiliar words from matched earlier-page edge rewrites."""
from collections import Counter, defaultdict
from hashlib import sha256
from functools import lru_cache
from itertools import product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2034 as inventory, E1740 as prior

base, page, encode = inventory.base, inventory.page, inventory.encode
bridge, markers = inventory.bridge, inventory.markers
SOURCE, VIEWS, MAPS = inventory.SOURCE, inventory.VIEWS, inventory.MAPS
OUT = "results/E2073"
REG = "data/metadata/E2073_registration.json"
PROTOCOL = "experiments/E2073_COMPLETE_EDGE_FORECAST_PROTOCOL.md"
CODE = "tools/E2073.py"
HARD_SECONDS = 240
MODELS = ("BASE","BEGINNING","ENDING")
CONTRASTS = (("BEGINNING_BASE",1,0),("ENDING_BASE",2,0),("BEGINNING_ENDING",1,2))
COHORTS = ("FULL","STRICT_NOVEL","ACTIVE_NOVEL")
ALPHABET = prior.whole.ALPHABET
RATE = prior.RATE
CAP_BYTES = 8*1024**2
MARGIN = .02
GUARD = 1e-10


def shape(word):
    return word.startswith("q"),word.endswith("y")


def family(word,beginning):
    size=min(len(word),2)
    retained=word[size:] if beginning else word[:-size]
    return retained,size,shape(word)


@lru_cache(maxsize=32768)
def capacity(key,beginning,audit):
    retained,n,flags=key
    out=[0,0]
    if audit:
        for block in product(ALPHABET,repeat=n):
            letters="".join(block)
            candidate=letters+retained if beginning else retained+letters
            if shape(candidate)==flags:
                out[prior.run_class(candidate,True)]+=1
    else:
        assert {"i","q","y","a"}<=set(ALPHABET)
        for block in product("iqya",repeat=n):
            letters="".join(block)
            candidate=letters+retained if beginning else retained+letters
            if shape(candidate)==flags:
                out[prior.run_class(candidate,False)]+=(len(ALPHABET)-3)**block.count("a")
    return tuple(out)


def known_counts(stock,beginning,audit):
    counts=defaultdict(lambda:[0,0])
    for w in stock:
        counts[family(w,beginning)][prior.run_class(w,audit)]+=1
    return dict(counts)


class Available:
    def __init__(self,known,beginning,audit):
        self.known=known
        self.beginning=beginning
        self.audit=audit
        self.active={}
        self.counts=[0,0]

    def observe(self,w,c,new_to_page,novel):
        key=family(w,self.beginning)
        if key not in self.active:
            total=capacity(key,self.beginning,self.audit)
            stock=self.known.get(key,(0,0))
            live=[a-b for a,b in zip(total,stock,strict=True)]
            assert all(x>=0 for x in live)
            self.active[key]=live
            for i,n in enumerate(live):
                self.counts[i]+=n
        if new_to_page and novel:
            self.active[key][c]-=1
            self.counts[c]-=1
            assert self.active[key][c]>=0

    def reachable(self,w,strictly_novel):
        return strictly_novel and family(w,self.beginning) in self.active


def mixed_weight(base,mass,hit,size):
    assert size>0 and base>0 and mass>0
    return (1-RATE)*base+(RATE*mass/size if hit else 0.)


def score_group(rows,fits,known,audit,budget):
    seen=defaultdict(Counter)
    seen_total=Counter()
    available={}
    ledger=[]
    for i,row in enumerate(rows):
        if i%100==0:
            budget()
        p,w,role,f=(row[k] for k in ("page","word","role","fold"))
        fit=fits[f]
        if p not in available:
            available[p]=tuple(Available(c,j==0,audit) for j,c in enumerate(known[f]))
        arms=available[p]
        width_class=int(bool(row["kind"]))
        raw,novel=prior.familiar.probabilities(fit,row,audit)
        assert novel==(w not in fit["stock"])
        different=not seen[p][w]
        strict=novel and different
        count_arrays=[tuple(x.counts) for x in arms]
        active=[all(counts[k]>0 for counts in count_arrays) for k in (0,1)]
        event_active=active[width_class]
        hits=[a.reachable(w,strict) for a in arms]
        mass=[fit["cells"][role][k]["class_mass"]*fit["calibration"][role][k]["unseen"] for k in (0,1)]
        eta=fit["eta"] if seen_total[p] else 0.
        copy=eta*seen[p][w]/seen_total[p] if seen_total[p] else 0.
        q=[raw[3]]*3
        if novel and event_active:
            c=width_class
            q[1:]=[mixed_weight(raw[3],mass[c],hit,table[c])
                   for hit,table in zip(hits,count_arrays,strict=True)]
        bits=[log2((1-eta)*x+copy) for x in q]
        assert all(x<=0 for x in bits)
        identity=sha256(encode([row["locus"],row["i"],markers.edits.word_hash(w)])).hexdigest()
        flags=int(strict)+2*int(event_active)+4*int(hits[0])+8*int(hits[1])+16*width_class
        reserve=(1-eta)*RATE*fsum(m for m,permit in zip(mass,active,strict=True) if permit)
        ledger.append([identity,flags,count_arrays,bits,reserve])
        for arm in arms:
            arm.observe(w,width_class,different,novel)
        seen[p][w]+=1
        seen_total[p]+=1
    return ledger


def decisions(test,deletions):
    mean,lo,hi=(test[k] for k in ("mean","low","high"))
    if mean>MARGIN+GUARD and lo>GUARD and min(deletions)>MARGIN+GUARD:
        return "POSITIVE"
    if mean<-MARGIN-GUARD and hi<-GUARD and max(deletions)<-MARGIN-GUARD:
        return "NEGATIVE"
    if max(abs(mean),abs(lo),abs(hi),*map(abs,deletions))<MARGIN-GUARD:
        return "EQUIVALENT"
    return "OPEN"


def assess(ledger,requested,audit,seed):
    chosen={}
    coverage=Counter()
    for g,rows in ledger.items():
        z=[r for r in rows if r[1]&requested==requested]
        if not z:
            continue
        chosen[g]=z
        for r in z:
            tag=r[1]
            if tag&1:
                k=((tag&12)>>2)
                coverage[("NEITHER","BEGINNING_ONLY","ENDING_ONLY","BOTH")[k] if tag&2 else "INACTIVE"]+=1
    count=sum(map(len,chosen.values()))
    support=dict(words=count,groups=len(chosen))
    scores={}
    tests={}
    if chosen:
        scores={k:fsum(fsum(r[3][j] for r in z)/len(z)
                          for z in chosen.values())/len(chosen) for j,k in enumerate(MODELS)}
    if len(chosen)>1:
        boot=base.reference_bootstrap if audit else base.bootstrap
        for j,(key,a,b) in enumerate(CONTRASTS):
            pairs=[dict(group=g,glyphs=len(rows),gain_bits=fsum(r[3][a]-r[3][b] for r in rows))
                   for g,rows in sorted(chosen.items())]
            point=[p["gain_bits"]/p["glyphs"] for p in pairs]
            deletion=[fsum(point[:k]+point[k+1:])/(len(point)-1) for k in range(len(point))]
            scored=boot(pairs,seed+j)["summary"]
            tests[key]=dict(effect=scored,status=decisions(scored,deletion),deletions=[min(deletion),max(deletion)])
    return dict(support=support,coverage=dict(coverage),mean_log_scores=scores,tests=tests)


def verdict(views):
    if not all(z["passes"] for z in views):
        return "UNASSESSABLE"
    primary=[v["panels"]["STRICT_NOVEL"]["tests"] for v in views]
    for model,direction in (("BEGINNING","POSITIVE"),("ENDING","NEGATIVE")):
        if all(k[model+"_BASE"]["status"]=="POSITIVE" and
               k["BEGINNING_ENDING"]["status"]==direction for k in primary):
            return model+"_ADVANTAGE"
    return "OPEN"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=prior.whole.project(entries[v],audit,budget)
        if not owned:
            assert len(rows)==(5000,12676)[vi]
        fits,training,stocks={}, {}, {}
        for f in sorted({r["fold"] for r in rows}):
            eligible=[r for r in rows if r["fold"]!=f]
            assert not {r["group"] for r in eligible}.intersection(r["group"] for r in rows if r["fold"]==f)
            fits[f],training[str(f)]=prior.fit(eligible,audit,budget)
            stocks[f]=tuple(known_counts(fits[f]["stock"],j==0,audit) for j in range(2))
            checkpoint(dict(stage="FIT_COMPLETE",view=v,fold=f,words=len(eligible)))
        groups=defaultdict(list)
        for row in rows:
            groups[row["group"]].append(row)
        ledger={}
        for g,subset in sorted(groups.items()):
            ledger[g]=score_group(subset,fits,stocks,audit,budget)
            checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,words=len(subset)))
        panels={k:assess(ledger,flag,audit,2073000+vi*100+10*i)
                for i,(k,flag) in enumerate(zip(COHORTS,(0,1,3),strict=True))}
        s,a=(panels[k]["support"] for k in ("STRICT_NOVEL","ACTIVE_NOVEL"))
        passed=s["words"]>=150 and s["groups"]>=20 and a["words"]>=60 and a["groups"]>=12
        views[v]=dict(passes=passed,panels=panels,ledger=ledger,fit=training,
                      reserved_mean=fsum(r[4] for z in ledger.values() for r in z)/len(rows))
    return dict(outcome=verdict(list(views.values())),views=views,
                source_policy_counts=policy,protected_access=False)


def qualify():
    for word in ("a","q","y","ii","qy","qii","qiy","iia","aiiia","abcfz","xizpy","oiior"):
        for beginning in (False,True):
            assert capacity(family(word,beginning),beginning,False)==capacity(family(word,beginning),beginning,True)
    for beginning in (False,True):
        head,tail=("aeby","cxby") if beginning else ("abcz","abbx")
        arm=Available(known_counts({head},beginning,False),beginning,False)
        assert not arm.reachable(tail,True)
        arm.observe(head,prior.run_class(head,False),True,False)
        assert arm.reachable(tail,True)==(family(head,beginning)==family(tail,beginning))
        counts=tuple(arm.counts)
        arm.observe(tail,prior.run_class(tail,False),True,True)
        after=tuple(arm.counts)
        arm.observe(tail,prior.run_class(tail,False),False,True)
        assert tuple(arm.counts)==after
        if family(head,beginning)==family(tail,beginning):
            assert sum(after)==sum(counts)-1
    stock={"qaqy","bcci","bbb"}
    sequence=("qaqy","qaby","qaby","abbi","abcy","bcci","aiby")
    for begin in (False,True):
        arm=Available(known_counts(stock,begin,True),begin,False)
        earlier=set()
        for word in sequence:
            explicit=set()
            for donor in earlier:
                kept,size,flags=family(donor,begin)
                for units in product(ALPHABET,repeat=size):
                    rendered="".join(units)
                    form=rendered+kept if begin else kept+rendered
                    if shape(form)==flags:
                        explicit.add(form)
            actual=explicit-stock-earlier
            reference=Counter(prior.run_class(w,True) for w in actual)
            assert tuple(arm.counts)==(reference[0],reference[1])
            assert arm.reachable(word,word not in stock|earlier)==(word in actual)
            arm.observe(word,prior.run_class(word,True),word not in earlier,word not in stock)
            earlier.add(word)
    probabilities=(.05,.06,.02,.07)
    assert abs(fsum(mixed_weight(p,.20,i<2,2) for i,p in enumerate(probabilities))-.20)<1e-14
    peak_rows=[["f"*64,31,[[26**12,26**12]]*2,[-123.45678901234567]*3,.12345678901234567]]*17676
    assert len(encode(peak_rows))<CAP_BYTES*3//4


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
        assert len(encode(result)) < CAP_BYTES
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
            for r,split,folds in prior.whole.fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p,digest,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert all(v["panels"]["ACTIVE_NOVEL"]["support"]["words"]>0 and v["reserved_mean"]>0
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["weighted alphabet classes against full literal enumeration",
                "off-fold stock and earlier-page exclusions, equal complete-word mixture mass",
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
