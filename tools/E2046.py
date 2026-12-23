"""Forecast the held site and documented expansion from unpaired written forms."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2045 as previous

base,page,encode,roles=previous.base,previous.page,previous.encode,previous.roles
edits,archive,SOURCE=previous.edits,previous.archive,previous.SOURCE
OUT="results/E2046"
REG="data/metadata/E2046_registration.json"
PROTOCOL="experiments/E2046_WITHHELD_EXPANSION_SITE_PROTOCOL.md"
CODE="tools/E2046.py"
HARD_SECONDS=420
MARGIN=F(1,50)
MODES=("SCARCITY","REPLACE","INSERT")



def own_flags(model,word,j):
    matches=model[2].get((len(word),j,word[:j],word[j+1:]),())
    old=word[j]
    replacement=any(old not in ab for ab in matches)
    insertion=any(old in ab for ab in matches)
    return int(replacement),int(insertion)


def site_fit(model,audit,budget):
    words=model[0]
    if audit:
        indexed=defaultdict(set)
        for a in sorted(words):
            if len(a)>=2:
                for j,c in enumerate(a):
                    indexed[len(a),j,a[:j],a[j+1:]].add(c)
        flags=defaultdict(set)
        for i,long in enumerate(sorted(words)):
            if i%128==0:
                budget()
            for j in range(len(long)-1):
                n=len(long)-1
                pre,post=long[:j],long[j+2:]
                for c in indexed.get((n,j,pre,post),()):
                    flags[pre+c+post,j].add(int(c in long[j:j+2]))
        audit_rows={(a,j):tuple(int(k in flags.get((a,j),())) for k in (0,1))
                    for a in words if len(a)>=2 for j in range(len(a))}
    stock, pooled = defaultdict(lambda:[0,0,0]), defaultdict(lambda:[0,0,0])
    for i,w in enumerate(sorted(words)):
        if i%128==0:
            budget()
        if len(w)<2:
            continue
        for j,c in enumerate(w):
            a,b=audit_rows[w,j] if audit else own_flags(model,w,j)
            for row in (stock[len(w),j,c],pooled[len(w),j]):
                row[0]+=1
                row[1]+=a
                row[2]+=b
    return stock,pooled


def salience(model,tables,word):
    known=word in model[0]
    stock,pooled=tables
    n=len(word)
    weights=[[],[],[]]
    for j,c in enumerate(word):
        local=list(stock.get((n,j,c),(0,0,0)))
        broad=list(pooled.get((n,j),(0,0,0)))
        if known:
            own=[1,*own_flags(model,word,j)]
            local=[x-y for x,y in zip(local,own,strict=True)]
            broad=[x-y for x,y in zip(broad,own,strict=True)]
        body=local[0]
        assert 0<=body<=broad[0] and all(0<=a<=min(body,b) for a,b in zip(local[1:],broad[1:],strict=True))
        baseline=F(1,2+body)
        weights[0].append(baseline)
        for mode,k in ((1,1),(2,2)):
            if broad[k]:
                mu=F(broad[k],broad[0])
                strength=(local[k]+2*mu)/((body+2)*mu)
            else:
                strength=F(1)
            weights[mode].append(baseline*strength)
    laws=[tuple(w/sum(xs) for w in xs) for xs in weights]
    assert all(sum(xs)==1 and min(xs)>0 for xs in laws)
    return laws


def raw_totals(model,word,j,gold=None):
    values,counts,_,_,labels,_=previous.population(model,word,j)
    reserved=labels-len(values)
    total=reserved*previous.ALPHA
    best=previous.ALPHA
    letter=None
    for pair,c in values.items():
        weight=(labels*c+1)*(previous.ALPHA+counts[pair])
        total+=weight
        if weight>best:
            letter,best=pair,weight
        elif weight==best:
            letter=None
    given=(labels*values.get(gold,0)+1)*(previous.ALPHA+counts[gold])
    return total,best,letter,given


def unique_best(values):
    top=max(values)
    hits=[i for i,x in enumerate(values) if x==top]
    return hits[0] if len(hits)==1 else None


def assemble(model,table,word):
    site=salience(model,table,word)
    raw=[raw_totals(model,word,j)[:3] for j in range(len(word))]
    peaks=[F(b,n) for n,b,_ in raw]
    best_site=[unique_best(row) for row in site]
    best_text=[]
    for row in site:
        choice=unique_best([q*p for q,p in zip(row,peaks,strict=True)])
        best_text.append(None if choice is None or raw[choice][2] is None else (choice,raw[choice][2]))
    active=[site[1]!=site[0],site[2]!=site[0],site[1]!=site[2]]
    return site,best_site,best_text,raw,active


def code_match(guess,truth):
    return 0 if guess is None else 1 if guess==truth else 2


def score(model,table,row,audit,cached,known_pairs):
    status,_,_,_,j,_=previous.known.location(row,audit)
    if status!="EXACT_MARKER":
        return None
    word=row["facs"]
    label=row["dipl"][j:j+2]
    key=(word,j,label)
    if key in known_pairs:
        return known_pairs[key]
    info=cached.get(word)
    if info is None:
        info=cached[word]=assemble(model,table,word)
    site,best_site,best_text,raw,active=info
    total,_,leader,weight=raw_totals(model,word,j,label)
    assert total==raw[j][0]
    listed=all(c in model[1] for c in label)
    probabilities=[float(q[j]) for q in site]
    result=[word not in model[0],listed,active,probabilities,float(F(weight,total)),
            [code_match(v,j) for v in best_site],
            [code_match(v,(j,label)) for v in best_text],code_match(leader,label),j,len(word)]
    assert listed or (1 not in result[6] and result[7]!=1)
    known_pairs[key]=result
    return result



def tallies(outcomes):
    n=Counter(outcomes)
    return dict(correct=n[1],wrong=n[2],abstain=n[0])


def assessment(ledger,novel,seed,audit):
    cohort={p:[r for r in doc.values() if r[0] or not novel] for p,doc in ledger.items()}
    cohort={p:rows for p,rows in cohort.items() if rows}
    all_=[r for rows in cohort.values() for r in rows]
    scores={}
    for i,name in enumerate(MODES):
        sites=tallies(r[5][i] for r in all_)
        words=tallies(r[6][i] for r in all_)
        partial=[(-fsum(log2(r[3][i]) for r in rows)/len(rows),
                  -fsum(log2(r[4]) for r in rows)/len(rows)) for rows in cohort.values()]
        joint_loss=None if not partial else fsum(a+b for a,b in partial)/len(partial)
        scores[name]=dict(sites=sites,words=words,joint_loss=joint_loss)
    contrasts={}
    for i,(name,left,right) in enumerate((("REPLACE_BASE",1,0),("INSERT_BASE",2,0),("REPLACE_INSERT",1,2))):
        coverage={p:sum(r[2][i] for r in rows) for p,rows in cohort.items()}
        support=dict(cases=len(all_),pages=len(cohort),informative=sum(coverage.values()),
                     informative_pages=sum(n>0 for n in coverage.values()))
        support["passes"]=len(all_)>=100 and len(cohort)>=25 and support["informative"]>=100 and support["informative_pages"]>=25
        panel=contrasts[name]=dict(status="UNASSESSABLE",support=support)
        if support["passes"]:
            values={p:[F(fsum(log2(r[3][left]/r[3][right]) for r in rows)/len(rows))]*2
                    for p,rows in cohort.items()}
            effect=roles.statistic(values,seed+i,audit,MARGIN)
            panel.update(status=edits.decision(effect),effect=effect)
    return dict(cases=len(all_),pages=len(cohort),known_site=tallies(r[7] for r in all_),
                other=sum(not r[1] for r in all_),scores=scores,contrasts=contrasts)


def evaluate(raw,audit,budget,checkpoint,owned):
    written,marked,ids,counts=previous.source_projection(raw,checkpoint,budget,owned)
    folds={p:previous.fold_for(p) for p in written}
    ledger={}
    bindings={}
    for f in sorted(set(folds.values())):
        fit_pages=sorted(p for p,r in folds.items() if r!=f)
        held=sorted(p for p,r in folds.items() if r==f)
        model=previous.fit(set().union(*(written[p] for p in fit_pages)),audit,budget)
        fit=site_fit(model,audit,budget)
        bindings[str(f)]=dict(training_pages=fit_pages,held_pages=held,written_types=len(model[0]),
                              alphabet_count=len(model[1]),fit_sha=sha256(encode(sorted(model[0]))).hexdigest())
        checkpoint(dict(stage="WRITTEN_ONLY_FIT",fold=f,types=len(model[0]),pages=len(fit_pages)))
        cached,known_pairs={},{}
        for p in held:
            result=ledger[p]={}
            for line in marked.get(p,()):
                r=json.loads(line)
                case=score(model,fit,r,audit,cached,known_pairs)
                if case is not None:
                    key=sha256(encode([r["record_id"],r["byte_start"]])).hexdigest()
                    result[key]=case
                budget()
            checkpoint(dict(stage="MARKED_PAGE_SCORED",page=p,fold=f,cases=len(result)))
    panels={label:assessment(ledger,novel,2046000+10*i,audit)
            for i,(label,novel) in enumerate((("ALL",False),("UNSEEN",True)))}
    if not owned:
        for key,n,c,x,a,other in (("ALL",9231,1304,7128,799,6),("UNSEEN",1507,256,1196,55,0)):
            row=panels[key]
            assert (row["cases"],row["pages"],row["other"])==(n,123,other)
            assert row["known_site"]==dict(correct=c,wrong=x,abstain=a)
    tested=[panels["ALL"]["contrasts"][c]["status"] for c in ("REPLACE_BASE","REPLACE_INSERT")]
    outcome=("SITE_SIGNAL" if all(x=="POSITIVE" for x in tested) else
             "REPLACEMENT_LOSES" if "NEGATIVE" in tested else
             "UNASSESSABLE" if "UNASSESSABLE" in tested else "OPEN")
    return dict(outcome=outcome,ledger=ledger,counts=counts,source_manifest=ids,folds=bindings,
                models=panels,protected_access=False)



def fixture():
    i=0
    common=("lxa","mxa","nxa","lpqa","mpqa","npqa","kzza","rzza","szza")
    unrelated=[chr(0x100+j)+"va" for j in range(40)]
    for p in range(40):
        page_id=f"owned-{p:02d}"
        line=f"owned-line-{p:02d}"
        for word in [*common,*unrelated]:
            yield previous.plain(page_id,line,i,word)
            i+=1
        for _ in range(8):
            yield previous.known.prior.example(page_id,line,i,[chr(0x400+p),"a"],[("x","pq")])
            i+=1


def qualify():
    moderate={chr(0x100+j)+"va" for j in range(20)}
    true_layout={"lxa","mxa","nxa","lpqa","mpqa","npqa","kzza","rzza","szza"}|moderate
    add_layout={"lxa","mxa","nxa","lxqa","mxqa","nxqa","kzza","rzza","szza"}|moderate
    target=previous.known.prior.example("own-page","own-line",0,["t","a"],[("x","pq")])
    for audit in (False,True):
        for words,k in ((true_layout,1),(add_layout,2)):
            m=previous.fit(words,audit,lambda:None)
            shape=site_fit(m,audit,lambda:None)
            assert shape==site_fit(m,not audit,lambda:None)
            laws=salience(m,shape,"txa")
            assert laws[k][1]>laws[0][1]
            if k==1:
                assert laws[1][1]>laws[2][1]
            dropped=previous.fit(words-{"lxa"},audit,lambda:None)
            dshape=site_fit(dropped,audit,lambda:None)
            assert salience(m,shape,"lxa")==salience(dropped,dshape,"lxa")
            scored=score(m,shape,target,audit,{},{})
            assert scored[0:2]==[True,k==1] and 0<scored[4]<1
            assert len(scored[5])==len(scored[6])==3
            n,peak,leader,weight=raw_totals(m,"txa",1,"pq")
            d=previous.normalized(m,"txa",1,audit)
            assert F(weight,n)==d["weights"].get("pq",(F(1),)*3)[1]/d["norms"][1]
            assert leader==d["leaders"][1]
            assert code_match(leader,"pq")==scored[7]
        empty=previous.fit({"axx","bxx","czz"},audit,lambda:None)
        laws=salience(empty,site_fit(empty,audit,lambda:None),"czz")
        assert laws[0]==laws[1]==laws[2]
        assert assessment({},True,2046010,audit)["contrasts"]["REPLACE_BASE"]["status"]=="UNASSESSABLE"
    assert unique_best((F(1,2),F(1,2))) is None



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
        assert result["outcome"]=="SITE_SIGNAL"
        assert result["models"]["UNSEEN"]["contrasts"]["REPLACE_INSERT"]["status"]=="POSITIVE"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                         error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["opposed replacement and insertion cues, blind site normalization and exact query subtraction",
                "exact joint outcome and raw output equivalence, ties and out-of-alphabet abstention",
                "both full invented observations through two indexing paths and actual receipt"]))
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
