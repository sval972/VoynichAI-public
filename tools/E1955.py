"""Test whether separate same-page lines predict familiar identities."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1939 as parity
from tools import E1954 as conditional

opened,pairing,half = conditional.opened,conditional.pairing,conditional.half
base,page,encode,markers = conditional.base,conditional.page,conditional.encode,conditional.markers
fixed_rule,control = conditional.fixed_rule,conditional.control
SOURCE,DFA = conditional.SOURCE,conditional.DFA
VIEWS,ORIENTATIONS,ALPHABET = conditional.VIEWS,conditional.ORIENTATIONS,conditional.ALPHABET
OUT="results/E1955"
REG="data/metadata/E1955_registration.json"
PROTOCOL="experiments/E1955_SEPARATE_LINE_WORD_PREFERENCES_PROTOCOL.md"
CODE="tools/E1955.py"
MODELS=("GRAMMAR","OTHER_GROUP","SAME_PAGE")
STRENGTH=20


class PageMemory(conditional.FamiliarMemory):
    def set_donors(self,rows):
        self.local=defaultdict(Counter)
        for x in rows:
            w,r,_=x.cell
            if w>1 and x.word in self.known[0]:
                a,b=pairing.bridge.fragments(x,self.orientation)
                self.local[w,r,a][b]+=1
        return sum(n.total() for n in self.local.values())

    def known_models(self,w,r,a):
        forms=sorted(self.known[w,a])
        if not forms:
            return ({},{},{}),Fraction(0),False
        probabilities={b:self.base_prob(w,r,a,b) for b in forms}
        total=sum(probabilities.values())
        assert 0<total<=1
        given={b:value/total for b,value in probabilities.items()}
        local=self.local[w,r,a]
        if not local:
            return (given,given,given),total,False
        count=local.total()
        weight=Fraction(count,count+STRENGTH)
        broad=self.exact[w,r,a]
        if not broad:
            broad=sum((self.exact[w,i,a] for i in range(3)),Counter())
        output=[given]
        for row in (broad,local):
            size=row.total()
            assert size>0 and row.keys()<=given.keys()
            law={b:(1-weight)*p+weight*Fraction(row[b],size) for b,p in given.items()}
            assert sum(law.values())==1
            output.append(law)
        return tuple(output),total,output[1]!=output[2]


def evaluate_page(rows,law,audit):
    split=parity.divide(rows,audit)
    identity=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest()
    if not split:
        return dict(status="INSUFFICIENT_PARITY_LINES",original_stock_sha=identity,original_slots=len(rows))
    parts=[]
    for i,target in enumerate(split):
        donors=split[1-i]
        assert not {x.line for x in target}&{x.line for x in donors}
        count=law.set_donors(donors)
        q=conditional.page_result(target,law,audit)
        q.update(lines=len({x.line for x in target}),donors=count)
        parts.append(q)
    summary=dict(slots=sum(p["slots"] for p in parts),denominator=sum(p["denominator"] for p in parts),
        observed=[sum(p["observed"][i] for p in parts) for i in range(2)],
        expected=[[round(fsum(p["expected"][i][m] for p in parts),10) for m in range(len(MODELS))] for i in range(2)],
        scores=[round(fsum(p["scores"][i] for p in parts),8) for i in range(len(MODELS))],
        actual_unfamiliar=sum(p["actual_unfamiliar"] for p in parts),support=sum(p["support"] for p in parts))
    assert summary["slots"]==len(rows)
    assert len(set(summary["expected"][1]))==1
    full=half.observed(rows)[0][0]
    assert summary["denominator"]<=full
    return summary | dict(status="SCORED",original_stock_sha=identity,original_slots=len(rows),
        pair_opportunities_between_held_sets=full-summary["denominator"],parts=parts)


def compare(ledger,seed,audit):
    old=conditional.compare(ledger,seed,audit)
    names=dict(zip(conditional.MODELS,MODELS,strict=True))
    return dict(scores={"_OVER_".join(names[x] for x in k.split("_OVER_")):v for k,v in old["scores"].items()},
                rates={k:{names[m]:v for m,v in value.items()} for k,value in old["rates"].items()})


def evaluate(raw,dfa,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for view in VIEWS:
        groups=defaultdict(lambda:defaultdict(list))
        fold_of={}
        for locus,r in sorted(entries[view].items()):
            g,f=r["group"],r["fold"]
            assert fold_of.setdefault(g,f)==f
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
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
    prefix="SEPARATE_LINE_WORD_PREFERENCES_"
    if not all(p["support"]["passes"] for v in views.values() for p in v.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    score,repeat=[],[]
    for vi,view in enumerate(VIEWS):
        for oi,orientation in enumerate(ORIENTATIONS):
            q=views[view][orientation]
            info=compare(q["ledger"],1955000+100*vi+30*oi,audit)
            q["comparison"]=info
            score.append(all(info["scores"][m]["positive"] for m in ("SAME_PAGE_OVER_OTHER_GROUP","SAME_PAGE_OVER_GRAMMAR")))
            repeat.append(info["rates"]["TOTAL"]["SAME_PAGE"]["equivalent"])
    result="JOINT" if all(score+repeat) else "SCORE_ONLY" if all(score) else "OPEN"
    return dict(outcome=prefix+result,views=views,source_policy_counts=policy)


def qualify():
    conditional.qualify()
    alphabet=tuple("abc")
    dfa=control.toy_dfa(["aaaa","aaab","aaca","aabc","baac","cabb"],list(alphabet))
    fitting=[list(half.span("a",["baac","aaab","aaaa","baac"])),
             list(half.span("b",["cabb","aaaa","aaab","baac"]))]
    rows=[x for line,words in (("p.1",["aabc","aaaa","aaab","aabc"]),("p.2",["aabc","aaab","aaab","aabc"]),
                                ("p.3",["aabc","aaaa","aaab","aabc"]),("p.4",["aabc","aaab","aaab","aabc"]))
                for x in half.span(line,words)]
    for audit in (False,True):
        law=PageMemory(fitting,opened.Surface(dfa,alphabet,"HEAD_FIXED",audit,True))
        law.odds=(2*opened.SCALE,3*opened.SCALE)
        even,odd=parity.divide(rows,audit)
        assert law.set_donors(odd)==4
        result=law.known_models(4,1,"aa")[0]
        assert result[1]==result[2]
        assert law.set_donors(even)==4
        result=law.known_models(4,1,"aa")[0]
        assert result[2]["ab"]>result[1]["ab"] and sum(result[2].values())==1
        tested=evaluate_page(rows,law,audit)
        assert tested["status"]=="SCORED" and len(tested["parts"])==2
        assert tested["pair_opportunities_between_held_sets"]==64
        assert tested["denominator"]==32
        assert evaluate_page(rows[:4],law,audit)["status"]=="INSUFFICIENT_PARITY_LINES"


def fixture(out):
    path=out+"/invented.jsonl.gz"
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(pairing.ALPHABET)}
    heads=("aab","bab","cab","dab")
    tails=("aaa","aab","aac","aad")
    with gzip.open(ROOT/path,"xb") as stream:
        for i,(row,split,folds) in enumerate(parity.fixture()):
            literal=row["locus_id"].rsplit(".",1)[0]
            shift=sha256(literal.encode()).digest()[0]%4
            pattern=list(range(4))*4
            pairing.rng_for("planted page preferences",i).shuffle(pattern)
            words=[heads[j]+tails[(j+shift)%4] for j in pattern]
            units=[["A"+code[c] for c in w] for w in words]
            spans=[[dict(start=k,end=k+1,code=c,rule_line=1) for k,c in enumerate(v)] for v in units]
            stream.write(encode(row | dict(tokens=words,units=units,spans=spans)))
    dfa=out+"/invented_dfa.json"
    base.write(dfa,control.toy_dfa(sorted(a+b for a in heads for b in tails),list("abcd")))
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
        assert all(v["comparison"]["scores"]["SAME_PAGE_OVER_OTHER_GROUP"]["positive"] and v["comparison"]["scores"]["SAME_PAGE_OVER_GRAMMAR"]["positive"] for panel in result["views"].values() for v in panel.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["opposite literal line sets and strict exclusions","matched local donor weighting and global known support",
                "within-set repetition opportunities and planted page preferences","full-size independent invented phases"]))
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
