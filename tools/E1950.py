"""Forecast an open moving half and its independent slot moments."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations_with_replacement, product
from math import fsum, gcd, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1948 as odds

classes, detail, pairing, half = odds.classes, odds.detail, odds.pairing, odds.half
base, page, encode, markers = odds.base, odds.page, odds.encode, odds.markers
fixed_rule, control = odds.fixed_rule, odds.control
VIEWS, ORIENTATIONS = odds.VIEWS, odds.ORIENTATIONS
SOURCE, DFA = odds.SOURCE, odds.DFA
SCALE=odds.SCALE
ALPHABET=tuple(sorted(pairing.ALPHABET))
OUT="results/E1950"
REG="data/metadata/E1950_registration.json"
PROTOCOL="experiments/E1950_OPEN_MOVING_HALF_PROTOCOL.md"
CODE="tools/E1950.py"
MODELS=("JOIN","ALPHABET","GRAMMAR")


class Surface:
    """Count finite candidate groups by join sign and immutable grammar class."""

    def __init__(self, dfa, alphabet, orientation, audit, owned):
        self.category=classes.classify(dfa,audit,owned)
        self.alphabet=alphabet
        self.letters=set(dfa["alphabet"])
        assert self.letters.issubset(alphabet)
        self.transitions=dfa["transitions"]
        self.accepting=frozenset(i for i,v in enumerate(dfa["accepting"]) if v)
        self.cap=dfa["length_bounds"][1]
        self.orientation=orientation
        self.audit=audit

    def state_after(self, start, word):
        for c in word:
            start=self.transitions[start].get(c)
            if start is None:
                break
        return start

    def step(self, previous):
        following=Counter()
        for s,mass in previous.items():
            for t in self.transitions[s].values():
                following[t]+=mass
        return following

    @cache
    def completions(self, state, n):
        if self.audit:
            reached=Counter({state:1})
            for _ in range(n):
                reached=self.step(reached)
            return sum(reached[s] for s in self.accepting)
        if n==0:
            return int(state in self.accepting)
        return sum(self.completions(x,n-1) for x in self.transitions[state].values())

    @cache
    def prefix_ends(self, n):
        reached=Counter({0:1})
        for _ in range(n-1):
            reached=self.step(reached)
        final=defaultdict(Counter)
        for s,n_paths in reached.items():
            for c,t in self.transitions[s].items():
                final[c][t]+=n_paths
        return dict(final)

    @cache
    def suffix_destinations(self, fixed):
        if self.audit:
            states=self.accepting
            for c in reversed(fixed):
                states=frozenset(s for s,edges in enumerate(self.transitions) if edges.get(c) in states)
            return states
        return frozenset(s for s in range(len(self.transitions))
                         if self.state_after(s,fixed) in self.accepting)

    @cache
    def inventory(self, fixed, k):
        all_per_sign=len(self.alphabet)**(k-1)
        if not self.letters.issuperset(fixed) or len(fixed)+k>self.cap:
            return {(v,0):all_per_sign for v in self.alphabet}
        allowed=len(self.letters)**(k-1)
        accepted={}
        if self.orientation=="HEAD_FIXED":
            at=self.state_after(0,fixed)
            if at is not None:
                for v,s in self.transitions[at].items():
                    accepted[v]=self.completions(s,k-1)
        else:
            arrivals=self.prefix_ends(k)
            destinations=self.suffix_destinations(fixed)
            accepted={v:sum(m for s,m in reached.items() if s in destinations)
                      for v,reached in arrivals.items()}
        result={}
        for v in self.alphabet:
            in_alphabet=allowed if v in self.letters else 0
            amounts=(all_per_sign-in_alphabet,in_alphabet-accepted.get(v,0),accepted.get(v,0))
            assert min(amounts)>=0 and sum(amounts)==all_per_sign
            result.update({(v,c):n for c,n in enumerate(amounts) if n})
        return result

    @cache
    def key(self, fixed, moving):
        if self.orientation=="HEAD_FIXED":
            return moving[0],self.category(fixed+moving)
        return moving[-1],self.category(moving+fixed)


class OpenHalf:
    def __init__(self, fitting, surface):
        self.surface=surface
        self.orientation=surface.orientation
        self.audit=surface.audit
        self.alphabet=surface.alphabet
        self.known=defaultdict(set)
        self.fragments=defaultdict(Counter)
        observed=Counter()
        for rows in fitting:
            observed.update(pairing.statistics(rows,self.orientation))
            for slot in rows:
                self.known[0].add(slot.word)
                width,role,_=slot.cell
                if width>1:
                    fixed,moving=pairing.bridge.fragments(slot,self.orientation)
                    assert set(slot.word).issubset(self.alphabet)
                    self.fragments[width,role][moving]+=1
                    self.known[width,fixed].add(moving)
        self.join=pairing.JoinLaw(observed,self.audit)

    @cache
    def profile(self, width, role, fixed):
        k=width-len(fixed)
        assert k>0
        power=len(self.alphabet)**k
        inventory=self.surface.inventory(fixed,k)
        stock=self.fragments[width,role]
        by_class=Counter()
        for b,n in stock.items():
            assert len(b)==k
            by_class[self.surface.key(fixed,b)]+=n
        assert by_class.keys()<=inventory.keys()
        masses={g:amount+power*by_class[g] for g,amount in inventory.items()}
        assert sum(masses.values())==power*(stock.total()+1)
        u=pairing.bridge.fixed_sign(fixed,self.orientation)
        weights=self.join.weights(width,role,u,self.alphabet)
        return power,stock,by_class,masses,{g:weights[g[0]] for g in masses}

    def fit_classes(self, fitting, budget):
        hist=[Counter(),Counter()]
        successes=[0,0]
        for rows in fitting:
            budget()
            for x in rows:
                w,r,_=x.cell
                if w<=1:
                    continue
                a,b=pairing.bridge.fragments(x,self.orientation)
                _,_,_,mass,weight=self.profile(w,r,a)
                totals=[sum(n*weight[g] for g,n in mass.items() if g[1]==i) for i in range(3)]
                target=self.surface.key(a,b)[1]
                whole=sum(totals)
                for j,floor in enumerate(odds.CLASS_TESTS):
                    used=sum(totals[floor:])
                    if 0<used<whole:
                        bucket=max(1,min(SCALE-1,(used*SCALE+whole//2)//whole))
                        hist[j][bucket]+=1
                        successes[j]+=target>=floor
        self.odds=tuple(odds.fitted_multiplier(h,n,self.audit) for h,n in zip(hist,successes,strict=True))
        return dict(numerator=self.odds,denominator=SCALE,variable=[h.total() for h in hist],success=successes,
                    histogram_sha=sha256(encode([sorted(x.items()) for x in hist])).hexdigest())

    @cache
    def law(self,w,r,a):
        power,stock,_,masses,join=self.profile(w,r,a)
        rows=[join]
        for threshold,ticket in zip(odds.CLASS_TESTS,self.odds,strict=True):
            row={g:n*(ticket if g[1]>=threshold else SCALE) for g,n in join.items()}
            common=gcd(*row.values())
            rows.append({g:n//common for g,n in row.items()})
        den=[sum(masses[g]*n for g,n in row.items()) for row in rows]
        return rows,den

    def word_scores(self,w,r,a,b):
        power,stock,*_=self.profile(w,r,a)
        group=self.surface.key(a,b)
        rows,totals=self.law(w,r,a)
        prior=power*stock[b]+1
        scores=[]
        for row,total in zip(rows,totals,strict=True):
            mass=prior*row[group]
            if self.audit:
                scores.append(log2(Fraction(mass,total)))
            else:
                scores.append(log2(mass)-log2(total))
        return scores

    @cache
    def novelty(self,w,r,a):
        power,stock,*_=self.profile(w,r,a)
        rows,totals=self.law(w,r,a)
        known=Counter()
        for b in self.known[w,a]:
            known[self.surface.key(a,b)]+=1+power*stock[b]
        return tuple(Fraction(total-sum(n*row[g] for g,n in known.items()),total)
                     for row,total in zip(rows,totals,strict=True))

    @cache
    def recurrence(self,w,r,s,a):
        power,left,lc,*_=self.profile(w,r,a)
        _,right,rc,*_=self.profile(w,s,a)
        uniform=self.surface.inventory(a,w-len(a))
        # Compare cross products of empirical occurrences only where they overlap.
        dot=Counter()
        if self.audit:
            for b in left.keys()&right.keys():
                dot[self.surface.key(a,b)]+=left[b]*right[b]
        else:
            if len(left)>len(right):
                left,right=right,left
            for b,n in left.items():
                if right[b]:
                    dot[self.surface.key(a,b)]+=n*right[b]
        cross_mass={g:C+power*(lc[g]+rc[g])+power*power*dot[g] for g,C in uniform.items()}
        rows_l,total_l=self.law(w,r,a)
        rows_r,total_r=self.law(w,s,a)
        return tuple(Fraction(sum(n*l[g]*h[g] for g,n in cross_mass.items()),z*q)
                     for l,h,z,q in zip(rows_l,rows_r,total_l,total_r,strict=True))
def native_page(rows, law, audit):
    opportunities, observed=(half.pair_oracle if audit else half.observed)(rows)
    by_fixed=defaultdict(lambda:defaultdict(Counter))
    source=[]
    novelty=[]
    counts=[0,0,0]
    original=0
    for x in rows:
        w,r,_=x.cell
        original+=x.word not in law.known[0]
        if w==1:
            a=x.word
            novelty.append((float(a not in law.known[0]),)*len(MODELS))
        else:
            assert set(x.word).issubset(law.alphabet)
            a,b=pairing.bridge.fragments(x,law.orientation)
            source.append(law.word_scores(w,r,a,b))
            novelty.append(tuple(map(float,law.novelty(w,r,a))))
            _,stock,_,mass,_=law.profile(w,r,a)
            available={key[1] for key in mass}
            counts[0]+=2 in available and len(available)>1
            counts[1]+=0 in available and len(available)>1
            counts[2]+=b not in stock
        by_fixed[w,a][r][x.line]+=1
    recurrence=[]
    for (w,a),roles in by_fixed.items():
        for r,s in combinations_with_replacement(sorted(roles),2):
            left,right=roles[r],roles[s]
            if r==s:
                n=half.choose(left.total())-sum(half.choose(j) for j in left.values())
            else:
                n=left.total()*right.total()-sum(j*right[l] for l,j in left.items())
            if n:
                p=(Fraction(1),)*len(MODELS) if w==1 else law.recurrence(w,r,s,a)
                recurrence.append(tuple(float(n*q) for q in p))
    def sums(values,precision):
        return [round(fsum(r[i] for r in values),precision) for i in range(len(MODELS))]
    return dict(slots=len(rows),denominator=(opportunities[0],len(rows)),observed=(observed[0],original),
                expected=[sums(recurrence,10),sums(novelty,10)],scores=sums(source,8),support=counts,
                stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def aggregate(ledger,seed,audit):
    lengths={g:sum(p["slots"] for p in pages.values()) for g,pages in ledger.items()}
    scores={}
    for i,(a,b) in enumerate(((2,1),(2,0),(1,0))):
        d={g:fsum(p["scores"][a]-p["scores"][b] for p in z.values())/lengths[g] for g,z in ledger.items()}
        scores[MODELS[a]+"_OVER_"+MODELS[b]]=pairing.interval(d,seed+i,audit,.02)
    rates={}
    for i,(endpoint,margin,sign) in enumerate((("EXACT",1,-1),("UNFAMILIAR",20,1))):
        opportunities={g:sum(p["denominator"][i] for p in book.values()) for g,book in ledger.items()}
        orig={g:float(Fraction(1000*sum(r["observed"][i] for r in book.values()),opportunities[g]))
              for g,book in ledger.items() if opportunities[g]}
        rates[endpoint]={}
        for j,m in enumerate(MODELS):
            expected={g:1000*fsum(p["expected"][i][j] for p in book.values())/opportunities[g]
                      for g,book in ledger.items() if g in orig}
            residual={g:sign*(expected[g]-v) for g,v in orig.items()}
            effect=pairing.interval(residual,seed+8+3*i+j,audit,margin)
            rates[endpoint][m]=effect | dict(observed=fsum(orig.values())/len(orig),
                                            expected=fsum(expected.values())/len(expected))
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
            surface=Surface(dfa,ALPHABET,orientation,audit,owned)
            ledger,fit={},{}
            for f in sorted(set(fold_of.values())):
                fitting=[rows for g,book in groups.items() if fold_of[g]!=f for rows in book.values()]
                law=OpenHalf(fitting,surface)
                fit[f]=law.fit_classes(fitting,budget)
                checkpoint(dict(view=view,orientation=orientation,stage="OTHER_FOLD_OPEN_STOCK",fold=f,**fit[f]))
                for g,book in groups.items():
                    if fold_of[g]==f:
                        budget()
                        ledger[g]={p:native_page(rows,law,audit) for p,rows in book.items()}
                        checkpoint(dict(view=view,orientation=orientation,stage="GROUP_OPEN_SCORE",group=g,pages=len(book)))
                law.law.cache_clear()
                law.novelty.cache_clear()
                law.recurrence.cache_clear()
                law.profile.cache_clear()
                surface.key.cache_clear()
            slots=[sum(r["support"][i] for b in ledger.values() for r in b.values()) for i in range(3)]
            breadth=[sum(sum(r["support"][i] for r in b.values())>0 for b in ledger.values()) for i in range(3)]
            gate=slots[0]>=200 and breadth[0]>=25
            views[view][orientation]=dict(ledger=ledger,fit=fit,support=dict(slots=slots,groups=breadth,passes=gate))
            surface.inventory.cache_clear()
            surface.completions.cache_clear()
            surface.prefix_ends.cache_clear()
            surface.suffix_destinations.cache_clear()
    prefix="OPEN_MOVING_HALF_"
    if not all(p["support"]["passes"] for v in views.values() for p in v.values()):
        return dict(outcome=prefix+"UNASSESSABLE",views=views,source_policy_counts=policy)
    positive,calibrated=[],[]
    for vi,view in enumerate(VIEWS):
        for oi,orientation in enumerate(ORIENTATIONS):
            p=views[view][orientation]
            stats=aggregate(p["ledger"],1950000+100*vi+30*oi,audit)
            p["comparison"]=stats
            positive.append(stats["scores"]["GRAMMAR_OVER_ALPHABET"]["positive"])
            calibrated.append(all(stats["rates"][m]["GRAMMAR"]["equivalent"] for m in ("EXACT","UNFAMILIAR")))
    verdict="JOINT" if all(positive) and all(calibrated) else "SCORE_ONLY" if all(positive) else "OPEN"
    return dict(outcome=prefix+verdict,views=views,source_policy_counts=policy)


def qualify():
    alphabet=tuple("abcd")
    dfa=control.toy_dfa(["aa","aba","abc","caba","aabc","cbbc","bbaa","abb","ccba"],list("abc"))
    lines=[list(half.span("one",["aabc","cbbc","bbaa","aabc"])),
           list(half.span("two",["caba","aabc","bbaa","ccba"]))]
    for orientation in ORIENTATIONS:
        for audit in (False,True):
            space=Surface(dfa,alphabet,orientation,audit,True)
            for k in (1,2,3):
                for known in ("a","ab","b","d"):
                    words=["".join(z) for z in product(alphabet,repeat=k)]
                    expected=Counter(space.key(known,b) for b in words)
                    assert expected==space.inventory(known,k)
            law=OpenHalf(lines,space)
            law.odds=(2*SCALE,3*SCALE)
            def probabilities(r,m):
                word="ab" if orientation=="HEAD_FIXED" else "bc"
                known={b for b in law.known[4,word]}
                a=word
                rows,den=law.law(4,r,a)
                power,stock,*_=law.profile(4,r,a)
                expected={b:Fraction((power*stock[b]+1)*rows[m][space.key(a,b)],den[m])
                          for letters in product(alphabet,repeat=2) for b in ("".join(letters),)}
                assert sum(expected.values())==1
                assert all(expected[b]>0 for b in expected)
                assert sum(q for b,q in expected.items() if b not in known)==law.novelty(4,r,a)[m]
                return expected,a
            for i in range(len(MODELS)):
                p,a=probabilities(1,i)
                q,_=probabilities(0,i)
                assert law.recurrence(4,0,1,a)[i]==sum(p[b]*q[b] for b in p)


def fixture(out):
    return odds.fixture(out)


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
        assert all(v["comparison"]["scores"]["GRAMMAR_OVER_ALPHABET"]["positive"] for panel in result["views"].values() for v in panel.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["complete end-conditioned DFA grammar inventory","positive exact law over unseen fragments",
                "exhaustive novelty and repetition probabilities","full-size invented score and moment phases"]))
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
