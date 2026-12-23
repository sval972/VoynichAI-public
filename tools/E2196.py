"""Exact local-inventory control for first introductions of branching word families."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from random import Random
import gzip,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2173 as previous
from tools import E2196_orientation as orientation
floor=previous.floor
base,page,encode,markers=previous.base,previous.page,previous.encode,previous.markers
SOURCE,VIEWS=previous.SOURCE,previous.VIEWS
OUT="results/E2196"
REG="data/metadata/E2196_registration.json"
PROTOCOL="experiments/E2196_WORD_FAMILY_INTRODUCTION_PROTOCOL.md"
CODE="tools/E2196.py"
HARD_SECONDS=180
SCOPES=("PAGE","BLOCK4")
DRAWS=39

def fraction_pair(value):
    return [value.numerator,value.denominator]

def audit_probabilities(arguments):
    first=last=Fraction()
    for order in permutations(range(3)):
        blocks=[arguments[i][0] for i in order]
        if blocks!=sorted(blocks):
            continue
        probability=Fraction(1)
        for j,i in enumerate(order):
            remaining=[arguments[k][1] for k in order[j:] if arguments[k][0]==arguments[i][0]]
            probability*=Fraction(arguments[i][1],sum(remaining))
        first+=probability*(order[0]==0)
        last+=probability*(order[-1]==0)
    return first,last,first+last-(first-last)**2

def cell_parts(frame):
    cells=defaultdict(list)
    for position,row in enumerate(frame):
        _,_,word,count,role,_=row
        cells[orientation.cell_key(role,word,count)].append(position)
    return sorted(cells.items())

def summarize_cell(frame,slots,triples,scope,audit):
    positions={}
    counts=Counter()
    for index in slots:
        row=frame[index]
        word=row[2]
        block=0 if scope=="PAGE" else row[5]//4
        positions.setdefault(word,index)
        counts[block,word]+=1
    first_block={word:0 if scope=="PAGE" else frame[index][5]//4 for word,index in positions.items()}
    observed=Counter()
    expected=[Fraction(),Fraction()]
    variable=0
    hubs=set()
    for triple in triples:
        observed[orientation.orientation(triple,positions)]+=1
        arguments=[(first_block[word],counts[first_block[word],word]) for word in triple]
        p,q,variance=audit_probabilities(arguments) if audit else orientation.probabilities(*arguments)
        expected[0]+=p
        expected[1]+=q
        variable+=variance>0
        if variance:
            hubs.add(triple[0])
    return [observed[1],observed[-1],observed[0]],expected,variable,len(hubs)

def conditional_draw(frame,cells,triples,scope,seed):
    rng=Random(seed)
    assigned=[row[2] for row in frame]
    for _,slots in cells:
        blocks=defaultdict(list)
        for index in slots:
            blocks[0 if scope=="PAGE" else frame[index][5]//4].append(index)
        for _,indices in sorted(blocks.items()):
            source=indices.copy()
            rng.shuffle(source)
            for target,donor in zip(indices,source,strict=True):
                assigned[target]=frame[donor][2]
    counts=[0,0,0]
    for (_,slots),family in zip(cells,triples,strict=True):
        positions={}
        for index in slots:
            positions.setdefault(assigned[index],index)
        for triple in family:
            event=orientation.orientation(triple,positions)
            counts[0 if event==1 else 1 if event==-1 else 2]+=1
    return [sha256(encode(assigned)).hexdigest(),*counts]

def page_book(rows,entries,audit,budget,seed):
    lines=sorted({(r["source_line_start"],r["locus"]) for r in rows})
    line_number={key:j for j,key in enumerate(lines)}
    original=sorted(rows,key=lambda r:(r["source_line_start"],r["locus"],r["i"]))
    frame=[]
    for r in original:
        record=entries[r["locus"]]
        assert record["tokens"][r["i"]]==r["word"]
        frame.append([r["locus"],r["i"],r["word"],record["counts"][r["i"]],r["role"],
                      line_number[r["source_line_start"],r["locus"]]])
    cells=cell_parts(frame)
    families=[orientation.wedges({frame[index][2] for index in slots},audit) for _,slots in cells]
    graph_sha=sha256(encode([[list(key),triples] for (key,_),triples in zip(cells,families,strict=True)])).hexdigest()
    scopes={}
    for si,scope in enumerate(SCOPES):
        actual=[0,0,0]
        expectation=[Fraction(),Fraction()]
        informative=hubs=0
        for (_,slots),triples in zip(cells,families,strict=True):
            observed,expected,variable,centers=summarize_cell(frame,slots,triples,scope,audit)
            actual=[a+b for a,b in zip(actual,observed,strict=True)]
            expectation=[a+b for a,b in zip(expectation,expected,strict=True)]
            informative+=variable
            hubs+=centers
            budget()
        generated=[conditional_draw(frame,cells,families,scope,seed+100*si+k) for k in range(DRAWS)]
        scopes[scope]=dict(observed=actual,expected=[fraction_pair(x) for x in expectation],
            informative=informative,variable_hubs=hubs,seed=seed+100*si,generated=generated)
    return dict(rows=frame,frame_sha256=sha256(encode(frame)).hexdigest(),graph_sha256=graph_sha,
        cells=len(cells),wedges=sum(map(len,families)),records=len(lines),scopes=scopes)

def summarize(book,scope,seed,audit):
    groups={}
    for group,pages in book.items():
        rows=[p["scopes"][scope] for p in pages.values()]
        observed=[sum(row["observed"][i] for row in rows) for i in range(3)]
        expected=[sum((Fraction(*row["expected"][i]) for row in rows),Fraction()) for i in range(2)]
        n=sum(observed)
        groups[group]=dict(n=n,observed=observed,expected=[fraction_pair(x) for x in expected],
            informative=sum(row["informative"] for row in rows),
            variable_hubs=sum(row["variable_hubs"] for row in rows))
    total=sum(row["n"] for row in groups.values())
    variable=sum(row["informative"] for row in groups.values())
    variable_groups=sum(row["informative"]>0 for row in groups.values())
    hubs=sum(row["variable_hubs"] for row in groups.values())
    ready=variable>=100 and variable_groups>=15 and hubs>=25
    rates={g:float((row["observed"][0]-row["observed"][1]
                   -Fraction(*row["expected"][0])+Fraction(*row["expected"][1]))/row["n"]) if row["n"] else 0.
           for g,row in groups.items()}
    joint={}
    for i,name in enumerate(("CENTRAL_FIRST","CENTRAL_LAST")):
        actual=sum(row["observed"][i]/row["n"] if row["n"] else 0. for row in groups.values())/len(groups)
        exact=sum(float(Fraction(*row["expected"][i])/row["n"]) if row["n"] else 0. for row in groups.values())/len(groups)
        predictions=[]
        for draw in range(DRAWS):
            predictions.append(sum(sum(p["scopes"][scope]["generated"][draw][i+1] for p in book[g].values())/row["n"]
                                   if row["n"] else 0. for g,row in groups.items())/len(groups))
        mean=sum(predictions)/DRAWS
        joint[name]=dict(actual=actual,exact=exact,mean=mean,range=[min(predictions),max(predictions)],
                         passes=min(predictions)<=actual<=max(predictions) and abs(actual-mean)<=.02)
    return dict(wedges=total,informative=variable,informative_groups=variable_groups,variable_hubs=hubs,
        groups=len(groups),zero_wedge_groups=sum(not row["n"] for row in groups.values()),support=ready,
        counts=groups,test=floor.memory.infer(rates,seed,audit,.02) if ready else dict(status="UNASSESSABLE"),
        conditional_generation=dict(joint=all(t["passes"] for t in joint.values()),tests=joint))

def verdict(views):
    main=[v["scopes"]["BLOCK4"]["test"]["status"] for v in views.values()]
    page_states=[v["scopes"]["PAGE"]["test"]["status"] for v in views.values()]
    if "UNASSESSABLE" in main:
        return "UNASSESSABLE_BRANCH_ORDER"
    if main==["POSITIVE","POSITIVE"]:
        return "OUTWARD_INTRODUCTION_EXCESS"
    if main==["NEGATIVE","NEGATIVE"]:
        return "CONVERGENT_INTRODUCTION_EXCESS"
    if main==["EQUIVALENT","EQUIVALENT"]:
        return "LOCAL_INVENTORY_EXPLAINS_PAGE_ARROW" if page_states==["POSITIVE","POSITIVE"] else "LOCAL_INVENTORY_ORIENTATION_EQUIVALENT"
    return "OPEN_OR_MIXED"

def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    tapes=floor.grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,view in enumerate(VIEWS):
        rows=tapes[view]
        assert len(rows)==(5000,12676)[vi]
        groups=defaultdict(lambda:defaultdict(list))
        for row in rows:
            groups[row["group"]][row["page"]].append(row)
        book={}
        for gi,(g,pages) in enumerate(sorted(groups.items())):
            book[g]={p:page_book(rs,entries[view],audit,budget,219600000+1000000*vi+10000*gi+1000*pi)
                     for pi,(p,rs) in enumerate(sorted(pages.items()))}
            checkpoint(dict(stage="GROUP_COMPLETE",view=view,group=g))
        views[view]=dict(words=len(rows),ledger=book,
            scopes={scope:summarize(book,scope,2196000+1000*vi+100*si,audit) for si,scope in enumerate(SCOPES)})
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        if peak >= 7616*1024**2 or time.monotonic()-start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row))
                stream.flush()
                assert stream.tell()<1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path,digest,True)
            result = evaluate(raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise



def fixture(direction):
    from tools import E2159
    literal=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in previous.fixture():
        tokens,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        line=int(row["locus_id"].rsplit(".",1)[-1])
        phase=(line-1)%4
        variants=("aabbaa","aaabaa","aabaaa","bbbbbb")
        if direction=="convergent":
            variants=("aaabaa","aabaaa","aabbaa","bbbbbb")
        for i in range(1,len(tokens)):
            if E2159.whole.prior.prefix.role(i,len(tokens))!="INTERIOR":
                continue
            word=("aeio"[i%4]+variants[phase][1:]) if phase<3 else variants[phase]
            raw=[literal[c] for c in word]
            tokens[i],units[i]=word,raw
            spans[i]=[dict(start=j,end=j+1,code=code,rule_line=1) for j,code in enumerate(raw)]
        yield row | dict(tokens=tokens,units=units,spans=spans),split,folds


def owned(direction):
    out=OUT+"/owned/"+str(time.time_ns())+"_"+direction
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        assert base.load(OUT+"/preparation/core_qualification.json")["status"]=="PASS"
        path=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/path,"xb") as stream:
            for row,split,folds in fixture(direction):
                stream.write(encode(row))
        digest=base.sha(path)
        run_once(path,digest,split,folds,out,False,"0"*40,True)
        floor.verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,digest,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        expected="OUTWARD_INTRODUCTION_EXCESS" if direction=="outward" else "CONVERGENT_INTRODUCTION_EXCESS"
        assert result["outcome"]==expected
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        direction=direction,complete=receipt,checks=["full strict-source schema with preserved both lengths and roles",
        "all static and four-record exact probabilities and independent rank-race audit",
        "39 complete conditional assignments at original word counts",expected]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:] in (["--owned"],["--owned","convergent"]):
        owned("convergent" if sys.argv[1:]==["--owned","convergent"] else "outward")
        return
    assert "--freeze-commit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    path,digest=next(iter(SOURCE.items()))
    if audit:
        floor.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
