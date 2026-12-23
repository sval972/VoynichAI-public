"""Test complete-word and sign-only memory at the same observed-half support."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1950 as opened

odds, classes, detail, pairing, half = opened.odds, opened.classes, opened.detail, opened.pairing, opened.half
base, page, encode, markers = opened.base, opened.page, opened.encode, opened.markers
fixed_rule, control = opened.fixed_rule, opened.control
SOURCE, DFA = opened.SOURCE, opened.DFA
VIEWS, ORIENTATIONS, ALPHABET = opened.VIEWS, opened.ORIENTATIONS, opened.ALPHABET
OUT="results/E1951"
REG="data/metadata/E1951_registration.json"
PROTOCOL="experiments/E1951_MATCHED_WORD_MEMORY_PROTOCOL.md"
CODE="tools/E1951.py"
MODELS=("GRAMMAR","SIGN_MEMORY","WORD_MEMORY")
STRENGTH=20


class WordMemory(opened.OpenHalf):
    def __init__(self, fitting, surface):
        super().__init__(fitting,surface)
        self.exact=defaultdict(Counter)
        self.coarse=defaultdict(Counter)
        for rows in fitting:
            for x in rows:
                w,r,_=x.cell
                if w>1:
                    a,b=pairing.bridge.fragments(x,self.orientation)
                    u=pairing.bridge.fixed_sign(a,self.orientation)
                    self.exact[w,r,a][b]+=1
                    self.coarse[w,r,u][b]+=1

    def memory(self,w,r,a):
        target=self.exact[w,r,a]
        u=pairing.bridge.fixed_sign(a,self.orientation)
        broad=self.coarse[w,r,u]
        strength=Fraction(target.total(),target.total()+STRENGTH)
        return strength,broad,target

    def base_prob(self,w,r,a,b):
        k,stock,*_=self.profile(w,r,a)
        rows,normal=self.law(w,r,a)
        group=self.surface.key(a,b)
        return Fraction((1+k*stock[b])*rows[2][group],normal[2])

    def word_scores(self,w,r,a,b):
        p=self.base_prob(w,r,a,b)
        strength,*mem=self.memory(w,r,a)
        if self.audit:
            baseline=log2(p)
        else:
            baseline=log2(p.numerator)-log2(p.denominator)
        return [baseline]+[log2((1-strength)*p+strength*Fraction(row[b],max(1,row.total()))) for row in mem]

    def novelty(self,w,r,a):
        baseline=super().novelty(w,r,a)[2]
        weight,*counts=self.memory(w,r,a)
        known=self.known[w,a]
        return (baseline,*[(1-weight)*baseline+weight*Fraction(sum(n for b,n in row.items() if b not in known),
                                                                max(1,row.total())) for row in counts])

    def recurrence(self,w,r,s,a):
        baseline=super().recurrence(w,r,s,a)[2]
        u,*left=self.memory(w,r,a)
        v,*right=self.memory(w,s,a)
        out=[baseline]
        for f,g in zip(left,right,strict=True):
            # Conditioning on the same fixed half makes a common moving string
            # exactly equivalent to a repeated complete word.
            fn,gn=max(1,f.total()),max(1,g.total())
            if self.audit:
                memory_dot=sum(f[b]*g[b] for b in f.keys()&g.keys())
            else:
                shorter,longer=(f,g) if len(f)<=len(g) else (g,f)
                memory_dot=sum(n*longer[b] for b,n in shorter.items())
            left_base=sum(n*self.base_prob(w,r,a,b) for b,n in g.items())/gn if v else Fraction(0)
            right_base=sum(n*self.base_prob(w,s,a,b) for b,n in f.items())/fn if u else Fraction(0)
            out.append((1-u)*(1-v)*baseline+(1-u)*v*left_base+u*(1-v)*right_base+
                       u*v*Fraction(memory_dot,fn*gn))
        return tuple(out)

    def support(self,rows):
        available=distinct=novel=0
        for x in rows:
            w,r,_=x.cell
            if w<=1:
                continue
            a,b=pairing.bridge.fragments(x,self.orientation)
            _,broad,exact=self.memory(w,r,a)
            fine_size,broad_size=exact.total(),broad.total()
            available+=fine_size>0
            novel+=b not in self.known[w,a]
            if fine_size:
                assert exact.keys()<=broad.keys()
                distinct+=any(exact[k]*broad_size != n*fine_size for k,n in broad.items())
        return [available,distinct,novel]


def comparison(book,seed,audit):
    old=opened.aggregate(book,seed,audit)
    names=dict(zip(opened.MODELS,MODELS,strict=True))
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
            assert f==fold_of.setdefault(g,f)
            groups[g][r["page"]].extend(half.span(locus,r["tokens"]))
        views[view]={}
        for orientation in ORIENTATIONS:
            surface=opened.Surface(dfa,ALPHABET,orientation,audit,owned)
            ledger,fit={},{}
            for f in sorted(set(fold_of.values())):
                fitting=[rows for g,book in groups.items() if fold_of[g]!=f for rows in book.values()]
                law=WordMemory(fitting,surface)
                fit[f]=law.fit_classes(fitting,budget)
                checkpoint(dict(view=view,orientation=orientation,stage="FIT_GRAMMAR_AND_MEMORY",fold=f,
                                exact_rows=len(law.exact),coarse_rows=len(law.coarse),**fit[f]))
                for g,book in groups.items():
                    if fold_of[g]!=f:
                        continue
                    budget()
                    ledger[g]={p:opened.native_page(rows,law,audit) | dict(support=law.support(rows))
                               for p,rows in book.items()}
                    checkpoint(dict(view=view,orientation=orientation,stage="GROUP_MEMORY_SCORES",group=g,pages=len(book)))
                opened.OpenHalf.law.cache_clear()
                opened.OpenHalf.novelty.cache_clear()
                opened.OpenHalf.recurrence.cache_clear()
                opened.OpenHalf.profile.cache_clear()
                surface.key.cache_clear()
            slots=[sum(r["support"][i] for ps in ledger.values() for r in ps.values()) for i in range(3)]
            breadth=[sum(sum(r["support"][i] for r in ps.values())>0 for ps in ledger.values()) for i in range(3)]
            views[view][orientation]=dict(ledger=ledger,fit=fit,
                support=dict(slots=slots,groups=breadth,passes=slots[1]>=200 and breadth[1]>=25))
            surface.inventory.cache_clear()
            surface.completions.cache_clear()
            surface.prefix_ends.cache_clear()
            surface.suffix_destinations.cache_clear()
    prefix="MATCHED_WORD_MEMORY_"
    if not all(p["support"]["passes"] for v in views.values() for p in v.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    positive,adequate=[],[]
    for vi,view in enumerate(VIEWS):
        for oi,orientation in enumerate(ORIENTATIONS):
            p=views[view][orientation]
            q=comparison(p["ledger"],1951000+100*vi+30*oi,audit)
            p["comparison"]=q
            positive.append(all(q["scores"][k]["positive"] for k in ("WORD_MEMORY_OVER_SIGN_MEMORY","WORD_MEMORY_OVER_GRAMMAR")))
            adequate.append(all(q["rates"][k]["WORD_MEMORY"]["equivalent"] for k in ("EXACT","UNFAMILIAR")))
    verdict="JOINT" if all(positive) and all(adequate) else "SCORE_ONLY" if all(positive) else "OPEN"
    return dict(outcome=prefix+verdict,views=views,source_policy_counts=policy)


def qualify():
    opened.qualify()
    alphabet=tuple("abc")
    fitted=[list(half.span("a",["aaab","caac","aaaa","baac"])),
            list(half.span("b",["caac","aaab","baac","aaab"]))]
    toy=control.toy_dfa(["aaab","caac","bbaa","aaaa","baac","abca","bcaa"],list(alphabet))
    for orientation in ORIENTATIONS:
        a="aa" if orientation=="HEAD_FIXED" else "ab"
        for audit in (False,True):
            law=WordMemory(fitted,opened.Surface(toy,alphabet,orientation,audit,True))
            law.odds=(2*opened.SCALE,3*opened.SCALE)
            k=4
            def enumerated(r):
                beta,*rs=law.memory(k,r,a)
                names=["".join(x) for x in product(alphabet,repeat=2)]
                p={b:law.base_prob(k,r,a,b) for b in names}
                assert sum(p.values())==1
                predictions=[p]
                for row in rs:
                    predictions.append({b:(1-beta)*p[b]+beta*Fraction(row[b],max(1,row.total())) for b in names})
                for index,prob in enumerate(predictions):
                    assert sum(prob.values())==1 and min(prob.values())>0
                    assert sum(q for b,q in prob.items() if b not in law.known[k,a])==law.novelty(k,r,a)[index]
                assert beta>0 and rs[0]!=rs[1]
                return predictions
            p,q=enumerated(0),enumerated(1)
            exact=tuple(sum(x[b]*y[b] for b in x) for x,y in zip(p,q,strict=True))
            assert exact==law.recurrence(k,0,1,a)


def fixture(out):
    path=out+"/invented.jsonl.gz"
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(pairing.ALPHABET)}
    heads=("aab","bab","cab","dab")
    tails=("aaa","aab","aac","aad")
    with gzip.open(ROOT/path,"xb") as stream:
        for i,(row,split,folds) in enumerate(detail.fixture()):
            indexes=list(range(4))*4
            pairing.rng_for("planted exact words",i).shuffle(indexes)
            words=[heads[j]+tails[j] for j in indexes]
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
        assert all(v["comparison"]["scores"]["WORD_MEMORY_OVER_SIGN_MEMORY"]["positive"] and v["comparison"]["scores"]["WORD_MEMORY_OVER_GRAMMAR"]["positive"] for panel in result["views"].values() for v in panel.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["equal mixture mass with nested empirical rows","full finite probabilities and exact dot products",
                "planted whole identities within matched grammar and sign classes","full-size independent invented phases"]))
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
