"""Hold agreeing target lines fixed while varying recorded donor coverage."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from tools import E1963 as previous

parity,half,pairing=previous.parity,previous.half,previous.pairing
base,page,encode,markers=previous.base,previous.page,previous.encode,previous.markers
SOURCE=previous.SOURCE
VIEWS=("ZL_EVA","IT_EVA")
OUT="results/E1964"
REG="data/metadata/E1964_registration.json"
PROTOCOL="experiments/E1964_MATCHED_DONOR_COVERAGE_PROTOCOL.md"
CODE="tools/E1964.py"
CATEGORIES=("BOTH_ABSENT","BOTH_PRESENT","ZL_EXCLUSIVE",
            "ZL_SHARED_LOCUS","IT_EXCLUSIVE","IT_SHARED_LOCUS")


def view_pages(entries):
    groups={v:defaultdict(lambda:defaultdict(dict)) for v in VIEWS}
    fold={}
    page_group={}
    for v in VIEWS:
        for locus,r in sorted(entries[v].items()):
            g,f,p=r["group"],r["fold"],r["page"]
            assert fold.setdefault(g,f)==f
            assert page_group.setdefault(p,g)==g
            assert locus not in groups[v][g][p]
            groups[v][g][p][locus]=tuple(r["tokens"])
    return groups,fold


def describe(lines,audit):
    if lines is None:
        return None,None
    records=[r for locus,words in lines.items() for r in half.span(locus,words)]
    stock=sha256(encode([[r.line,r.index,r.head,r.tail,r.cell] for r in records])).hexdigest()
    geometry=parity.divide(records,audit)
    summary=dict(original_slots=len(records),original_stock_sha=stock,
                 status="SCORED" if geometry else "INSUFFICIENT_PARITY_LINES")
    if geometry:
        summary["parts"]=tuple(dict(slots=len(s),line_count=len({r.line for r in s})) for s in geometry)
    return geometry,summary


def pair_counts(lines,audit):
    if audit:
        by_line=[Counter(ws) for ws in lines.values()]
        den=sum(a.total()*b.total() for a,b in combinations(by_line,2))
        repeats=Counter()
        for a,b in combinations(by_line,2):
            repeats.update({w:n*b[w] for w,n in a.items() if b[w]})
        return den,repeats
    word_counts=defaultdict(Counter)
    for line,words in lines.items():
        for w in words:
            word_counts[w][line]+=1
    den=half.choose(sum(map(len,lines.values())))-sum(half.choose(len(w)) for w in lines.values())
    repeats=Counter()
    for w,c in word_counts.items():
        val=half.choose(c.total())-sum(half.choose(n) for n in c.values())
        if val:
            repeats[w]=val
    return den,repeats


def width_support(lines,widths,audit):
    by_line=[Counter(len(w) for w in words if len(w) in widths) for words in lines.values()]
    if audit:
        return sum(sum(n*b[w] for w,n in a.items()) for a,b in combinations(by_line,2))
    pooled=sum(by_line,Counter())
    return half.pair_counts(pooled)-sum(half.pair_counts(c) for c in by_line)


def label(word,z,i,shared):
    if word in z and word in i:
        return "BOTH_PRESENT"
    if word not in z and word not in i:
        return "BOTH_ABSENT"
    name,positions=("ZL",z[word]) if word in z else ("IT",i[word])
    return name+("_SHARED_LOCUS" if positions&shared else "_EXCLUSIVE")


def donor_map(rows,known):
    sources=defaultdict(set)
    for r in rows:
        if r.word in known:
            sources[r.word].add(r.line)
    return sources


def visibility(z,i,agree,known,audit):
    selected={v:[r for r in rows if r.line in agree and r.word in known]
              for v,rows in zip(VIEWS,(z[0],i[0]),strict=True)}
    assert selected[VIEWS[0]]==selected[VIEWS[1]]
    target=selected[VIEWS[0]]
    lines=defaultdict(list)
    for r in target:
        lines[r.line].append(r.word)
    zp,ip=donor_map(z[1],known),donor_map(i[1],known)
    donor_loci=[{r.line for r in rows} for rows in (z[1],i[1])]
    common=donor_loci[0]&donor_loci[1]
    compatible={len(w) for w in zp.keys()^ip.keys()}
    den,repeats=pair_counts(lines,audit)
    counts=Counter()
    for w,n in repeats.items():
        counts[label(w,zp,ip,common)]+=n
    support=width_support(lines,compatible,audit)
    assert 0<=sum(counts.values())<=den and 0<=support<=den
    assert sum(counts[k] for k in CATEGORIES[2:])<=support
    return dict(familiar_slots=len(target),known_target_lines=len(lines),
        target_sha256=sha256(encode([(r.line,r.index) for r in target])).hexdigest(),
        same_word_pairs=sum(counts.values()),denominator=den,support=support,
        shared_donor_loci=len(common),exclusive_zl=len(donor_loci[0]-common),
        exclusive_it=len(donor_loci[1]-common),
        repeat_categories={k:counts[k] for k in CATEGORIES})


def page_result(lines,known,audit):
    left,right=lines
    z,original_left=describe(left,audit)
    i,original_right=describe(right,audit)
    out=dict(original={VIEWS[0]:original_left,VIEWS[1]:original_right})
    if not left or not right:
        return out | dict(status="NO_BOTH_VIEWS")
    both=left.keys()&right.keys()
    agree={p for p in both if left[p]==right[p]}
    out.update(same_lines=len(agree),shared_different=len(both-agree),
               only_zl=len(left.keys()-both),only_it=len(right.keys()-both),
               agreeing_loci_sha256=sha256(encode(sorted(agree))).hexdigest())
    if not z or not i:
        return out | dict(status="NO_BOTH_PARITY_FRAMES")
    parts=[visibility((z[j],z[1-j]),(i[j],i[1-j]),agree,known,audit) for j in (0,1)]
    return out | dict(status="COMMON_PAGE_FRAME",parts=parts)


def comparisons(groups,audit):
    den={g:sum(r["denominator"] for r in rows) for g,rows in groups.items()}
    exact_counts={g:Counter() for g in groups}
    for g,rows in groups.items():
        for r in rows:
            exact_counts[g].update(r["repeat_categories"])
    metrics={
        "IT_MINUS_ZL":lambda c:c["IT_SHARED_LOCUS"]+c["IT_EXCLUSIVE"]-c["ZL_SHARED_LOCUS"]-c["ZL_EXCLUSIVE"],
        "EXCLUSIVE_COMPONENT":lambda c:c["IT_EXCLUSIVE"]-c["ZL_EXCLUSIVE"],
        "SHARED_LOCUS_COMPONENT":lambda c:c["IT_SHARED_LOCUS"]-c["ZL_SHARED_LOCUS"],
        "EXCLUSIVE_MINUS_SHARED_LOCUS":lambda c:(c["IT_EXCLUSIVE"]-c["ZL_EXCLUSIVE"])-
            (c["IT_SHARED_LOCUS"]-c["ZL_SHARED_LOCUS"]),
    }
    out={}
    for j,(k,metric) in enumerate(metrics.items()):
        values={g:1000*metric(c)/den[g] for g,c in exact_counts.items() if den[g]}
        out[k]=pairing.interval(values,1964000+j,audit,1 if j==0 else .5)
    return out


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views,fold_of=view_pages(entries)
    ledger={}
    for f in sorted(set(fold_of.values())):
        fit={v:{w for g,book in views[v].items() if fold_of[g]!=f for lines in book.values()
                for words in lines.values() for w in words} for v in VIEWS}
        known=fit[VIEWS[0]]&fit[VIEWS[1]]
        for g in sorted(fold_of):
            if fold_of[g]!=f:
                continue
            books=[views[v].get(g,{}) for v in VIEWS]
            ledger[g]={p:page_result([b.get(p) for b in books],known,audit)
                       for p in sorted(books[0].keys()|books[1].keys())}
            budget()
            checkpoint(dict(group=g,stage="MATCHED_WITNESS_DONOR_GROUP",pages=len(ledger[g])))
    flat={g:[p for d in book.values() for p in d.get("parts",())] for g,book in ledger.items()}
    count={g:sum(p["support"] for p in rows) for g,rows in flat.items()}
    n=sum(count.values())
    ng=sum(x>0 for x in count.values())
    prefix="MATCHED_DONOR_COVERAGE_"
    result=dict(ledger=ledger,source_policy_counts=policy,
                support=dict(pairs=n,groups=ng,by_group=count,passes=n>=200 and ng>=25))
    if not result["support"]["passes"]:
        return result | dict(outcome=prefix+"UNASSESSABLE")
    effect=comparisons(flat,audit)
    total=effect["IT_MINUS_ZL"]
    cause=effect["EXCLUSIVE_MINUS_SHARED_LOCUS"]
    if total["positive"]:
        verdict="IT_COVERAGE" if cause["positive"] else (
            "IT_SHARED_LOCUS" if cause["negative"] else "IT_UNATTRIBUTED")
    elif total["negative"]:
        verdict="ZL_COVERAGE" if cause["negative"] else (
            "ZL_SHARED_LOCUS" if cause["positive"] else "ZL_UNATTRIBUTED")
    else:
        verdict="EQUIVALENT" if total["equivalent"] else "OPEN"
    return result | dict(outcome=prefix+verdict,comparison=effect)


def qualify():
    parity.qualify()
    z={"aaaa":{"z1"},"aabb":{"common"},"abaa":{"z1"}}
    i={"aabb":{"common"},"bbbb":{"i1"},"bbaa":{"common","i1"}}
    shared={"common"}
    assert [label(w,z,i,shared) for w in ("bbbb","bbaa","aaaa","aabb","baab")]==[
        "IT_EXCLUSIVE","IT_SHARED_LOCUS","ZL_EXCLUSIVE","BOTH_PRESENT","BOTH_ABSENT"]
    lines={"first":["aaaa","aabb"],"second":["aaaa","bbb"],"third":["bbb"]}
    assert pair_counts(lines,True)==pair_counts(lines,False)==(8,Counter({"aaaa":1,"bbb":1}))
    assert width_support(lines,{4},False)==width_support(lines,{4},True)==2


def fixture():
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(parity.ALPHABET)}
    for row,split,folds in parity.fixture():
        ordinal=int(row["locus_id"].rsplit(".",1)[1])
        word=("aabaaa","babaab")[ordinal%2]
        if row["view"].startswith("IT|") and ordinal>8:
            word="aabaaa"
        words=[word]*8
        units=[["A"+code[c] for c in w] for w in words]
        spans=[[dict(start=k,end=k+1,code=c,rule_line=1) for k,c in enumerate(v)] for v in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=240:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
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
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert result['outcome']=='MATCHED_DONOR_COVERAGE_IT_COVERAGE'
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact shared targets and distinct-line pair counts','exclusive and shared donor locus classes',
                'planted donor coverage difference','both full-size invented phases']))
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
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
