"""Compare matched familiar-form probabilities at exactly supplied statuses."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations_with_replacement, product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1953 as prior
from tools import E1951 as memory

opened,pairing,half = prior.opened,prior.pairing,prior.half
base,page,encode,markers = prior.base,prior.page,prior.encode,prior.markers
fixed_rule,control = prior.fixed_rule,prior.control
SOURCE,DFA = prior.SOURCE,prior.DFA
VIEWS,ORIENTATIONS,ALPHABET = prior.VIEWS,prior.ORIENTATIONS,prior.ALPHABET
OUT="results/E1954"
REG="data/metadata/E1954_registration.json"
PROTOCOL="experiments/E1954_FAMILIAR_IDENTITY_MEMORY_PROTOCOL.md"
CODE="tools/E1954.py"
MODELS=("GRAMMAR","SIGN_MEMORY","WORD_MEMORY")


class FamiliarMemory(memory.WordMemory):
    def known_models(self,w,r,a):
        forms=sorted(self.known[w,a])
        if not forms:
            return ({},{},{}),Fraction(0),False
        base_pr={b:self.base_prob(w,r,a,b) for b in forms}
        total=sum(base_pr.values())
        assert 0<total<=1
        given={b:p/total for b,p in base_pr.items()}
        beta,sign,exact=self.memory(w,r,a)
        if not beta:
            return (given,given,given),total,False
        matched=beta/((1-beta)*total+beta)
        restricted=Counter({b:sign[b] for b in forms if sign[b]})
        models=[given]
        for row in (restricted,exact):
            n=row.total()
            assert n>0 and row.keys()<=given.keys()
            probabilities={b:(1-matched)*p+matched*Fraction(row[b],n) for b,p in given.items()}
            assert all(p>0 for p in probabilities.values()) and sum(probabilities.values())==1
            models.append(probabilities)
        return tuple(models),total,models[1]!=models[2]

    def equality(self,w,r,s,a,left,right):
        l,lp,_=left
        h,hp,_=right
        known=tuple(sum((p[b]*q[b] for b in p),Fraction(0)) for p,q in zip(l,h,strict=True))
        base=self.recurrence(w,r,s,a)[0]
        unknown_raw=base-lp*hp*known[0]
        norm=(1-lp)*(1-hp)
        assert 0<=unknown_raw<=norm
        unknown=unknown_raw/norm if norm else Fraction(0)
        return known,(unknown,)*len(MODELS)


def page_result(rows,law,audit):
    counts=defaultdict(lambda:defaultdict(lambda:[Counter(),Counter()]))
    known_distributions={}
    scores=[[] for _ in MODELS]
    better_options=0
    slot_count=0
    for x in rows:
        w,r,_=x.cell
        c=x.word not in law.known[0]
        slot_count+=c
        if w==1:
            a=x.word
        else:
            a,b=pairing.bridge.fragments(x,law.orientation)
            assert set(a+b).issubset(law.alphabet)
            key=w,r,a
            if key not in known_distributions:
                known_distributions[key]=law.known_models(w,r,a)
            rows_for_shape,known_mass,different=known_distributions[key]
            if c:
                probability=law.base_prob(w,r,a,b)/(1-known_mass)
                weights=(probability,)*len(MODELS)
            else:
                weights=tuple(p[b] for p in rows_for_shape)
                better_options+=different
            assert all(0<p<=1 for p in weights)
            for seq,p in zip(scores,weights,strict=True):
                seq.append(log2(p))
        counts[w,a][r][c][x.line]+=1
    terms=[[],[]]
    for (w,a),roles in counts.items():
        for r,s in combinations_with_replacement(sorted(roles),2):
            opportunities=[prior.cross(roles[r][c],roles[s][c],r==s) for c in range(2)]
            if not any(opportunities):
                continue
            if w==1:
                status=a not in law.known[0]
                chances=tuple((Fraction(c==status),)*len(MODELS) for c in range(2))
            else:
                chances=law.equality(w,r,s,a,known_distributions[w,r,a],known_distributions[w,s,a])
            for c,n in enumerate(opportunities):
                terms[c].append(tuple(float(n*x) for x in chances[c]))
    opportunities=half.observed(rows)[0][0]
    hits=prior.observed_repeats(rows,law.known[0],audit)
    expected=[[round(fsum(x[j] for x in all_terms),10) for j in range(len(MODELS))] for all_terms in terms]
    assert len(set(expected[1]))==1
    return dict(slots=len(rows),denominator=opportunities,observed=hits,actual_unfamiliar=slot_count,
                expected=expected,support=better_options,scores=[round(fsum(x),8) for x in scores],
                stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def compare(ledger,seed,audit):
    names=dict(zip(prior.MODELS,MODELS,strict=True))
    fit=prior.compare(ledger,seed+8,audit)
    rates={k:{names[m]:v for m,v in p.items()} for k,p in fit.items()}
    sums={g:sum(x["slots"] for x in ps.values()) for g,ps in ledger.items()}
    scores={}
    for j,(a,b) in enumerate(((2,1),(2,0),(1,0))):
        values={g:fsum(p["scores"][a]-p["scores"][b] for p in ps.values())/sums[g]
                for g,ps in ledger.items()}
        scores[MODELS[a]+"_OVER_"+MODELS[b]]=pairing.interval(values,seed+j,audit,.02)
    return dict(scores=scores,rates=rates)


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
                law=FamiliarMemory(fitting,surface)
                fit[f]=law.fit_classes(fitting,budget)
                checkpoint(dict(view=view,orientation=orientation,stage="MATCHED_MEMORY_OFF_FOLD",fold=f,**fit[f]))
                for g,book in groups.items():
                    if fold_of[g]!=f:
                        continue
                    budget()
                    ledger[g]={p:page_result(rows,law,audit) for p,rows in book.items()}
                    checkpoint(dict(view=view,orientation=orientation,stage="GROUP_KNOWN_FORM_SCORES",group=g,
                                    pages=len(book)))
                opened.OpenHalf.law.cache_clear()
                opened.OpenHalf.novelty.cache_clear()
                opened.OpenHalf.recurrence.cache_clear()
                opened.OpenHalf.profile.cache_clear()
                surface.key.cache_clear()
            counts={g:sum(p["support"] for p in z.values()) for g,z in ledger.items()}
            n=sum(counts.values())
            ng=sum(x>0 for x in counts.values())
            views[view][orientation]=dict(ledger=ledger,fit=fit,support=dict(slots=n,groups=ng,passes=n>=200 and ng>=25))
            surface.inventory.cache_clear()
            surface.completions.cache_clear()
            surface.prefix_ends.cache_clear()
            surface.suffix_destinations.cache_clear()
    prefix="FAMILIAR_IDENTITY_MEMORY_"
    if not all(p["support"]["passes"] for v in views.values() for p in v.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    score,recurrence=[],[]
    for vi,view in enumerate(VIEWS):
        for oi,orientation in enumerate(ORIENTATIONS):
            p=views[view][orientation]
            info=compare(p["ledger"],1954000+100*vi+30*oi,audit)
            p["comparison"]=info
            score.append(all(info["scores"][m]["positive"] for m in ("WORD_MEMORY_OVER_SIGN_MEMORY","WORD_MEMORY_OVER_GRAMMAR")))
            recurrence.append(info["rates"]["TOTAL"]["WORD_MEMORY"]["equivalent"])
    verdict="JOINT" if all(score+recurrence) else "SCORE_ONLY" if all(score) else "OPEN"
    return dict(outcome=prefix+verdict,views=views,source_policy_counts=policy)


def qualify():
    prior.qualify()
    alphabet=tuple("abc")
    compatible=["aaab","caac","bbaa","aaaa","baac","abca","bcaa"]
    toy=control.toy_dfa(compatible,list(alphabet))
    fitting=[list(half.span("a",["aaab","caac","aaaa","baac"])),
             list(half.span("b",["caac","aaab","baac","aaab"]))]
    for orientation,a in (("HEAD_FIXED","aa"),("TAIL_FIXED","ab")):
        for audit in (False,True):
            law=FamiliarMemory(fitting,opened.Surface(toy,alphabet,orientation,audit,True))
            law.odds=(opened.SCALE*2,opened.SCALE*3)
            fits=[law.known_models(4,r,a) for r in (0,1)]
            for r,(v,m,_) in enumerate(fits):
                beta,_,full=law.memory(4,r,a)
                for b,p in v[2].items():
                    exact=(1-beta)*law.base_prob(4,r,a,b)+beta*Fraction(full[b],full.total())
                    assert p==exact/((1-beta)*m+beta)
            known,unknown=law.equality(4,0,1,a,*fits)
            forms=["".join(x) for x in product(alphabet,repeat=2)]
            novel=[b for b in forms if b not in law.known[4,a]]
            expected=sum(law.base_prob(4,0,a,b)*law.base_prob(4,1,a,b) for b in novel)
            assert all(v==expected/((1-fits[0][1])*(1-fits[1][1])) for v in unknown)
            for m,value in enumerate(known):
                assert value==sum(fits[0][0][m][b]*fits[1][0][m][b] for b in law.known[4,a])


def fixture(out):
    path=out+"/invented.jsonl.gz"
    code={g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(pairing.ALPHABET)}
    heads=("aab","bab","cab","dab")
    tails=("aaa","aab","aac","aad")
    with gzip.open(ROOT/path,"xb") as stream:
        for i,(row,split,folds) in enumerate(prior.memory.detail.fixture()):
            known=[heads[j]+tails[(j+delta)%4] for j in range(4) for delta in (0,0,0,1)]
            pairing.rng_for("planted relative whole preference",i).shuffle(known)
            units=[["A"+code[c] for c in w] for w in known]
            spans=[[dict(start=k,end=k+1,code=c,rule_line=1) for k,c in enumerate(v)] for v in units]
            stream.write(encode(row | dict(tokens=known,units=units,spans=spans)))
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
        checks=["matched conditional memory masses and true grammar baseline","exact within-familiar and fixed unfamiliar moments",
                "two familiar choices per fixed half with planted preference","full-size independent invented phases"]))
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
