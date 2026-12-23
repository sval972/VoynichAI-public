"""Test actual across-gap context at exact known half stocks."""

from collections import Counter, defaultdict
from hashlib import sha256
from math import gcd
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1948 as odds

detail, classes, pairing, half = odds.detail, odds.classes, odds.pairing, odds.half
base, page, encode, markers = odds.base, odds.page, odds.encode, odds.markers
fixed_rule, control = odds.fixed_rule, odds.control
SOURCE, DFA = odds.SOURCE, odds.DFA
VIEWS, ORIENTATIONS = odds.VIEWS, odds.ORIENTATIONS
OUT = "results/E1949"
REG = "data/metadata/E1949_registration.json"
PROTOCOL = "experiments/E1949_ACTUAL_WORD_GAP_CONTEXT_PROTOCOL.md"
CODE = "tools/E1949.py"
MODELS = ("GRAMMAR","EXCHANGED","ACTUAL","BOTH")


def contexts(rows, orientation):
    index={(x.line,x.index):x for x in rows}
    step=1 if orientation=="HEAD_FIXED" else -1
    table={}
    for x in rows:
        key=x.line,x.index
        other=index.get((x.line,x.index+step))
        if x.cell[0]<2 or other is None:
            continue
        widths=x.cell[0],other.cell[0]
        roles=x.cell[1],other.cell[1]
        # In heads-fixed mode, a one-sign neighboring word is also fully supplied.
        u=(other.head or other.tail)[0] if step==1 else other.tail[-1]
        table[key]=(widths,roles,u)
    return table


def moving_end(fragment, orientation):
    return fragment[-1] if orientation=="HEAD_FIXED" else fragment[0]


def boundary_counts(rows, orientation):
    fixed=contexts(rows,orientation)
    stats=Counter()
    for x in rows:
        key=x.line,x.index
        if key in fixed:
            word_part=x.tail if orientation=="HEAD_FIXED" else x.head
            widths,roles,u=fixed[key]
            stats[widths,roles,u,moving_end(word_part,orientation)]+=1
    return stats


def reassigned(table, key):
    by_shape=defaultdict(list)
    for slot,(widths,roles,u) in sorted(table.items()):
        by_shape[widths,roles].append((slot,u))
    changed={}
    for shape,items in sorted(by_shape.items()):
        pairing.rng_for("swap neighboring signs",*key,*shape).shuffle(items)
        moved=items[1:]+items[:1]
        assert Counter(u for _,u in items)==Counter(u for _,u in moved)
        for (slot,_),(_,v) in zip(items,moved,strict=True):
            changed[slot]=(*shape,v)
    return changed


def product_row(row, labels, weights):
    raw=tuple(n*weights[label] for n,label in zip(row,labels,strict=True))
    divisor=gcd(*raw)
    return tuple(n//divisor for n in raw)


def with_context(cells, rows, orientation, law, key):
    held=contexts(rows,orientation)
    shifted=reassigned(held,key)
    assert held.keys()==shifted.keys()
    for cell,slots,fixed,actual,candidates,stock,matrices in cells:
        ends=tuple(moving_end(b,orientation) for b in candidates)
        alphabet=tuple(sorted(set(ends)))
        modified=[]
        for x,model in zip(slots,matrices,strict=True):
            address=x.line,x.index
            grammar,both=model[2],model[3]
            true,fake=grammar,grammar
            if address in held:
                true=product_row(grammar,ends,law.weights(*held[address],alphabet))
                fake=product_row(grammar,ends,law.weights(*shifted[address],alphabet))
            modified.append((grammar,fake,true,both))
        yield cell,slots,fixed,actual,candidates,stock,tuple(modified)


def summary(ledger,seed,audit):
    # The underlying comparisons use the same five index pairs as E1948.
    scored=odds.summary(ledger,seed,audit)
    names=dict(zip(odds.MODELS,MODELS,strict=True))
    return dict(scores={"_OVER_".join(map(names.__getitem__,k.split("_OVER_"))):x
                        for k,x in scored["scores"].items()},
                rates={metric:{names[m]:v for m,v in entries.items()}
                       for metric,entries in scored["rates"].items()})


def evaluate(raw,dfa,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    category=classes.classify(dfa,audit,owned)
    views,work={},{}
    for view in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[view].items()):
            g,f=r["group"],r["fold"]
            assert f==fold_of.setdefault(g,f)
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
        views[view]={}
        for orientation in ORIENTATIONS:
            counts={}
            for g,pages in groups.items():
                edge=Counter()
                for rows in pages.values():
                    edge.update(boundary_counts(rows,orientation))
                counts[g]=edge
            books,vocab,fit,active={},{},{},{}
            for f in sorted(set(fold_of.values())):
                fitting=[(g,p,rows) for g,pages in groups.items() if fold_of[g]!=f for p,rows in pages.items()]
                off_rows=[r for _,_,r in fitting]
                word_law=detail.Associations(off_rows,orientation,audit)
                hist,success=odds.training_counts(fitting,word_law,category,view,budget)
                scalars=[odds.fitted_multiplier(h,s,audit) for h,s in zip(hist,success,strict=True)]
                edge_counts=Counter()
                for g in groups:
                    if fold_of[g]!=f:
                        edge_counts.update(counts[g])
                edge_law=pairing.JoinLaw(edge_counts,audit)
                fit[f]=dict(edge_mass=edge_counts.total(),edge_rows=len(edge_counts),grammar_weight=scalars[1],
                    odds_denominator=odds.SCALE,grammar_histogram_sha=sha256(encode(sorted(hist[1].items()))).hexdigest())
                words={x.word for rows in off_rows for x in rows}
                for g,pages in groups.items():
                    if fold_of[g]!=f:
                        continue
                    books[g]={}
                    vocab[g]=words
                    active[g]=[0,0,0]
                    for p,rows in pages.items():
                        budget()
                        prepared=detail.prepare(rows,word_law)
                        grammar=odds.modified_cells(prepared,orientation,category,scalars)
                        final=list(with_context(grammar,rows,orientation,edge_law,(view,g,p,orientation)))
                        books[g][p]=final
                        for cell in final:
                            for row in cell[-1]:
                                active[g][0]+=row[2]!=row[1]
                                active[g][1]+=row[2]!=row[0]
                                active[g][2]+=row[1]!=row[0]
                checkpoint(dict(view=view,orientation=orientation,stage="GRAMMAR_AND_BOUNDARY_FIT",fold=f,**fit[f]))
            slots=[sum(v[i] for v in active.values()) for i in range(3)]
            breadth=[sum(v[i]>0 for v in active.values()) for i in range(3)]
            ok=slots[0]>=200 and breadth[0]>=25
            views[view][orientation]=dict(fits=fit,support=dict(slots=slots,groups=breadth,by_group=active,passes=ok))
            checkpoint(dict(view=view,orientation=orientation,stage="EXCHANGED_EDGE_SUPPORT",slots=slots,groups=breadth))
            work[view,orientation]=groups,books,vocab
    prefix="ACTUAL_GAP_CONTEXT_"
    if not all(p["support"]["passes"] for v in views.values() for p in v.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    strong,adequate=[],[]
    for vi,view in enumerate(VIEWS):
        for oi,orientation in enumerate(ORIENTATIONS):
            groups,books,vocab=work[view,orientation]
            ledger={}
            for g,pages in groups.items():
                ledger[g]={p:detail.cohort_page(rows,books[g][p],vocab[g],orientation,
                    (view,g,p,orientation),audit,budget) for p,rows in pages.items()}
                checkpoint(dict(view=view,orientation=orientation,stage="GROUP_COHORTS",group=g,pages=len(pages)))
            stats=summary(ledger,1949000+100*vi+40*oi,audit)
            strong.append(all(stats["scores"][m]["positive"] for m in ("ACTUAL_OVER_EXCHANGED","ACTUAL_OVER_GRAMMAR")))
            adequate.append(all(stats["rates"][m]["ACTUAL"]["equivalent"] for m in ("EXACT","UNFAMILIAR")))
            views[view][orientation].update(comparison=stats,ledger=ledger)
    result="JOINT" if all(strong) and all(adequate) else "SCORE_ONLY" if all(strong) else "OPEN"
    return dict(outcome=prefix+result,views=views,source_policy_counts=policy,cohorts=detail.DRAWS)


def qualify():
    rows=list(half.span("line",["aabaa","bb","c","daaba","aaabd"]))
    rows.extend(half.span("other",["badab","caabb"]))
    head=contexts(rows,"HEAD_FIXED")
    tail=contexts(rows,"TAIL_FIXED")
    assert head["line",1]==((2,1),(1,1),"c")
    assert head["line",0]==((5,2),(0,1),"b")
    assert tail["line",3]==((5,1),(1,1),"c")
    assert ("line",4) not in head and ("other",0) not in tail
    assert ("line",2) not in head and ("line",2) not in tail
    shifted=reassigned(head,("owned",))
    assert Counter(head.values())==Counter(shifted.values())
    assert {k:x[:2] for k,x in shifted.items()}=={k:x[:2] for k,x in head.items()}
    h=boundary_counts(rows,"HEAD_FIXED")
    assert h[((2,1),(1,1),"c","b")]==1
    assert h.total()==len(head)
    a=Counter({((6,6),(1,1),"a","a"):24,((6,6),(1,1),"b","b"):24})
    for audit in (False,True):
        law=pairing.JoinLaw(a,audit)
        wa=law.weights((6,6),(1,1),"a",("a","b"))
        wb=law.weights((6,6),(1,1),"b",("a","b"))
        assert product_row((1,1),("a","b"),wa)[0]>product_row((1,1),("a","b"),wa)[1]
        assert product_row((1,1),("a","b"),wb)[0]<product_row((1,1),("a","b"),wb)[1]


def fixture(out):
    path=out+"/invented.jsonl.gz"
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(pairing.ALPHABET)}
    labels="abcd"
    with gzip.open(ROOT/path,"xb") as stream:
        for n,(row,split,folds) in enumerate(detail.fixture()):
            order=list(labels*4)
            pairing.rng_for("planted edge",n).shuffle(order)
            words=[a+"abaa"+b for a,b in zip(order,order[1:]+[order[0]],strict=True)]
            units=[["A"+code[c] for c in w] for w in words]
            spans=[[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
            stream.write(encode(row | dict(tokens=words,units=units,spans=spans)))
    dfa=out+"/invented_dfa.json"
    base.write(dfa,control.toy_dfa([a+"abaa"+b for a in labels for b in labels],list(labels)))
    return {path:base.sha(path),dfa:base.sha(dfa)},split,folds


def run_once(paths,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned,source=paths))

    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<600,"RESOURCE_CAP"

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress, (
                ROOT/out/f"{phase}_source_journal.jsonl").open("xb") as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2

            def intake(path,digest,dfa):
                budget()
                assert path not in consumed and paths[path]==digest
                journal.write(encode(dict(path=path,sha256=digest)))
                journal.flush()
                consumed.append(path)
                if dfa:
                    return fixed_rule.read_archive(path,digest,True)
                return markers.edits.read_archive(path,digest,True)

            (text,td),(grammar,gd) = paths.items()
            assert text.endswith(".jsonl.gz") and grammar.endswith("_dfa.json" if owned else "/dfa.json")
            result = evaluate(intake(text,td,False),intake(grammar,gd,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        paths,split,folds = fixture(out)
        for audit in (False,True):
            receipt = run_once(paths,split,folds,out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result = base.readgz(out+"/producer.json.gz")
        assert all(v["support"]["passes"] for panel in result["views"].values() for v in panel.values())
        assert all(v["comparison"]["scores"]["ACTUAL_OVER_EXCHANGED"]["positive"] and v["comparison"]["scores"]["ACTUAL_OVER_GRAMMAR"]["positive"] for panel in result["views"].values() for v in panel.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["literal neighboring geometry including fixed singleton","matched exchanges preserve every shape inventory",
                "known exact edge weight signs and planted forecast","both full-sized invented paths"]))
    print(out+"/qualification.json")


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
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
