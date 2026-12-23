"""Test portability of the same-page estimate to noninitial spellings."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1937 as projection
from tools import E1955 as whole

opened,pairing,half,parity = whole.opened,whole.pairing,whole.half,whole.parity
base,page,encode,markers = whole.base,whole.page,whole.encode,whole.markers
fixed_rule,control = whole.fixed_rule,whole.control
SOURCE,DFA = whole.SOURCE,whole.DFA
VIEWS,ORIENTATIONS,ALPHABET = whole.VIEWS,whole.ORIENTATIONS,whole.ALPHABET
OUT="results/E1959"
REG="data/metadata/E1959_registration.json"
PROTOCOL="experiments/E1959_NONINITIAL_SAME_PAGE_PREFERENCES_PROTOCOL.md"
CODE="tools/E1959.py"
PageMemory, evaluate_page, compare = whole.PageMemory, whole.evaluate_page, whole.compare

def evaluate(raw,dfa,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for view in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[view].items()):
            g,f=r["group"],r["fold"]
            assert fold_of.setdefault(g,f)==f
            words=r["tokens"]
            if audit:
                retained=list(half.span(locus,words))[1:]
                assert retained==list(projection.tail_slots(locus,words[1:]))
            else:
                retained=list(projection.tail_slots(locus,words[1:]))
            groups[g][r["page"]].extend(retained)
        shape=(len(entries[view]),sum(len(rows) for book in groups.values() for rows in book.values()))
        if not owned:
            assert shape==projection.EXPECTED["TRAIN"][view]
        checkpoint(dict(view=view,stage="NONINITIAL_SCOPE",lines=shape[0],slots=shape[1]))
        views[view]={}
        for orientation in ORIENTATIONS:
            surface=opened.Surface(dfa,ALPHABET,orientation,audit,owned)
            ledger,omitted,fit={},{},{}
            for f in sorted(set(fold_of.values())):
                fitting=[rows for g,book in groups.items() if fold_of[g]!=f for rows in book.values()]
                law=PageMemory(fitting,surface)
                fit[f]=law.fit_classes(fitting,budget)
                checkpoint(dict(view=view,orientation=orientation,stage="REUSE_GLOBAL_FIT",fold=f,**fit[f]))
                for g,book in groups.items():
                    if fold_of[g]!=f:
                        continue
                    budget()
                    calculated={p:evaluate_page(rows,law,audit) for p,rows in book.items()}
                    target={p:r for p,r in calculated.items() if r["status"]=="SCORED"}
                    excluded={p:r for p,r in calculated.items() if r["status"]!="SCORED"}
                    if target:
                        ledger[g]=target
                    if excluded:
                        omitted[g]=excluded
                    checkpoint(dict(view=view,orientation=orientation,stage="SEPARATE_LINE_GROUP",group=g,
                                    pages=len(target),excluded=len(excluded)))
                opened.OpenHalf.law.cache_clear()
                opened.OpenHalf.novelty.cache_clear()
                opened.OpenHalf.recurrence.cache_clear()
                opened.OpenHalf.profile.cache_clear()
                surface.key.cache_clear()
            support={g:sum(p["support"] for p in book.values()) for g,book in ledger.items()}
            n=sum(support.values())
            ng=sum(x>0 for x in support.values())
            views[view][orientation]=dict(ledger=ledger,omitted=omitted,fit=fit,
                support=dict(slots=n,groups=ng,by_group=support,passes=n>=200 and ng>=25))
            surface.inventory.cache_clear()
            surface.completions.cache_clear()
            surface.prefix_ends.cache_clear()
            surface.suffix_destinations.cache_clear()
    prefix="NONINITIAL_SAME_PAGE_PREFERENCES_"
    if not all(p["support"]["passes"] for v in views.values() for p in v.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    score,repeat=[],[]
    for vi,view in enumerate(VIEWS):
        for oi,orientation in enumerate(ORIENTATIONS):
            q=views[view][orientation]
            info=compare(q["ledger"],1959000+100*vi+30*oi,audit)
            q["comparison"]=info
            score.append(all(info["scores"][m]["positive"] for m in ("SAME_PAGE_OVER_OTHER_GROUP","SAME_PAGE_OVER_GRAMMAR")))
            repeat.append(info["rates"]["TOTAL"]["SAME_PAGE"]["equivalent"])
    result="JOINT" if all(score+repeat) else "SCORE_ONLY" if all(score) else "OPEN"
    return dict(outcome=prefix+result,views=views,source_policy_counts=policy)


def qualify():
    whole.qualify()
    words=["d","aaa","baac","aabc"]
    reference=list(half.span("p.12",words))
    retained=list(projection.tail_slots("p.12",words[1:]))
    assert reference[1:]==retained
    assert tuple(x.cell[1] for x in retained)==(1,1,2)
    assert tuple(x.index for x in retained)==(1,2,3)


def fixture(out):
    return whole.fixture(out)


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
        assert all(v["comparison"]["scores"]["SAME_PAGE_OVER_OTHER_GROUP"]["positive"] and v["comparison"]["scores"]["SAME_PAGE_OVER_GRAMMAR"]["positive"] for panel in result["views"].values() for v in panel.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["independent tail projection with original positions","closed source and role-sensitive normalization",
                "held same-page alternatives using only tails","both full-size invented tail paths"]))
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
