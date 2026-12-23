"""Bound fitting-known spelling variants unavailable to exact causal page recall."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2154 as parent

base,page,encode,markers = parent.base,parent.page,parent.encode,parent.markers
grouped,memory,annotation = parent.grouped,parent.memory,parent.annotation
SOURCE,VIEWS,HARD_SECONDS,LABELS = parent.SOURCE,parent.VIEWS,parent.HARD_SECONDS,parent.LABELS
cohort_fit,fitted_laws = parent.cohort_fit,parent.fitted_laws
OUT = "results/E2155"
REG = "data/metadata/E2155_registration.json"
PROTOCOL = "experiments/E2155_CAUSAL_RECALL_VARIANT_CEILING_PROTOCOL.md"
CODE = "tools/E2155.py"
PANELS = ("ALTERNATE_DONORS","NATIVE_DONORS","UNFILTERED_REPLAY")
METRICS = ("UPPER","INDEPENDENT")
MARGIN = .005


def ordered_lines(lines):
    out = defaultdict(list)
    for locus,r in lines.items():
        out[r["page"]].append((r["role"]["source_line_start"],locus))
    for p in out:
        out[p].sort()
        assert len({a for a,_ in out[p]})==len(out[p])
    return out


def native_prefix(rows,orig,other):
    """Track slots in the recorded prefix, with alternatives at aligned ordinals."""
    nat,extra = set(),set()
    last_page,last_line = None,None
    for r in rows:
        p,l,i = (r[k] for k in ("page","locus","i"))
        words = orig[l]["tokens"]
        alt = other[l]["tokens"] if l in other else ()
        if p!=last_page:
            assert last_page is None or p>last_page
            nat.clear()
            extra.clear()
            last_page,last_line = p,None
        if l!=last_line:
            if last_line in other:
                extra.update(other[last_line]["tokens"])
            assert i==1
            nat.add(words[0])
            if len(alt)==len(words):
                extra.add(alt[0])
            last_line = l
        assert r["word"]==words[i]
        yield r,nat,extra
        nat.add(words[i])
        if len(alt)==len(words):
            extra.add(alt[i])


def audit_prefix(rows,orig,other):
    """Recreate the causal prefix independently from complete line boundaries."""
    layout = ordered_lines(orig)
    for r in rows:
        p,l,i = (r[k] for k in ("page","locus","i"))
        own = orig[l]["tokens"]
        alternative = other[l]["tokens"] if l in other else ()
        assert own[i]==r["word"]
        before = [name for start,name in layout[p] if start<r["source_line_start"]]
        nat = set(own[:i])
        for name in before:
            nat.update(orig[name]["tokens"])
        extra = set(alternative[:i]) if len(alternative)==len(own) else set()
        for name in before:
            if name in other:
                extra.update(other[name]["tokens"])
        yield r,nat,extra


def group_record(rows, orig, other, predict, stock, fit, audit, budget):
    scopes = {k:[] for k in PANELS}
    counts = Counter()
    latest = {}
    observed = set(orig)
    for locus,r in orig.items():
        if locus not in other:
            counts["unmatched_lines"]+=1
        elif len(other[locus]["tokens"])!=len(r["tokens"]):
            counts["unequal_count_lines"]+=1
        else:
            counts["aligned_lines"]+=1
    counts["alternate_only_lines"] = len(set(other)-observed)
    assert counts["unmatched_lines"]+counts["unequal_count_lines"]+counts["aligned_lines"]==len(orig)
    neighbors = memory.neighbors(stock,audit)
    proof = sha256()
    order = audit_prefix if audit else native_prefix

    @lru_cache(maxsize=16000)
    def event_parts(words,role):
        mass = [predict(w,role)[0] for w in words]
        return tuple(fsum(x[j] for x in mass) for j in range(2))

    for n,(r,nat,extra) in enumerate(order(rows,orig,other)):
        p,l,i,role,w = (r[k] for k in ("page","locus","i","role","word"))
        key = p,role
        anchor = latest.get(key)
        latest[key] = w
        if n%128==0:
            budget()
        counts["words"]+=1
        if anchor is None:
            counts["no_anchor"]+=1
            continue
        if anchor not in stock:
            counts["outside_anchor"]+=1
            continue
        choices = neighbors(anchor)
        if not choices:
            counts["no_variant"]+=1
            continue
        counts["eligible"]+=1
        native = tuple(v for v in choices if v not in nat)
        combined = tuple(v for v in native if v not in extra)
        assert len(combined)<=len(native)<=len(choices)
        for panel,available in zip(PANELS[:2],(combined,native),strict=True):
            mass = event_parts(available,role)
            in_cap = fit["roles"][role]["in_cap"]
            q = fsum(mass)
            upper=max(x/m for x,m in zip(mass,in_cap,strict=True))
            assert 0.<=q<=upper+1e-12 and upper<=1.+1e-12
            scopes[panel].append((int(w in available),upper,q,len(available)))
        a,state,_ = predict(anchor,role)
        variant_mass = event_parts(choices,role)
        t0,ind,t1 = parent.endpoints(a,variant_mass,state,audit)
        scopes["UNFILTERED_REPLAY"].append((int(w in choices),max(t0,t1),ind,len(choices)))
        proof.update(encode([l,i,role,sha256(anchor.encode("ascii")).hexdigest(),
            sha256(encode(choices)).hexdigest(),sha256(encode(native)).hexdigest(),
            sha256(encode(combined)).hexdigest(),w in combined,w in native,w in choices]))
    assert counts["words"]==counts["no_anchor"]+counts["no_variant"]+counts["outside_anchor"]+counts["eligible"]
    panels = {}
    for name in PANELS:
        xs = scopes[name]
        assert len(xs)==counts["eligible"]
        panels[name] = dict(n=len(xs),nonempty=sum(x[3]>0 for x in xs),observed=sum(x[0] for x in xs),
            upper=fsum(x[1] for x in xs),independent=fsum(x[2] for x in xs),
            choices=sum(x[3] for x in xs))
    return dict(words=counts["words"],counts=dict(counts),panels=panels,identity_sha256=proof.hexdigest())


def assess(book,panel,seed,audit):
    active = {g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    n,g = sum(r["n"] for r in active.values()),len(active)
    nonempty = sum(r["nonempty"] for r in active.values())
    contributing = sum(r["nonempty"]>0 for r in active.values())
    ready = n>=1000 and g>=20 and nonempty>=500 and contributing>=20
    out = {}
    for i,key in enumerate(METRICS):
        k=key.lower()
        values = {g:(r["observed"]-r[k])/r["n"] for g,r in active.items()}
        out[key] = dict(residual=memory.infer(values,seed+i,audit,MARGIN) if ready else dict(status="UNASSESSABLE"),
            observed=fsum(r["observed"]/r["n"] for r in active.values())/g if g else None,
            expected=fsum(r[k]/r["n"] for r in active.values())/g if g else None)
    return dict(support=dict(slots=n,groups=g,nonempty=nonempty,contributing_groups=contributing,passes=ready),
                metrics=out)


def verdict(views):
    status = [v["panels"]["ALTERNATE_DONORS"]["metrics"]["UPPER"]["residual"]["status"] for v in views.values()]
    if "UNASSESSABLE" in status:
        return "UNASSESSABLE"
    if status==["POSITIVE"]*2:
        return "CAUSAL_RECALL_CEILING_EXCEEDED"
    if all(x in ("NEGATIVE","EQUIVALENT") for x in status):
        return "NO_REGISTERED_UPPER_EXCESS"
    return "OPEN_OR_MIXED"


def qualify():
    def line(page,start,tokens):
        return dict(page=page,role=dict(source_line_start=start),tokens=tokens)
    originals = {
        "p.1":line("p",1,["caaa","aaaa","aaad"]),
        "p.2":line("p",4,["baaa","aaae","aaaf"]),
        "p.3":line("p",8,["daaa","aaag","aaah"]),
        "q.1":line("q",10,["qaaa","aaak","aaal"]),
    }
    alternatives = {
        "p.1":line("p",1,["eaaa","faaa","gaaa","haaa"]),
        "p.2":line("p",4,["jaaa","kaaa","laaa"]),
        "p.9":line("p",9,["maaa","naaa","oaaa"]),
    }
    rows = [dict(page=v["page"],source_line_start=v["role"]["source_line_start"],locus=l,i=i,word=w)
            for l,v in originals.items() for i,w in enumerate(v["tokens"][1:],1)]
    a,b = ([tuple([r["locus"],r["i"],frozenset(x),frozenset(y)]) for r,x,y in method(rows,originals,alternatives)]
           for method in (native_prefix,audit_prefix))
    assert a==b
    assert a[0][2:]==(frozenset(["caaa"]),frozenset())
    assert a[2][3]==frozenset(["eaaa","faaa","gaaa","haaa","jaaa"])
    assert "kaaa" not in a[2][3] and "kaaa" in a[3][3] and "laaa" not in a[3][3]
    assert "laaa" in a[4][3] and "maaa" not in a[4][3]
    assert a[6][2:]==(frozenset(["qaaa"]),frozenset())
    assert "aaae" in a[3][2] and "aaaf" not in a[3][2]
    owned = {}
    for i in range(25):
        x = dict(n=50,nonempty=45,observed=5,upper=.5,independent=.25,choices=65)
        owned[str(i)] = dict(panels={name:x for name in PANELS})
    for audit in (False,True):
        card = assess(owned,"ALTERNATE_DONORS",2155000,audit)
        assert card["support"]["passes"] and card["metrics"]["UPPER"]["residual"]["status"]=="POSITIVE"
        assert not assess({},"ALTERNATE_DONORS",2155000,audit)["support"]["passes"]
        assert verdict({"a":dict(panels={"ALTERNATE_DONORS":card}),"b":dict(panels={"ALTERNATE_DONORS":card})})=="CAUSAL_RECALL_CEILING_EXCEEDED"
    parent.qualify()


def owned_records():
    # Give each invented page several variants that remain unavailable in its prefix.
    letters = sorted(grouped.ALPHABET)
    a = next(c for c in letters if c=="a")
    literal = dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in parent.parent.prior.owned_records():
        if not row["view"].endswith("|strict-v1"):
            yield row,split,folds
            continue
        tokens,units,spans = (list(row[k]) for k in ("tokens","units","spans"))
        seed = int(sha256(row["locus_id"].encode("ascii")).hexdigest()[:8],16)
        for i in range(1,len(tokens),2):
            one = letters[(seed+i//3)%len(letters)]
            two = letters[(seed//len(letters)+i*7)%len(letters)]
            word = a+a+one+two+a+a
            marks = [dict(start=j,end=j+1,code=literal[c],rule_line=1) for j,c in enumerate(word)]
            tokens[i],spans[i],units[i] = word,marks,[m["code"] for m in marks]
        yield row | dict(tokens=tokens,spans=spans,units=units),split,folds


def evaluate(raw, meta, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    material = grouped.input_rows(raw,entries,audit,budget)
    by_group = {v:defaultdict(dict) for v in VIEWS}
    for v in VIEWS:
        for locus,line in entries[v].items():
            by_group[v][line["group"]][locus] = line
    layouts = {}
    for vi, v in enumerate(VIEWS):
        rows = material[v]
        assert len(rows)==(5000,12676)[vi]
        labels, join = annotation.annotate(v,entries[v],meta)
        groups=defaultdict(list)
        for r in rows:
            r["label"] = labels[r["group"]]
            groups[r["group"]].append(r)
        support = {}
        for fold in range(5):
            fit_rows = [r for r in rows if r["fold"]!=fold]
            support[str(fold)] = cohort_fit(fit_rows,budget)
        layouts[v] = (groups,labels,join,support)
    supported = all(c["words"]>=50 and c["groups"]>=4 for _,_,_,support in layouts.values()
                    for fit in support.values() for role in fit.values() for c in role.values())
    views = {}
    for vi, v in enumerate(VIEWS):
        groups,labels,join,support = layouts[v]
        alternate = VIEWS[1-vi]
        counts = Counter(labels.values())
        assert set(groups)==set(labels)
        if not owned:
            assert tuple(counts[k] for k in (*LABELS,"UNCLASSIFIED")) == ((24,15,4),(26,16,3))[vi]
        info = dict(recorded_groups=dict(counts),join=join,fitting_support=support,groups=len(groups),
                    words=len(material[v]))
        if not supported:
            views[v] = info
            continue
        book,fits = {},{}
        for fold in range(5):
            train = [r for r in material[v] if r["fold"]!=fold]
            held = sorted(g for g in groups if folds[g]==fold)
            other = {r["group"] for r in train}
            assert held and other and not other.intersection(held)
            score,stock,params = fitted_laws(train,support[str(fold)],audit,budget)
            fits[str(fold)] = dict(train=sorted(other),held=held,train_words=len(train),model=params)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            for g in held:
                book[g] = group_record(groups[g],by_group[v][g],by_group[alternate][g],score,stock,params,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=len(groups[g])))
        assert book.keys()==groups.keys()
        panels = {k:assess(book,k,2155000+1000*vi+100*j,audit) for j,k in enumerate(PANELS)}
        views[v] = dict(**info,ledger=book,panels=panels,fits=fits)
    outcome = verdict(views) if supported else "UNASSESSABLE_FITTING_COHORTS"
    return dict(outcome=outcome,views=views,source_policy_counts=policy,protected_access=False)


def verify_producer_receipt(out, freeze, sources):
    rec = base.load(f"{out}/producer_complete.json")
    assert rec["freeze_commit"]==freeze and rec["status"]=="COMPLETE"
    assert rec["sources_consumed"]==list(reversed(sources))
    payload = f"{out}/producer.json.gz"
    assert rec["outputs"]=={payload:base.sha(payload)}
    assert not (ROOT/out/"producer_original_failure.json").exists()


def run_once(sources, split, folds, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        if peak>=768*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")
    try:
        (text_path,digest),(meta_path,meta_digest) = tuple(sources.items())
        base.write(f"{out}/{phase}_metadata_journal.json",dict(path=meta_path,sha256=meta_digest,
            role="OWNED_ANNOTATIONS" if owned else "DERIVED_E1142_TRAIN_ANNOTATIONS"))
        consumed.append(meta_path)
        with (ROOT/meta_path).open("rb") as file:
            frame_bytes = file.read(8*1024**2)
            assert 0<len(frame_bytes)<8*1024**2
        assert sha256(frame_bytes).hexdigest()==meta_digest
        meta = json.loads(frame_bytes)
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(path=text_path,sha256=digest,
                role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(text_path)
            raw = markers.edits.read_archive(text_path,digest,True)
            result = evaluate(raw,meta,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,
            elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        path,meta = out+"/invented.jsonl.gz",out+"/invented_annotation.json"
        joins,teachers,classification = [],defaultdict(dict),{}
        with gzip.open(ROOT/path,"xb") as f:
            for row,split,folds in owned_records():
                f.write(encode(row))
                if not row["view"].endswith("|strict-v1"):
                    continue
                source,group,locus = (row[k] for k in ("source","folio_group","locus_id"))
                if group not in teachers[source]:
                    i = len(teachers[source])
                    label = None if i==0 else LABELS[(i//5)%2]
                    teachers[source][group] = label
                    classification[f"{source}:{group}"] = dict(source=source,group=group,teacher=label,records=1,
                        L_codes=[label] if label else [],L_states={"known":1} if label else {"unknown":1},
                        reason="ALL_KNOWN_SAME" if label else "UNKNOWN_OR_MIXED")
                joins.append(dict(view=source+"_EVA",source_index=len(joins),locus=locus,
                                  page=locus.rsplit(".",1)[0],group=group,fold=row["fold"]))
        base.write(meta,dict(passes=True,joins=joins,teachers=dict(teachers),classification=classification))
        sources = {p:base.sha(p) for p in (path,meta)}
        run_once(sources,split,folds,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,sources)
        receipt = run_once(sources,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result = base.readgz(out+"/producer.json.gz")
        assert all(all(p["support"]["passes"] for p in v["panels"].values()) for v in result["views"].values())
        assert all(len(v["fits"])==5 and v["recorded_groups"]["UNCLASSIFIED"] for v in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["planted first-word, alternate-role and earlier-line union availability",
            "both full annotated invented paths and finite unavailable-set probability bounds"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    reg = base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,SOURCE)
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
