"""Separate unfamiliarity counts, their positions and exact cross-line recurrence."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1950 as opened
from tools import E1951 as memory

pairing, half = opened.pairing, opened.half
base, page, encode, markers = opened.base, opened.page, opened.encode, opened.markers
fixed_rule, control = opened.fixed_rule, opened.control
SOURCE, DFA = opened.SOURCE, opened.DFA
VIEWS, ORIENTATIONS, ALPHABET = opened.VIEWS, opened.ORIENTATIONS, opened.ALPHABET
OUT="results/E1953"
REG="data/metadata/E1953_registration.json"
PROTOCOL="experiments/E1953_FAMILIARITY_CLASS_RECURRENCE_PROTOCOL.md"
CODE="tools/E1953.py"
MODELS=("GRAMMAR","CELL_COUNTS","SLOT_CLASS")
STRATA=("FAMILIAR","UNFAMILIAR","TOTAL")


class Familiarity(opened.OpenHalf):
    def grammar_weight(self,w,r,a,b):
        power,stock,*_=self.profile(w,r,a)
        weights,den=self.law(w,r,a)
        group=self.surface.key(a,b)
        return Fraction((1+power*stock[b])*weights[2][group],den[2])

    def dot(self,w,r,s,a):
        total=self.recurrence(w,r,s,a)[2]
        common_known=self.known[w,a]
        known=sum((self.grammar_weight(w,r,a,b)*self.grammar_weight(w,s,a,b) for b in common_known),Fraction(0))
        unknown=total-known
        assert 0<=known<=total<=1
        left=self.novelty(w,r,a)[2]
        right=self.novelty(w,s,a)[2]
        probabilities=((1-left)*(1-right),left*right)
        parts=(known,unknown)
        conditional=tuple(p/q if q else Fraction(0) for p,q in zip(parts,probabilities,strict=True))
        assert all(0<=p<=1 for p in conditional)
        return parts,conditional


def cross(left,right,same):
    if same:
        return half.choose(left.total())-sum(half.choose(n) for n in left.values())
    return left.total()*right.total()-sum(n*right[line] for line,n in left.items())


def sampled_same_class(left,right,c,same):
    if same:
        n=sum(x.total() for x in left)
        if n<2:
            return Fraction(0)
        return Fraction(half.choose(left[c].total()),half.choose(n))
    return Fraction(left[c].total(),sum(x.total() for x in left))*Fraction(
        right[c].total(),sum(x.total() for x in right))


def observed_repeats(rows, known, audit):
    if audit:
        out=[0,0]
        for x,y in combinations(rows,2):
            if x.line!=y.line and x.word==y.word:
                out[x.word not in known]+=1
        return out
    global_count=Counter(x.word for x in rows)
    line_count=Counter((x.line,x.word) for x in rows)
    out=[0,0]
    for word,n in global_count.items():
        out[word not in known]+=half.choose(n)
    for (_,word),n in line_count.items():
        out[word not in known]-=half.choose(n)
    return out


def page_result(rows,law,audit):
    same_page=defaultdict(lambda:defaultdict(lambda:[Counter(),Counter()]))
    base_unfamiliar=[]
    varying=0
    mixed_slots=0
    actual_novel=0
    for x in rows:
        w,r,_=x.cell
        c=x.word not in law.known[0]
        actual_novel+=c
        if w==1:
            a=x.word
            p=Fraction(c)
        else:
            a,b=pairing.bridge.fragments(x,law.orientation)
            assert set(a+b).issubset(law.alphabet)
            p=law.novelty(w,r,a)[2]
            assert p>0 if c else p<1
        varying+=0<p<1
        base_unfamiliar.append(p)
        same_page[w,a][r][c][x.line]+=1
    expected=[[],[]]
    stock_pages=0
    # Each result term contains all laws for one group of opportunities.
    for (w,a),roles in same_page.items():
        for left in roles.values():
            if all(x.total() for x in left) and len(left[0].keys()|left[1].keys())>=2:
                mixed_slots+=sum(x.total() for x in left)
        for r,s in combinations_with_replacement(sorted(roles),2):
            left,right=roles[r],roles[s]
            shape=(r==s)
            n=cross(left[0]+left[1],right[0]+right[1],shape)
            if not n:
                continue
            stock_pages+=n
            if w==1:
                status=a not in law.known[0]
                parts=conditional=tuple(Fraction(i==status) for i in range(2))
            else:
                parts,conditional=law.dot(w,r,s,a)
            for c in range(2):
                count_same=cross(left[c],right[c],shape)
                chance=sampled_same_class(left,right,c,shape)
                expected[c].append((n*parts[c],n*chance*conditional[c],count_same*conditional[c]))
    pair_count=half.observed(rows)[0][0]
    repeats=observed_repeats(rows,law.known[0],audit)
    fits=[[round(fsum(float(a[k]) for a in events),10) for k in range(len(MODELS))] for events in expected]
    assert 0<=stock_pages<=pair_count
    return dict(slots=len(rows),denominator=pair_count,observed=repeats,actual_unfamiliar=actual_novel,
        expected=fits,expected_unfamiliar=round(fsum(map(float,base_unfamiliar)),10),
        support=[varying,mixed_slots],comparable_pairs=stock_pages,
        stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def compare(ledger,seed,audit):
    opportunities={g:sum(p["denominator"] for p in pages.values()) for g,pages in ledger.items()}
    strata={}
    for k,name in enumerate(STRATA):
        ids=(k,) if k<2 else (0,1)
        obs={g:float(Fraction(1000*sum(p["observed"][i] for p in z.values() for i in ids),opportunities[g]))
             for g,z in ledger.items() if opportunities[g]}
        strata[name]={}
        for j,m in enumerate(MODELS):
            expected={g:1000*fsum(p["expected"][i][j] for p in z.values() for i in ids)/opportunities[g]
                      for g,z in ledger.items() if g in obs}
            effect=pairing.interval({g:y-expected[g] for g,y in obs.items()},seed+4*k+j,audit,1)
            strata[name][m]=effect | dict(observed=fsum(obs.values())/len(obs),
                                          expected=fsum(expected.values())/len(expected))
    return strata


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
                law=Familiarity(fitting,surface)
                fit[f]=law.fit_classes(fitting,budget)
                checkpoint(dict(view=view,orientation=orientation,stage="BASE_GRAMMAR_FIT",fold=f,**fit[f]))
                for g,book in groups.items():
                    if fold_of[g]!=f:
                        continue
                    budget()
                    ledger[g]={p:page_result(rows,law,audit) for p,rows in book.items()}
                    checkpoint(dict(view=view,orientation=orientation,stage="GROUP_FAMILIARITY_PAIRS",group=g,pages=len(book)))
                law.law.cache_clear()
                law.novelty.cache_clear()
                law.recurrence.cache_clear()
                law.profile.cache_clear()
                surface.key.cache_clear()
            slots=[sum(row["support"][i] for ps in ledger.values() for row in ps.values()) for i in range(2)]
            breadth=[sum(sum(row["support"][i] for row in ps.values())>0 for ps in ledger.values()) for i in range(2)]
            views[view][orientation]=dict(ledger=ledger,fit=fit,
                support=dict(slots=slots,groups=breadth,passes=slots[0]>=200 and breadth[0]>=25))
            surface.inventory.cache_clear()
            surface.completions.cache_clear()
            surface.prefix_ends.cache_clear()
            surface.suffix_destinations.cache_clear()
    prefix="FAMILIARITY_CLASS_RECURRENCE_"
    if not all(p["support"]["passes"] for v in views.values() for p in v.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    counts,slot,short=[],[],[]
    for vi,view in enumerate(VIEWS):
        for oi,orientation in enumerate(ORIENTATIONS):
            p=views[view][orientation]
            p["comparison"]=compare(p["ledger"],1953000+100*vi+30*oi,audit)
            q=p["comparison"]["TOTAL"]
            counts.append(q["CELL_COUNTS"]["equivalent"])
            slot.append(q["SLOT_CLASS"]["equivalent"])
            short.append(q["SLOT_CLASS"]["positive"])
    result="BOTH_CLASS_CONTROLS_EQUIVALENT" if all(counts+slot) else (
           "SLOT_CLASS_EQUIVALENT" if all(slot) else (
           "COUNTS_EQUIVALENT" if all(counts) else (
           "RESIDUAL_SHORTAGE" if all(short) else "OPEN")))
    return dict(outcome=prefix+result,views=views,source_policy_counts=policy)


def qualify():
    opened.qualify()
    for audit in (False,True):
        categories=[Counter({"same":2}),Counter({"other":2})]
        assert cross(categories[0],categories[0],True)==0
        assert cross(categories[1],categories[1],True)==0
        assert cross(categories[0]+categories[1],categories[0]+categories[1],True)==4
        assert sampled_same_class(categories,categories,0,True)==Fraction(1,6)
        assert sampled_same_class(categories,categories,1,True)==Fraction(1,6)
        ref=[]
        for q in combinations(range(4),2):
            ref.append(int(0 in q and 2 in q))
        assert Fraction(sum(ref),len(ref))==sampled_same_class(categories,categories,0,True)

        abc=tuple("abc")
        fixture=["aaab","caac","bbaa","aaaa","baac","abca","bcaa"]
        dfa=control.toy_dfa(fixture,list(abc))
        rows=[list(half.span("a",["aaab","caac","aaaa","baac"])),
              list(half.span("b",["caac","aaab","baac","aaab"]))]
        for ori,a in (("HEAD_FIXED","aa"),("TAIL_FIXED","ab")):
            t=Familiarity(rows,opened.Surface(dfa,abc,ori,audit,True))
            t.odds=(2*opened.SCALE,3*opened.SCALE)
            candidates=["".join(x) for x in product(abc,repeat=2)]
            raw,cond=t.dot(4,0,1,a)
            expected=[[],[]]
            for c in range(2):
                chosen=[b for b in candidates if (b not in t.known[4,a])==bool(c)]
                pl=[t.grammar_weight(4,0,a,b) for b in chosen]
                pr=[t.grammar_weight(4,1,a,b) for b in chosen]
                joint=sum(x*y for x,y in zip(pl,pr,strict=True))
                expected[0].append(joint)
                expected[1].append(joint/(sum(pl)*sum(pr)))
            assert [list(raw),list(cond)]==expected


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
        assert all(v["support"]["passes"] for panel in result["views"].values() for v in panel.values())
        assert all(v["comparison"]["TOTAL"] for panel in result["views"].values() for v in panel.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["exact within-class and complement dot products","different-line hypergeometric counts versus actual placements",
                "observed moments independently counted","full-size invented count and slot variants"]))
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
