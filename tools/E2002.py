"""Compare held width projections on pairs with exactly the same observed widths."""

from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2000 as contrast
from tools import E1986 as roles

ref,base,page,encode,markers=roles.ref,roles.base,roles.page,roles.encode,roles.markers
SOURCE,VIEWS,Q=contrast.SOURCE,contrast.VIEWS,contrast.Q
OUT="results/E2002"
REG="data/metadata/E2002_registration.json"
PROTOCOL="experiments/E2002_MATCHED_SLOTS_WIDTH_CONTRAST_PROTOCOL.md"
CODE="tools/E2002.py"
DIRECTIONS="data/metadata/E2002_directions.json"
PARENT="c559d013169ded5245f762a6d47842f084046c4e2006281b33420d016fd3f6ba"
EXPECTED={"ZL_EVA":(3732,30633,100),"IT_EVA":(11104,220169,152)}
MEANS={"ZL_EVA":-11.800281575306656,"IT_EVA":0.19020033052267576}


def line_book(seq):
    groups=defaultdict(list)
    for r in seq:
        groups[r.line].append(r)
    return {k:sorted(a,key=lambda r:r.index) for k,a in groups.items()}


def match(seq_a,seq_b,known_a,known_b,audit):
    a,b=line_book(seq_a),line_book(seq_b)
    shared=sorted(set(a)&set(b))
    marked=dict(zl_only=len(set(a)-set(b)),it_only=len(set(b)-set(a)),
                different_width_lines=0,same_width_lines=0,familiar_in_both=0,
                filtered_slots=0)
    result=[[],[]]
    for k in shared:
        x,y=a[k],b[k]
        if audit:
            left=[(z.index,len(z.word),z.cell[1]) for z in x]
            right=[(z.index,len(z.word),z.cell[1]) for z in y]
            agree=left==right
        else:
            agree=len(x)==len(y) and all((l.index,len(l.word),l.cell[1])==
                (r.index,len(r.word),r.cell[1]) for l,r in zip(x,y,strict=True))
        if not agree:
            marked["different_width_lines"]+=1
            continue
        marked["same_width_lines"]+=1
        for l,r in zip(x,y,strict=True):
            if l.word in known_a and r.word in known_b:
                result[0].append(l)
                result[1].append(r)
                marked["familiar_in_both"]+=1
            else:
                marked["filtered_slots"]+=1
    for i,n in enumerate(("zl_only","it_only")):
        assert marked[n]+len(shared)==len((a,b)[i])
    stamp=sha256(encode([(x.line,x.index,len(x.word),x.cell[1]) for x in result[0]])).hexdigest()
    return result,marked,stamp


def empty():
    return dict(pages=0,parts=0,familiar=0,cross=0,matrix=[0]*len(contrast.UPPER))


def add(acc,members,laws,audit):
    n,x=contrast.moment(members,laws,audit)
    acc["cross"]+=n
    acc["familiar"]+=len(members)
    acc["parts"]+=1
    acc["matrix"]=[a+b for a,b in zip(acc["matrix"],x,strict=True)]


def group(books,fits,audit,budget):
    old,matched=[{v:empty() for v in VIEWS} for i in range(2)]
    dispositions={}
    for p in sorted(set().union(*(set(x) for x in books.values()))):
        frame={v:ref.parity.divide(books[v][p],audit) if p in books[v] else () for v in VIEWS}
        d={v:[] for v in VIEWS}
        for v in VIEWS:
            old[v]["pages"]+=p in books[v]
            for side,seq in enumerate(frame[v]):
                target=[r for r in seq if r.word in fits[v].familiar]
                q=contrast.width_profiles(target,frame[v][1-side],fits[v],audit)
                add(old[v],target,q,audit)
                d[v].append(q)
        if all(frame.values()):
            plans=[]
            for i in (0,1):
                a,b=VIEWS
                target,counts,stamp=match(frame[a][i],frame[b][i],
                       fits[a].familiar,fits[b].familiar,audit)
                n_found=[]
                for j,v in enumerate(VIEWS):
                    before=matched[v]["cross"]
                    add(matched[v],target[j],d[v][i],audit)
                    n_found.append(matched[v]["cross"]-before)
                assert n_found[0]==n_found[1]
                plans.append(dict(counts=counts,cross=n_found[0],geometry=stamp))
            for v in VIEWS:
                matched[v]["pages"]+=1
            dispositions[p]=dict(status="PAIRED_PAGE",parts=plans)
        else:
            dispositions[p]=dict(status="MISSING_PAIRED_PARITY",page_visible={v:p in books[v] for v in VIEWS},
                                 view_parts={v:len(frame[v]) for v in VIEWS})
        budget()
    assert matched[VIEWS[0]]["cross"]==matched[VIEWS[1]]["cross"]
    assert matched[VIEWS[0]]["familiar"]==matched[VIEWS[1]]["familiar"]
    return dict(original=old,matched=matched,dispositions=dispositions)


def summary(groups,directions,audit,owned):
    numbers=dict(held={},matched={})
    for v in VIEWS:
        tab={g:x for g,x in groups.items() if x["original"][v]["cross"]}
        value={g:contrast.projected(x["original"][v],directions[str(x["fold"])]) for g,x in tab.items()}
        numbers["held"][v]={g:str(t) for g,t in value.items()}
        if not owned:
            assert abs(float(sum(value.values())/len(value))-MEANS[v])<1e-12
            assert tuple(sum(t["original"][v][k] for t in groups.values())
                         for k in ("familiar","cross","parts"))==EXPECTED[v]
    common={g:x for g,x in groups.items() if x["matched"][VIEWS[0]]["cross"]}
    counts=dict(groups=len(common),pairs=sum(x["matched"][VIEWS[0]]["cross"] for x in common.values()),
                slots=sum(x["matched"][VIEWS[0]]["familiar"] for x in common.values()))
    counts["passes"]=counts["groups"]>=20 and counts["pairs"]>=5000
    if not counts["passes"]:
        return dict(outcome="UNASSESSABLE",support=counts,numbers=numbers)
    by_group={}
    for g,x in common.items():
        z,i=VIEWS
        full=[F(numbers["held"][v][g]) for v in VIEWS]
        actual=[contrast.projected(x["matched"][v],directions[str(x["fold"])]) for v in VIEWS]
        bare=full[0]-full[1]
        same=actual[0]-actual[1]
        m=dict(ORIGINAL_GAP=bare,MATCHED_GAP=same,CHANGE=bare-same,ZL_MATCHED=actual[0],IT_MATCHED=actual[1])
        by_group[g]={k:str(t) for k,t in m.items()}
    numbers["matched"]=by_group
    stats={k:roles.statistic({g:[F(row[k])]*2 for g,row in by_group.items()},2002000+j,audit,F(1,5))
           for j,k in enumerate(("ORIGINAL_GAP","MATCHED_GAP","CHANGE","ZL_MATCHED","IT_MATCHED"))}
    a,b=stats["MATCHED_GAP"],stats["CHANGE"]
    model_gap=a["positive"] or a["negative"]
    upward=b["negative"]
    label=("SHIFT_AND_MATCHED_GAP" if model_gap and upward else "UPWARD_SHIFT" if upward
           else "MODEL_GAP_PERSISTS" if model_gap else "OPEN")
    return dict(outcome=label,support=counts,numbers=numbers,
                upward_shift=upward,matched_model_gap=model_gap,statistics=stats)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned,directions):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    sources={v:defaultdict(lambda:defaultdict(list)) for v in VIEWS}
    os={}
    for v,book in entries.items():
        for locus,r in sorted(book.items()):
            if v not in sources:
                continue
            g,f=r["group"],r["fold"]
            assert os.setdefault(g,f)==f
            sources[v][g][r["page"]].extend(ref.half.span(locus,r["tokens"]))
    assert sorted(directions)==sorted(str(f) for f in set(os.values()))
    groups={}
    for f in sorted(set(os.values())):
        fits={v:ref.hidden.WidthFit([x for g,b in book.items() if os[g]!=f for a in b.values() for x in a])
              for v,book in sources.items()}
        for g in sorted(k for k,i in os.items() if i==f):
            a={v:b.get(g,{}) for v,b in sources.items()}
            groups[g]=group(a,fits,audit,budget)|dict(fold=f)
            checkpoint(dict(group=g,fold=f,stage="MATCHED_WIDTH_SLOTS",views=sum(bool(x) for x in a.values())))
            budget()
    if not owned:
        assert sum(row["original"][v]["pages"] for row in groups.values() for v in VIEWS)==183
    return summary(groups,directions,audit,owned)|dict(ledger=groups,quanta=Q,protected_access=False,
                                                      source_policy_counts=policy)


def qualify():
    rows=list(ref.half.span("owned.1",["aaa"]))+list(ref.half.span("owned.3",["aaa","aaaa"]))[1:]
    p=[0]*contrast.DIM
    p[2]=p[3]=Q//2
    q0,q1=p.copy(),p.copy()
    q0[2],q0[3]=Q,0
    q1[2],q1[3]=0,Q
    u=[0,0,1,-1]+[0]*(contrast.DIM-4)
    for audit in (False,True):
        n,a=contrast.moment(rows,{0:p,2:p},audit)
        assert n==1 and contrast.projected(dict(cross=n,matrix=a),u)==-500
        n,b=contrast.moment(rows,{0:q0,2:q1},audit)
        assert n==1 and contrast.projected(dict(cross=n,matrix=b),u)==0
        same=[rows[0],list(ref.half.span("owned.3",["aaa","aaa"]))[1]]
        n,c=contrast.moment(same,{0:p,2:p},audit)
        assert n==1 and contrast.projected(dict(cross=n,matrix=c),u)==500
        raw=list(ref.half.span("owned.5",["aaa","aaaa"]))
        other=list(ref.half.span("owned.5",["ooo","oooo"]))
        m,d,_=match(raw,other,{"aaa","aaaa"},{"ooo"},audit)
        assert d["same_width_lines"]==1 and d["familiar_in_both"]==1 and d["filtered_slots"]==1
        assert [len(x) for x in m]==[1,1]
        m,d,_=match(raw,list(ref.half.span("owned.5",["oo","oooo"])),{"aaa","aaaa"},{"ooo","oooo"},audit)
        assert d["different_width_lines"]==1 and not any(m)


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(ref.hidden.parity.ALPHABET)}
    for row,split,folds in ref.hidden.fixture():
        line_n=int(row["locus_id"].rsplit(".",1)[1])
        w=("add","oddy","ada","oaay")
        words=[w[(line_n+i)%len(w)] for i in range(9)]
        units=[["A"+code[c] for c in t] for t in words]
        spans=[[dict(start=j,end=j+1,code=c,rule_line=1) for j,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=600:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            if owned:
                directions={str(f):[0,0,1,-1]+[0]*(contrast.DIM-4) for f in range(5)}
            else:
                frozen=base.load(DIRECTIONS)
                assert frozen["source_sha256"]==PARENT
                directions=frozen["directions"]
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned,directions)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise



def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json', dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path, 'xb') as stream:
            for row, split, folds in fixture():
                stream.write(encode(row))
        for audit in (False, True):
            receipt = run_once(path, base.sha(path), split, folds, out, audit, '0'*40, True)
        assert receipt['status'] == 'AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert result["outcome"] != "UNASSESSABLE" and result["support"]["passes"]

    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['identical observations with unequal projected laws', 'unequal width line rejection',
                'exact common subset and independently projected matrix', 'complete paired invented paths']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS', json.dumps(dict(phase_started=False)))
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
