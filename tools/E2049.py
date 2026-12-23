"""Compare the known expansion site's cue against complete written-word probabilities."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import fsum, lcm, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2045 as previous, E2046 as historical

base,page,encode,roles=previous.base,previous.page,previous.encode,previous.roles
edits,archive,SOURCE=previous.edits,previous.archive,previous.SOURCE
OUT="results/E2049"
REG="data/metadata/E2049_registration.json"
PROTOCOL="experiments/E2049_HISTORICAL_WHOLE_WORD_SITE_PROTOCOL.md"
CODE="tools/E2049.py"
HARD_SECONDS=480
MARGIN=F(1,50)
MODES=("BASE","REPLACE","INSERT","SCARCITY")
CONTRASTS=(("REPLACE_BASE",1,0),("INSERT_BASE",2,0),("REPLACE_INSERT",1,2),("BASE_SCARCITY",0,3))



class WrittenLaw:
    def __init__(self,page_counts,budget):
        alphabet=sorted({c for w in page_counts for c in w})
        self.code={c:i for i,c in enumerate(alphabet)}
        self.unknown=len(alphabet)
        self.stop=self.unknown+1
        self.start=self.stop+1
        self.emit=range(self.stop)
        n=self.start+1
        counts=[[1]*(self.stop+1) for _ in range(n)]
        for i,(w,weight) in enumerate(sorted(page_counts.items())):
            seq=[self.start,*[self.code[c] for c in w],self.stop]
            for a,b in zip(seq,seq[1:]):
                counts[a][b]+=weight
            if i%128==0:
                budget()
        sizes=list(map(sum,counts))
        common=lcm(*sizes)
        self.matrix=[[x*(common//den) for x in row] for row,den in zip(counts,sizes,strict=True)]
        assert all(sum(r)==common and min(r)>0 for r in self.matrix)
        self.square_cache={}
        self.cube_cache={}

    def square(self,left,right):
        key=left,right
        if key not in self.square_cache:
            t=self.matrix
            self.square_cache[key]=sum(t[left][a]*t[a][right] for a in self.emit)
        return self.square_cache[key]

    def cube(self,left,right):
        key=left,right
        if key not in self.cube_cache:
            self.cube_cache[key]=sum(self.matrix[left][a]*self.square(a,right) for a in self.emit)
        return self.cube_cache[key]

    def restricted(self,left,right,old,audit):
        tab=self.matrix
        if old is None:
            return self.cube(left,right)
        if audit:
            return sum(tab[left][a]*(self.square(a,right)-tab[a][old]*tab[old][right])
                       for a in self.emit if a!=old)
        return (self.cube(left,right)-tab[left][old]*self.square(old,right)
                -self.square(left,old)*tab[old][right]+tab[left][old]*tab[old][old]*tab[old][right])

    def site_weights(self,w,audit):
        seq=[self.start,*[self.code.get(c,self.unknown) for c in w],self.stop]
        ans=[]
        for j,c in enumerate(w):
            l,s,r=seq[j:j+3]
            number=self.restricted(l,r,self.code.get(c),audit)
            assert number>0
            ans.append(F(number,self.matrix[l][s]*self.matrix[s][r]))
        return ans


def pool(weights):
    denominator=sum(weights)
    assert denominator
    return tuple(F(w,denominator) for w in weights)


def background(w,written,model,spelling,audit):
    lexical=[]
    n=len(w)
    for j,s in enumerate(w):
        a,b=w[:j],w[j+1:]
        source=model[2].get((n,j,a,b),{})
        lexical.append(sum(written[a+y+b] for y in source if s not in y))
    open_=pool(spelling.site_weights(w,audit))
    if any(lexical):
        fitted=pool(lexical)
        raw=tuple((a+b)/2 for a,b in zip(open_,fitted,strict=True))
    else:
        raw=open_
    assert sum(raw)==1 and min(raw)>0
    return raw,sum(lexical)>0,sum(x>0 for x in lexical)


def forecasts(w,written,model,table,spelling,audit):
    base_,has_lex,present_sites=background(w,written,model,spelling,audit)
    rarity,replace,insert=historical.salience(model,table,w)
    models=[base_]
    for site in (replace,insert):
        models.append(pool([p*f/r for p,f,r in zip(base_,site,rarity,strict=True)]))
    models.append(rarity)
    active=[models[a]!=models[b] for _,a,b in CONTRASTS]
    leaders=[historical.unique_best(law) for law in models]
    return models,active,leaders,has_lex,present_sites


def score(model,table,written,spelling,row,audit,cached):
    status,_,_,_,j,_=previous.known.location(row,audit)
    if status!="EXACT_MARKER":
        return None
    w=row["facs"]
    if w not in cached:
        cached[w]=forecasts(w,written,model,table,spelling,audit)
    arms,active,leaders,has_lex,present_sites=cached[w]
    answer=row["dipl"]
    probs=[float(q[j]) for q in arms]
    assert min(probs)>0 and max(probs)<=1
    return [w not in written,has_lex,present_sites,answer in written,active,probs,
            [historical.code_match(leads,j) for leads in leaders],j,len(w),
            all(c in model[1] for c in answer[j:j+2])]



def assessment(ledger,novel,seed,audit):
    cohort={p:[r for r in book.values() if r[0] or not novel] for p,book in ledger.items()}
    cohort={p:rows for p,rows in cohort.items() if rows}
    all_=[r for rows in cohort.values() for r in rows]
    tests={}
    for i,(name,left,right) in enumerate(CONTRASTS):
        counts={p:sum(r[4][i] for r in rows) for p,rows in cohort.items()}
        support=dict(cases=len(all_),pages=len(cohort),informative=sum(counts.values()),
                     informative_pages=sum(x>0 for x in counts.values()))
        support["passes"]=len(all_)>=100 and len(cohort)>=25 and support["informative"]>=100 and support["informative_pages"]>=25
        test=tests[name]=dict(support=support,status="UNASSESSABLE")
        if support["passes"]:
            values={p:[F(fsum(log2(r[5][left]/r[5][right]) for r in rows)/len(rows))]*2 for p,rows in cohort.items()}
            effect=roles.statistic(values,seed+i,audit,MARGIN)
            test.update(effect=effect,status=edits.decision(effect))
    heads={name:historical.tallies(r[6][i] for r in all_) for i,name in enumerate(MODES)}
    return dict(cases=len(all_),pages=len(cohort),lexical_count=sum(r[1] for r in all_),
                lexical_multisite=sum(r[2]>=2 for r in all_),answer_in_written=sum(r[3] for r in all_),
                other=sum(not r[9] for r in all_),sites=heads,tests=tests)


def evaluate(raw,audit,budget,checkpoint,owned):
    pages,marked,identity,counts=previous.source_projection(raw,checkpoint,budget,owned)
    folds={p:previous.fold_for(p) for p in pages}
    ledger,binding={},{}
    for f in sorted(set(folds.values())):
        fit_pages=sorted(p for p,k in folds.items() if k!=f)
        held=sorted(p for p,k in folds.items() if k==f)
        written=Counter()
        for p in fit_pages:
            written.update(pages[p])
        model=previous.fit(written,audit,budget)
        table=historical.site_fit(model,audit,budget)
        spelling=WrittenLaw(written,budget)
        binding[str(f)]=dict(training_pages=fit_pages,held_pages=held,written_types=len(model[0]),
            alphabet_count=len(model[1]),fit_sha=sha256(encode(sorted(model[0]))).hexdigest(),
            weighted_sha=sha256(encode(sorted(written.items()))).hexdigest())
        checkpoint(dict(stage="WRITTEN_ONLY_FIT",fold=f,types=len(model[0]),pages=len(fit_pages)))
        cached={}
        for p in held:
            dest=ledger[p]={}
            for line in marked.get(p,()):
                row=json.loads(line)
                measured=score(model,table,written,spelling,row,audit,cached)
                if measured is not None:
                    key=sha256(encode([row["record_id"],row["byte_start"]])).hexdigest()
                    dest[key]=measured
                budget()
            checkpoint(dict(stage="MARKED_PAGE_SCORED",page=p,fold=f,cases=len(dest)))
    tests={name:assessment(ledger,novel,2049000+10*i,audit)
           for i,(name,novel) in enumerate((("ALL",False),("UNSEEN",True)))}
    if not owned:
        for name,n,o in (("ALL",9231,6),("UNSEEN",1507,0)):
            p=tests[name]
            assert p["cases"]==n and p["pages"]==123 and p["other"]==o
            assert p["sites"]["SCARCITY"]==({"correct":5682,"wrong":3272,"abstain":277} if name=="ALL"
                                            else {"correct":782,"wrong":651,"abstain":74})
    result=tests["ALL"]["tests"]
    primary=[result[k]["status"] for k in ("REPLACE_BASE","REPLACE_INSERT")]
    outcome=("SITE_SIGNAL" if all(x=="POSITIVE" for x in primary) else "REPLACEMENT_LOSES" if "NEGATIVE" in primary
             else "UNASSESSABLE" if "UNASSESSABLE" in primary else "OPEN")
    return dict(outcome=outcome,ledger=ledger,counts=counts,source_manifest=identity,
                folds=binding,models=tests,protected_access=False)



def fixture():
    yield from historical.fixture()


def direct_spelling_sites(word,law):
    t=law.matrix
    original=[law.code.get(c,law.unknown) for c in word]
    masses=[]
    for j,c in enumerate(word):
        allowed=[a for a in law.emit if a!=law.code.get(c)]
        mass=0
        for a,b in product(allowed,repeat=2):
            changed=[law.start,*original[:j],a,b,*original[j+1:],law.stop]
            mass+=prod(t[x][y] for x,y in zip(changed,changed[1:]))
        masses.append(mass)
    return pool(masses)


def qualify():
    counts=Counter({"lxa":4,"mxa":2,"nxa":3,"lpqa":2,"mpqa":3,"npqa":2,
                    "kzza":5,"rzza":4,"szza":5,"ava":1,"bva":1})
    law=WrittenLaw(counts,lambda:None)
    for w in ("lxa","txa","xl","xqlm"):
        for audit in (False,True):
            assert pool(law.site_weights(w,audit))==direct_spelling_sites(w,law)
    for audit in (False,True):
        model=previous.fit(counts,audit,lambda:None)
        table=historical.site_fit(model,audit,lambda:None)
        q,has,sites=background("lxa",counts,model,law,audit)
        assert has and sites==1 and q[1]>F(1,2) and sum(q)==1
        q,has,sites=background("txa",counts,model,law,audit)
        assert not has and sites==0 and q==direct_spelling_sites("txa",law)
        target=previous.known.prior.example("toy-p","toy-l",0,["l","a"],[("x","pq")])
        scored=score(model,table,counts,law,target,audit,{})
        assert scored[1:4]==[True,1,True] and scored[7:]==[1,3,True]
        arms,active,_,_,_=forecasts("lxa",counts,model,table,law,audit)
        assert all(sum(r)==1 and min(r)>0 for r in arms)
        assert arms[0]==background("lxa",counts,model,law,audit)[0]
        assert assessment({},True,2049010,audit)["tests"]["REPLACE_BASE"]["status"]=="UNASSESSABLE"
    wide=WrittenLaw(Counter({chr(0x100+i)+"ab":i+1 for i in range(130)}),lambda:None)
    fixed="abcaxab"
    assert pool(wide.site_weights(fixed,False))==pool(wide.site_weights(fixed,True))



def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


def run_once(path, digest, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 764 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E013_PAIRED_ONLY"))
            consumed.append(path)
            raw = archive.read(path,digest)
            result = evaluate(raw,audit,budget,checkpoint,owned)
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
            for r in fixture():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p,digest,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt = run_once(p,digest,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["models"]["ALL"]["cases"]==320
        assert result["models"]["UNSEEN"]["cases"]==320
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["brute force complete word sums and independently restricted transition probabilities",
                "same legal lexical mass, open fallback and broad alphabet stress",
                "both complete invented archive passes and real producer receipt"]))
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
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
