"""Test interrupted exact repetition over coherent whole-line reading choices."""
from collections import Counter, defaultdict, deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2160 as joint, E2163 as previous
from tools.E2170_line_bounds import Factor, bounds, corner, frontier_width, qualify_line_bounds

SOURCE,VIEWS,HARD_SECONDS=previous.SOURCE,previous.VIEWS,previous.HARD_SECONDS
base,page,encode,markers=previous.base,previous.page,previous.encode,previous.markers
grouped,memory=previous.grouped,previous.memory
OUT="results/E2170"
REG="data/metadata/E2170_registration.json"
PROTOCOL="experiments/E2170_INTERRUPTED_REPEAT_LINE_FLOOR_PROTOCOL.md"
CODE="tools/E2170.py"
PANELS=("ALL","WITHIN_LINE")
LEVELS=("FLOOR","CEILING","ORIGINAL","ALTERNATE_CORNER")
LIMITS={"ALL":(1000,150,20,20,10),"WITHIN_LINE":(400,75,15,12,8)}
MARGIN=F(2,1000)
COLUMNS=3*len(PANELS)


def by_line(rows,audit):
    groups=defaultdict(list)
    for row in rows:
        key=row["page"],row["locus"]
        groups[key].append(row)
    if audit:
        return {k:sorted(group,key=lambda r:r["i"]) for k,group in sorted(groups.items())}
    for body in groups.values():
        assert [r["i"] for r in body]==sorted(r["i"] for r in body)
    return groups


def alternatives(current, other, audit, budget):
    source,correspondence=by_line(current,audit),by_line(other,audit)
    out={}
    proof=sha256()
    counts=Counter()
    for key,body in sorted(source.items()):
        labels=[(r["i"],r["role"],r["group"],r["fold"]) for r in body]
        words=tuple(r["word"] for r in body)
        if key not in correspondence:
            candidate=words
            kind="other_line_absent"
        else:
            rows=correspondence[key]
            pattern=[(r["i"],r["role"],r["group"],r["fold"]) for r in rows]
            if pattern!=labels:
                candidate=words
                kind="different_original_slots"
            else:
                candidate=tuple(r["word"] for r in rows)
                kind="aligned_changed" if candidate!=words else "aligned_agree"
        assert len(candidate)==len(words)
        counts[kind]+=1
        counts["changed_slots"]+=sum(a!=b for a,b in zip(words,candidate,strict=True))
        counts["width_or_marker_changes"]+=sum(joint.shape(a)!=joint.shape(b)
                                               for a,b in zip(words,candidate,strict=True))
        for r,change in zip(body,candidate,strict=True):
            out[(*key,r["i"])]=change
        proof.update(encode([key,kind,labels,
            [sha256(w.encode("ascii")).hexdigest() for w in words],
            [sha256(w.encode("ascii")).hexdigest() for w in candidate]]))
        budget()
    return out,dict(counts),proof.hexdigest()


def combinations_at_page(rows,audit):
    if audit:
        roles=defaultdict(list)
        for row in rows:
            roles[row["role"]].append(row)
        for _, tape in sorted(roles.items()):
            yield from zip(tape,tape[1:],tape[2:])
    else:
        previous=defaultdict(lambda:deque(maxlen=3))
        for row in rows:
            sequence=previous[row["role"]]
            sequence.append(row)
            if len(sequence)==3:
                yield tuple(sequence)


def page_factors(rows, alternative_words, q, audit, budget):
    keys=sorted({(r["source_line_start"],r["locus"]) for r in rows})
    ordinal={key:k for k,key in enumerate(keys)}
    changed={
        ordinal[r["source_line_start"],r["locus"]]
        for r in rows if r["word"]!=alternative_words[r["page"],r["locus"],r["i"]]
    }
    factors=[]
    geometry=Counter()
    signatures=[]
    for triple in combinations_at_page(rows,audit):
        x,y,z=triple
        role=z["role"]
        assert x["role"]==y["role"]==role
        indices=[ordinal[r["source_line_start"],r["locus"]] for r in triple]
        same_line=len(set(indices))==1
        scope=tuple(sorted(set(indices)&changed))
        choices=tuple((r["word"],alternative_words[r["page"],r["locus"],r["i"]]) for r in triple)
        terms=[]
        for bits in product((0,1),repeat=len(scope)):
            context=dict(zip(scope,bits,strict=True))
            a,b,w=(pair[context.get(line,0)] for pair,line in zip(choices,indices,strict=True))
            returning=joint.shape(a)==joint.shape(w) and joint.shape(b)!=joint.shape(a)
            if returning:
                mass,shape_mass=q(a,role)
                p=mass/shape_mass
                assert 0<p<=1.+1e-10
                hit=int(a==w)
                measures=hit-min(1.,p),1,hit
            else:
                measures=(0.,0,0)
            terms.append((*measures,*(measures if same_line else (0.,0,0))))
        factors.append((Factor(scope,tuple(terms)),same_line))
        geometry["ALL"]+=1
        geometry["WITHIN_LINE"]+=int(same_line)
        signatures.append([[(r["locus"],r["i"]) for r in triple],role,indices])
        if geometry["ALL"]%128==0:
            budget()
    order=sorted(range(len(factors)), key=lambda i:signatures[i])
    sealed=[factors[i] for i in order]
    proof=sha256(encode([signatures[i] for i in order])).hexdigest()
    return sealed,dict(geometry),proof


def page_record(rows, alternate, q, audit, budget):
    sealed,geometry,proof=page_factors(rows,alternate,q,audit,budget)
    factors=[f for f,_ in sealed]
    (floor,ceiling),_=bounds(factors,COLUMNS,reverse=audit)
    earlier=corner(factors,COLUMNS,0)
    later=corner(factors,COLUMNS,1)
    assert all(l-1e-10<=x<=h+1e-10 and l-1e-10<=y<=h+1e-10
               for l,h,x,y in zip(floor,ceiling,earlier,later,strict=True))
    row=dict(floor=floor,ceiling=ceiling,original=earlier,alternate_corner=later)
    width=(frontier_width(factors),frontier_width(factors,True))
    assert max(width)<=12
    variable_counts={
        k:len({number for factor,inside in sealed if k=="ALL" or inside for number in factor.lines})
        for k in PANELS
    }
    return dict(words=len(rows),geometry=geometry,levels=row,variables=variable_counts,frontier=width,
                identity_sha256=proof,
                factors=[[list(f.lines),f.scores,inside] for f,inside in sealed])


def assess(ledger, panel, seed, audit):
    limits=LIMITS[panel]
    offset=3*PANELS.index(panel)
    groups={}
    for g,pages in ledger.items():
        opportunities=sum(p["geometry"].get(panel,0) for p in pages.values())
        if not opportunities:
            continue
        measures={}
        for k in LEVELS:
            cells=[p["levels"][k.lower()][offset:offset+3] for p in pages.values()]
            measures[k]=[fsum(x[0] for x in cells),sum(x[1] for x in cells),sum(x[2] for x in cells)]
        groups[g]=dict(slots=opportunities,measures=measures,changed=sum(p["variables"][panel] for p in pages.values()))
    lower_support=sum(x["measures"]["FLOOR"][1] for x in groups.values())
    return_groups=sum(x["measures"]["FLOOR"][1]>0 for x in groups.values())
    n=sum(x["slots"] for x in groups.values())
    changing=sum(x["changed"] for x in groups.values())
    altered_groups=sum(x["changed"]>0 for x in groups.values())
    supports=(n,lower_support,return_groups,changing,altered_groups)
    assessable=all(x>=y for x,y in zip(supports,limits,strict=True))
    levels={}
    for i,k in enumerate(LEVELS):
        values={g:x["measures"][k][0]/x["slots"] for g,x in groups.items()}
        sums=[sum(x["measures"][k][j] for x in groups.values()) for j in (1,2)]
        levels[k]=dict(return_opportunities=sums[0],repeat_events=sums[1],
            test=memory.infer(values,seed+i,audit,MARGIN) if assessable else dict(status="UNASSESSABLE"))
    return dict(support=dict(slots=n,groups=len(groups),minimum_returns=lower_support,
        minimum_return_groups=return_groups,changed_lines=changing,changed_groups=altered_groups,passes=assessable),
        levels=levels)


def verdict(views):
    primaries=[v["panels"]["ALL"] for v in views.values()]
    if any(not x["support"]["passes"] for x in primaries):
        return "UNASSESSABLE_PRIMARY"
    status=[x["levels"]["FLOOR"]["test"]["status"] for x in primaries]
    if status==["POSITIVE","POSITIVE"]:
        return "RESET_SHORTFALL_SURVIVES_LINE_CHOICES"
    corner_status=[v["levels"]["ORIGINAL"]["test"]["status"] for v in primaries]
    if corner_status==["POSITIVE","POSITIVE"]:
        return "ORIGINAL_POSITIVE_READING_FLOOR_OPEN_OR_NEGATIVE"
    return "OPEN_OR_MIXED"



def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,source=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    original=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for i,v in enumerate(VIEWS):
        rows=original[v]
        assert len(rows)==(5000,12676)[i]
        alt,counts,alignment=alternatives(rows,original[VIEWS[1-i]],audit,budget)
        groups=defaultdict(lambda:defaultdict(list))
        for row in rows:
            groups[row["group"]][row["page"]].append(row)
        ledger,fits={},{}
        for f in range(5):
            unused=(f+1)%5
            fit_groups={g for g in groups if folds[g] not in (f,unused)}
            calibration_groups={g for g in groups if folds[g]==unused}
            held={g for g in groups if folds[g]==f}
            assert fit_groups and calibration_groups and held
            train=[row for row in rows if row["group"] in fit_groups]
            q,_,proof=joint.fitted(train,audit,budget)
            fits[str(f)]=dict(train=sorted(fit_groups),reserved=sorted(calibration_groups),held=sorted(held),
                              train_slots=len(train),base=proof)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=f))
            for g in sorted(held):
                ledger[g]={p:page_record(rs,alt,q,audit,budget) for p,rs in sorted(groups[g].items())}
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(groups[g])))
        assert set(ledger)==set(groups)
        panels={k:assess(ledger,k,2170000+1000*i+100*j,audit) for j,k in enumerate(PANELS)}
        if not owned:
            assert panels["ALL"]["support"]["slots"]==(4514,12121)[i]
            raw=panels["ALL"]["levels"]["ORIGINAL"]
            assert (raw["return_opportunities"],raw["repeat_events"])==((315,44),(936,129))[i]
        views[v]=dict(words=len(rows),alignment=dict(counts=counts,identity_sha256=alignment),
                      fits=fits,ledger=ledger,panels=panels)
    return dict(outcome=verdict(views),views=views,source_policy_counts=source,protected_access=False)


def qualify():
    joint.qualify()
    assert qualify_line_bounds()["status"]=="CORE_PASS"


def owned_records():
    from random import Random
    from tools import E2159

    rng=Random(2170)
    alphabet="abcdefghjklmnoprstuvwxz"
    literal=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    per_page={}
    for row,split,folds in E2159.whole.fixture():
        loc=row["locus_id"]
        page=loc.rsplit(".",1)[0]
        if page not in per_page:
            a=rng.choice(alphabet)+"i"+''.join(rng.choices(alphabet,k=2))
            b=''.join(rng.choices(alphabet,k=5))
            alt_first=next(x for x in alphabet if x!=a[0])
            per_page[page]=a,b,alt_first+a[1:]
        a,b,other=per_page[page]
        line=int(loc.rsplit(".",1)[1])
        tokens,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        seen=Counter()
        for j in range(1,len(tokens)):
            role=E2159.whole.prior.prefix.role(j,len(tokens))
            pos=seen[role]
            seen[role]+=1
            w=b if pos%2 else a
            if row["source"]=="IT" and line%3==0 and pos==2 and pos%2==0:
                w=other
            if row["source"]=="IT" and line%11==0 and pos==1:
                w=a
            tokens[j]=w
            units[j]=[literal[c] for c in w]
            spans[j]=[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(units[j])]
        yield row | dict(tokens=tokens,units=units,spans=spans),split,folds


def verify_producer_receipt(out, freeze, expected_path):
    previous.verify_producer_receipt(out, freeze, expected_path)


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
        assert len(encode(result)) < 8 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(v["panels"]["ALL"]["support"]["passes"] for v in result["views"].values())
        assert all(v["alignment"]["counts"]["aligned_changed"]>20 and
                   v["alignment"]["counts"]["width_or_marker_changes"]>0 for v in result["views"].values())
        assert result["outcome"]=="RESET_SHORTFALL_SURVIVES_LINE_CHOICES"
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["exact exhaustive founder graph controls and reverse line elimination",
           "full strict invented geometry, widths disagree while role tapes stay fixed",
           "both full paths reconstruct minimum positive recurrence and original corners"]))
    print(out + "/qualification.json")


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
        verify_producer_receipt(OUT, freeze, next(iter(SOURCE)))
    result = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
