"""Calculate continuous independent repeat capacity under the novelty margin."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations_with_replacement, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1951 as memory

opened, classes, half, pairing = memory.opened, memory.classes, memory.half, memory.pairing
base, page, encode, markers = memory.base, memory.page, memory.encode, memory.markers
fixed_rule, control = memory.fixed_rule, memory.control
SOURCE, DFA = memory.SOURCE, memory.DFA
VIEWS, ORIENTATIONS, ALPHABET = memory.VIEWS, memory.ORIENTATIONS, memory.ALPHABET
OUT="results/E1952"
REG="data/metadata/E1952_registration.json"
PROTOCOL="experiments/E1952_WORD_MEMORY_CAPACITY_PROTOCOL.md"
CODE="tools/E1952.py"
SCALE=10**10
PAD=Fraction(1,10**6)


class Capacity(memory.WordMemory):
    def pair_coefficients(self,w,r,s,a):
        baseline,_,posterior=self.recurrence(w,r,s,a)
        alpha,_,x=self.memory(w,r,a)
        beta,_,y=self.memory(w,s,a)
        left_into_right=sum(n*self.base_prob(w,s,a,b) for b,n in x.items())/x.total() if alpha else Fraction(0)
        right_into_left=sum(n*self.base_prob(w,r,a,b) for b,n in y.items())/y.total() if beta else Fraction(0)
        mixed=((2-alpha-beta)*baseline+alpha*left_into_right+beta*right_into_left)/2
        return baseline,mixed,posterior


def page_coefficients(rows,law,audit):
    pairs,hits=(half.pair_oracle if audit else half.observed)(rows)
    by_fixed=defaultdict(lambda:defaultdict(Counter))
    novel=[Fraction(0),Fraction(0)]
    repeats=[Fraction(0)]*3
    observed_unfamiliar=0
    for x in rows:
        w,r,_=x.cell
        actual=x.word not in law.known[0]
        observed_unfamiliar+=actual
        if w==1:
            a=x.word
            p,q=Fraction(actual),Fraction(actual)
        else:
            a,b=pairing.bridge.fragments(x,law.orientation)
            assert set(a+b).issubset(law.alphabet)
            p,_,q=law.novelty(w,r,a)
        novel[0]+=p
        novel[1]+=q
        by_fixed[w,a][r][x.line]+=1
    for (w,a),roles in by_fixed.items():
        for r,s in combinations_with_replacement(sorted(roles),2):
            left,right=roles[r],roles[s]
            if r==s:
                n=half.choose(left.total())-sum(half.choose(count) for count in left.values())
            else:
                n=left.total()*right.total()-sum(count*right[line] for line,count in left.items())
            if n:
                coeff=(Fraction(1),)*3 if w==1 else law.pair_coefficients(w,r,s,a)
                assert all(0<=p<=1 for p in coeff)
                for j,p in enumerate(coeff):
                    repeats[j]+=n*p
    rounded=lambda floats:[round(x*SCALE) for x in floats]
    return dict(slots=len(rows),denominator=(pairs[0],len(rows)),observed=(hits[0],observed_unfamiliar),
                recurrence=rounded(repeats),unfamiliar=rounded(novel),
                stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def affine_window(a,b,limit):
    if a==b:
        return (Fraction(0),Fraction(1)) if abs(a)<=limit else None
    low,high=sorted(((-limit-a)/(b-a),(limit-a)/(b-a)))
    l,h=max(Fraction(0),low),min(Fraction(1),high)
    return (l,h) if l<=h else None


def extrema(recurrence, interval, audit):
    x,y,z=recurrence
    low,high=interval
    options=[low,high]
    curvature=x-2*y+z
    if curvature:
        pivot=(x-y)/curvature
        if low<pivot<high:
            options.append(pivot)
    if audit:
        values=[x*(1-q)**2+2*y*q*(1-q)+z*q*q for q in options]
    else:
        values=[x+q*(2*(y-x)+q*curvature) for q in options]
    return min(values),max(values),options[values.index(max(values))]


def group_rows(ledger):
    out={}
    for g,pages in ledger.items():
        nr,nn=(sum(v["denominator"][i] for v in pages.values()) for i in range(2))
        obs=[sum(v["observed"][i] for v in pages.values()) for i in range(2)]
        rates=[tuple(Fraction(1000*sum(v[metric][i] for v in pages.values()),denom*SCALE)
                     for i in range(order)) if denom else None
               for metric,order,denom in (("recurrence",3,nr),("unfamiliar",2,nn))]
        actual=[Fraction(1000*count,denom) if denom else None for count,denom in zip(obs,(nr,nn),strict=True)]
        out[g]=dict(coefficients=rates,observed=actual)
    return out


def one_case(groups,omit,audit):
    sums=[[],[]]
    observations=[]
    for idx,n in enumerate((3,2)):
        eligible=[q for g,q in groups.items() if g!=omit and q["coefficients"][idx] is not None]
        means=[sum(q["coefficients"][idx][k] for q in eligible)/len(eligible) for k in range(n)]
        actual=sum(q["observed"][idx] for q in eligible)/len(eligible)
        sums[idx]=means
        observations.append(actual)
    a,b=(v-observations[1] for v in sums[1])
    window=affine_window(a,b,Fraction(20)+PAD)
    whole=extrema(sums[0],(Fraction(0),Fraction(1)),audit)
    commons=dict(observed=list(map(float,observations)),repeat_coefficients=list(map(float,sums[0])),
                 novelty_deficits=[float(a),float(b)],
                 global_max=float(whole[1]),global_argmax=float(whole[2]))
    if window is None:
        return commons | dict(window=None,reason="UNFAMILIAR",excluded=True)
    minimum,maximum,gamma=extrema(sums[0],window,audit)
    shortage=observations[0]-maximum
    too_many=minimum-observations[0]
    rejected=shortage>1+PAD or too_many>1+PAD
    return commons | dict(window=list(map(float,window)),matching_repeat_extent=[float(minimum),float(maximum)],
                          best_recurrence_gamma=float(gamma),min_repeat_shortage=float(shortage),excluded=rejected,
                          reason=("REPEAT_SHORTAGE" if shortage>1+PAD else "REPEAT_EXCESS" if too_many>1+PAD else "OPEN"))


def evaluate(raw,dfa,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    point,deletions=[],[]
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
                law=Capacity(fitting,surface)
                fit[f]=law.fit_classes(fitting,budget)
                checkpoint(dict(view=view,orientation=orientation,stage="FIXED_ENDPOINT_FIT",fold=f,**fit[f]))
                for g,book in groups.items():
                    if fold_of[g]!=f:
                        continue
                    budget()
                    ledger[g]={p:page_coefficients(rows,law,audit) for p,rows in book.items()}
                    checkpoint(dict(view=view,orientation=orientation,stage="GROUP_CAPACITY_COEFFICIENTS",group=g,pages=len(book)))
                opened.OpenHalf.law.cache_clear()
                opened.OpenHalf.novelty.cache_clear()
                opened.OpenHalf.recurrence.cache_clear()
                opened.OpenHalf.profile.cache_clear()
                surface.key.cache_clear()
            surface.inventory.cache_clear()
            surface.completions.cache_clear()
            surface.prefix_ends.cache_clear()
            surface.suffix_destinations.cache_clear()
            moments=group_rows(ledger)
            main=one_case(moments,None,audit)
            reduce={g:one_case(moments,g,audit) for g in sorted(moments)}
            point.append(main["excluded"])
            deletions.extend(x["excluded"] for x in reduce.values())
            views[view][orientation]=dict(ledger=ledger,fit=fit,point=main,deletions=reduce)
    result="ALL_PANELS_EXCLUDED" if all(point) else "CONJUNCTION_EXCLUDED" if any(point+deletions) else "OPEN"
    return dict(outcome="WORD_MEMORY_CAPACITY_"+result,views=views,source_policy_counts=policy,
                coefficient_scale=SCALE,tolerance_padding=[PAD.numerator,PAD.denominator])


def qualify():
    memory.qualify()
    for audit in (False,True):
        assert extrema((Fraction(0),Fraction(1),Fraction(0)),(Fraction(0),Fraction(1)),audit)==(
            Fraction(0),Fraction(1,2),Fraction(1,2))
        assert extrema((Fraction(1),Fraction(2),Fraction(3)),(Fraction(1,4),Fraction(3,4)),audit)==(
            Fraction(3,2),Fraction(5,2),Fraction(3,4))
        assert affine_window(Fraction(30),Fraction(-30),Fraction(15))==(Fraction(1,4),Fraction(3,4))
        assert affine_window(Fraction(30),Fraction(41),Fraction(20)) is None
        alphabet=tuple("abc")
        dfa=control.toy_dfa(["aaab","caac","bbaa","aaaa","baac","abca","bcaa"],list(alphabet))
        fitting=[list(half.span("a",["aaab","caac","aaaa","baac"])),
                 list(half.span("b",["caac","aaab","baac","aaab"]))]
        for orientation,fixed in (("HEAD_FIXED","aa"),("TAIL_FIXED","ab")):
            law=Capacity(fitting,opened.Surface(dfa,alphabet,orientation,audit,True))
            law.odds=(2*opened.SCALE,3*opened.SCALE)
            def full(r,b):
                p=law.base_prob(4,r,fixed,b)
                beta,_,row=law.memory(4,r,fixed)
                return (1-beta)*p+beta*Fraction(row[b],max(1,row.total()))
            raw=list(law.pair_coefficients(4,0,1,fixed))
            forms=["".join(x) for x in product(alphabet,repeat=2)]
            for gamma in (Fraction(0),Fraction(3,7),Fraction(1)):
                through_counts=raw[0]*(1-gamma)**2+2*raw[1]*gamma*(1-gamma)+raw[2]*gamma**2
                lhs=lambda b: (1-gamma)*law.base_prob(4,0,fixed,b)+gamma*full(0,b)
                rhs=lambda b: (1-gamma)*law.base_prob(4,1,fixed,b)+gamma*full(1,b)
                assert through_counts==sum(lhs(b)*rhs(b) for b in forms)


def fixture(out):
    return memory.fixture(out)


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
        assert all(v["deletions"] and v["ledger"] for panel in result["views"].values() for v in panel.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["exact continuous extrema and widened familiarity windows","finite cross-law mixed moment enumerations",
                "both full-size coefficient and leave-one-group paths","two independent moment evaluations"]))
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
