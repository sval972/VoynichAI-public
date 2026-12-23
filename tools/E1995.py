"""Compare independent and cohesive opening-sign choices for repeated remainders."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import fsum, isqrt, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1985 as packing
from tools import E1986 as role
from tools import E1994 as integrate

ref, base, page, encode, markers = role.ref, role.base, role.page, role.encode, role.markers
SOURCE, VIEWS, Q = role.SOURCE, role.VIEWS, packing.Q
ALPHABET = ref.hidden.parity.ALPHABET
OUT = "results/E1995"
REG = "data/metadata/E1995_registration.json"
PROTOCOL = "experiments/E1995_REPEATED_REMAINDER_OPENINGS_PROTOCOL.md"
CODE = "tools/E1995.py"
EVENTS = ("INDEPENDENT","SHARED_MIX")
EXPECTED = {"ZL_EVA":99015,"IT_EVA":730204}
PRIOR = 20


class OpeningContext:
    def __init__(self,rows):
        plain,context = defaultdict(Counter),defaultdict(Counter)
        words = {(r.line,r.index):r.word for r in rows}
        for r in rows:
            left = words.get((r.line,r.index-1),"") if r.index else ""
            if len(left)<3 or len(r.word)<2:
                continue
            key = (r.cell[1],len(r.word),len(left))
            opening = r.word[:2]
            plain[key][opening] += 1
            context[key+(left[-2:],)][opening] += 1
        self.plain, self.context = plain, context
        self.norm = {k:v.total() for k,v in plain.items()}
        self.norm.update({k:v.total() for k,v in context.items()})

    def ratio(self,role_id,left,word):
        if len(left)<3:
            return F(1)
        key = role_id,len(word),len(left)
        detail = key + (left[-2:],)
        if detail not in self.norm:
            return F(1)
        opening = word[:2]
        fitted = (self.plain[key][opening] + F(PRIOR,len(ALPHABET)**2))/(self.norm[key]+PRIOR)
        return (self.context[detail][opening] + PRIOR*fitted)/((self.norm[detail]+PRIOR)*fitted)


def eligible(target,fit,tails):
    pools = defaultdict(dict)
    blocked = Counter()
    for x in sorted(target,key=lambda s:(s.line,s.index)):
        t = x.word[1:]
        if not t:
            blocked["one_sign"] += 1
        elif x.word not in fit.familiar:
            blocked["unfamiliar"] += 1
        elif len(tails[t])<2:
            blocked["single_familiar_opening"] += 1
        elif x.line in pools[t]:
            blocked["later_same_line"] += 1
        else:
            pools[t][x.line] = x
    kept = {}
    for t,rows in sorted(pools.items()):
        if len({x.cell[1] for x in rows.values()})>=2:
            kept[t] = list(rows.values())
        else:
            blocked["single_role_or_line"] += len(rows)
    assert sum(len(x) for x in kept.values())+blocked.total()==len(target)
    return kept,dict(blocked)


def opening_law(familiar, heads, tail, role_id, previous, context, audit):
    raw = {h:familiar[h+tail]*context.ratio(role_id,previous,h+tail) for h in heads}
    n = sum(raw.values())
    p = {h:v/n for h,v in raw.items()}
    units = packing.integer_law(p,audit)
    zero = [h for h,q in units.items() if not q]
    if zero:
        largest = min(units,key=lambda h:(-units[h],h))
        units[largest] -= len(zero)
        units.update(dict.fromkeys(zero,1))
    assert min(units.values())>0 and sum(units.values())==Q
    assert all(abs(F(n,Q)-p[h])<=F(len(heads),Q) for h,n in units.items())
    return [units[h] for h in heads]


def family_models(rows, observed):
    common = [min(x) for x in zip(*rows,strict=True)]
    n = sum(common)
    independent = prod(F(row[a],Q) for row,a in zip(rows,observed,strict=True))
    event = F(common[observed[0]],Q) if len(set(observed))==1 else F(0)
    if n<Q:
        event += F(Q-n,Q)*prod(F(row[a]-common[a],Q-n) for row,a in zip(rows,observed,strict=True))
    assert 0 <= event <= 1 and 0 <= independent <= 1
    return independent,event,common,n


def bound_units(v,audit):
    if audit:
        q,r = divmod(v.numerator*Q,v.denominator)
        return q,q+bool(r)
    return ref.outward_unit(v)


def equality_rates(left,right,common,n):
    bare = F(sum(x*y for x,y in zip(left,right,strict=True)),Q**2)
    block = F(n,Q)
    if n<Q:
        block += F(sum((x-c)*(y-c) for x,y,c in zip(left,right,common,strict=True)),Q*(Q-n))
    return (bare, (bare+block)/2)


def score_part(target,donors,fit,tails,context,audit):
    kept,blocked = eligible(target,fit,tails)
    roles = {r.cell[1] for rows in kept.values() for r in rows}
    profiles = ref.local_profiles([r for r in donors if r.word in fit.familiar],fit,roles,audit) if roles else {}
    source = {(r.line,r.index):r.word for r in target}
    counts = Counter(r.line for r in target if r.word in fit.familiar)
    original = (counts.total()**2-sum(n*n for n in counts.values()))//2
    out = []
    for tail,seq in kept.items():
        heads = sorted(tails[tail])
        row_heads = [heads.index(r.word[0]) for r in seq]
        row_roles = [r.cell[1] for r in seq]
        left = [source[r.line,r.index-1] if r.index else "" for r in seq]
        law = [opening_law(profiles[r],heads,tail,r,w,context,audit) for r,w in zip(row_roles,left,strict=True)]
        _,_,mins,common_mass = family_models(law,row_heads)
        hits = pairs = 0
        expect = [[0,0],[0,0]]
        for i,j in combinations(range(len(seq)),2):
            assert seq[i].line != seq[j].line
            if row_roles[i]==row_roles[j]:
                continue
            pairs += 1
            hits += row_heads[i]==row_heads[j]
            for k,v in enumerate(equality_rates(law[i],law[j],mins,common_mass)):
                a,b = bound_units(v,audit)
                expect[k][0] += a
                expect[k][1] += b
        stamp = sha256(encode([tail,[[r.line,r.index] for r in seq]])).hexdigest()
        out.append(dict(id_sha256=stamp,hypotheses=len(heads),roles=row_roles,opening=row_heads,
                        predecessor_available=[len(w)>=3 for w in left],units=law,
                        common_mass=common_mass,paired=pairs,hits=hits,expected=expect))
    assert all(t["paired"]>0 for t in out)
    return dict(rows=out,blocked=blocked,total=len(target),familiar_pairs=original)


def page_result(rows,fit,tails,context,audit):
    frame = ref.parity.divide(rows,audit)
    if not frame:
        return dict(status="INSUFFICIENT_PARITY_LINES")
    return dict(status="SCORED",parts=[
        score_part(target,frame[1-i],fit,tails,context,audit) for i,target in enumerate(frame)])


def aggregate(ledger,audit):
    out = {}
    for g,book in ledger.items():
        shards = []
        for i in range(2):
            parts = [p["parts"][i] for p in book.values() if p.get("parts")]
            rows = [x for p in parts for x in p["rows"]]
            ll,ratios = [],[]
            for x in rows:
                p0,p1,_,m = family_models(x["units"],x["opening"])
                assert m==x["common_mass"] and p0>0
                ll.append(integrate.log_prob(p0))
                ratios.append(p1/p0)
            shards.append(dict(
                signs=sum(len(x["opening"]) for x in rows), families=len(rows),
                score=round(integrate.integrated_log_ratio(ratios,audit),12),
                independent_bits=round(fsum(ll),12),
                opportunities=sum(x["paired"] for x in rows),
                original=sum(x["familiar_pairs"] for x in parts),
                hits=sum(x["hits"] for x in rows),
                expected=[[sum(x["expected"][k][j] for x in rows) for j in (0,1)] for k in range(2)]))
        out[g] = shards
    return out


def describe(groups,seed,audit):
    valid = {g:rows for g,rows in groups.items() if any(x["signs"] for x in rows)}
    flat = [x for rows in valid.values() for x in rows]
    support = dict(groups=len(valid), signs=sum(x["signs"] for x in flat),
                   paired=sum(x["opportunities"] for x in flat),
                   pair_groups=sum(any(x["opportunities"] for x in rows) for rows in valid.values()),
                   original=sum(x["original"] for rows in groups.values() for x in rows),
                   families=sum(x["families"] for x in flat))
    support["passes"] = (support["groups"]>=25 and support["signs"]>=200 and support["paired"]>=100
                         and support["pair_groups"]>=20 and support["original"]>=5000)
    if not support["passes"]:
        return dict(support=support)
    bits, rates = {}, [dict() for _ in EVENTS]
    for g,rows in valid.items():
        bits[g] = fsum(x["score"] for x in rows)/sum(x["signs"] for x in rows)
        paired = sum(x["opportunities"] for x in rows)
        scale = F(1000,paired*Q)
        hits = sum(x["hits"] for x in rows)*Q
        for k in range(2):
            rates[k][g] = [scale*(hits-sum(x["expected"][k][j] for x in rows)) for j in (1,0)]
    score = role.inference.interval(bits,seed,audit,.02)
    score.pop("passes")
    return dict(support=support,score=score,rates={
        label:role.statistic(by,seed+i,audit,5) for i,(label,by) in enumerate(zip(EVENTS,rates,strict=True),1)})


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,v in enumerate(VIEWS):
        groups = defaultdict(lambda:defaultdict(list))
        fold_of = {}
        for locus,r in sorted(entries[v].items()):
            g,f = r["group"],r["fold"]
            assert fold_of.setdefault(g,f)==f
            groups[g][r["page"]].extend(ref.half.span(locus,r["tokens"]))
        ledger = {}
        for f in sorted(set(fold_of.values())):
            train = [x for g,book in groups.items() if fold_of[g]!=f for seq in book.values() for x in seq]
            fit = ref.hidden.WidthFit(train)
            tails = defaultdict(set)
            for w in fit.familiar:
                if len(w)>1:
                    tails[w[1:]].add(w[0])
            context = OpeningContext(train)
            for g,book in sorted(groups.items()):
                if fold_of[g]!=f:
                    continue
                ledger[g] = {p:page_result(rows,fit,tails,context,audit) for p,rows in book.items()}
                budget()
                checkpoint(dict(view=v,group=g,stage="REPEATED_REMAINDER_FIRST_SIGNS",pages=len(book)))
        by_group = aggregate(ledger,audit)
        summary = describe(by_group,1995000+100*i,audit)
        if not owned:
            assert summary["support"]["original"]==EXPECTED[v]
        views[v] = dict(ledger=ledger,by_group=by_group) | summary
    if not owned:
        assert sum(len(book) for v in views.values() for book in v["ledger"].values())==183
        assert sum(len(p.get("parts",())) for v in views.values() for book in v["ledger"].values()
                   for p in book.values())==252
    result = dict(views=views, source_policy_counts=policy, protected_access=False, quanta=Q)
    if not all(x["support"]["passes"] for x in views.values()):
        return result | dict(outcome="UNASSESSABLE")
    outcome = "OPEN"
    for flag,name in (("positive","SHARED_SCORES"),("negative","INDEPENDENT_SCORES")):
        if all(x["score"][flag] for x in views.values()):
            outcome = name
    return result | dict(outcome=outcome,rates_adequate={
        label:all(x["rates"][label]["equivalent"] for x in views.values()) for label in EVENTS})


def qualify():
    units = [[Q//4,Q//4,Q//2],[Q//8,Q//2,3*Q//8],[Q//2,Q//4,Q//4]]
    masks = list(product(range(3),repeat=3))
    known = {m:family_models(units,m) for m in masks}
    for j in (0,1):
        assert sum(x[j] for x in known.values())==1
        for i,row in enumerate(units):
            for a,n in enumerate(row):
                assert sum(p[j] for m,p in known.items() if m[i]==a)==F(n,Q)
    common,n = known[masks[0]][2:]
    assert sum(p[1] for m,p in known.items() if len(set(m))==1)==F(n,Q)
    for i,j in combinations(range(len(units)),2):
        r0,r1 = equality_rates(units[i],units[j],common,n)
        assert r0==sum(p[0] for m,p in known.items() if m[i]==m[j])
        assert 2*r1-r0==sum(p[1] for m,p in known.items() if m[i]==m[j])
    assert family_models([[Q,0],[0,Q]],(0,1))[:2]==(1,1)
    assert family_models([[Q,0],[Q,0]],(0,0))[:2]==(1,1)
    assert family_models([[Q,0],[Q,0]],(0,1))[:2]==(0,0)

    independent,shared = [],[]
    for a,b in product(known.values(),repeat=2):
        weight = a[0]*b[0]
        ratio = integrate.exact_integral([a[1]/a[0],b[1]/b[0]])
        ll = integrate.log_prob(ratio)
        independent.append(float(weight)*ll)
        shared.append(float(weight*ratio)*ll)
    assert fsum(independent)<0<fsum(shared)

    words = list(ref.half.span("owned1",["aayy","aaaa","oody"]))
    words.extend(ref.half.span("owned2",["aooo","daaa","oody"]))
    ctx = OpeningContext(words)
    assert ctx.ratio(1,"aayy","aaaa")>ctx.ratio(1,"aayy","daaa")
    assert ctx.ratio(1,"aoyy","aaaa")==ctx.ratio(1,"aayy","aaaa")
    assert ctx.ratio(1,"yy","aaaa")==1
    near_zero = {h:prob for h,prob in (("aaaa",F(1,1)-F(1,10**50)),("daaa",F(1,10**50)))}
    positive = opening_law(near_zero,["a","d"],"aaa",1,"",ctx,True)
    assert positive==[Q-1,1]

    primes = [n for n in range(1009,15001) if all(n%d for d in range(2,isqrt(n)+1))]
    values = [F(1,p) for p in primes]
    mass = sum(values,F(0))
    assert mass.denominator.bit_length()>16000
    for audit in (False,True):
        terms = [bound_units(p,audit) for p in values]
        lo,hi = [sum(x[i] for x in terms) for i in (0,1)]
        assert F(lo,Q)<=mass<=F(hi,Q) and hi-lo<=len(primes)
        assert len(encode([lo,hi]))<128


def fixture():
    code = {g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(ALPHABET)}
    for row,split,folds in ref.hidden.fixture():
        i = int(row["locus_id"].rsplit(".",1)[1])
        n = len(row["tokens"])
        tails = [("aao","aay","ody")[i%3]]
        tails += [("aay","aao","ody","ayy")[(i+j)%4] for j in range(n-2)]
        tails += [("aay","aao","ody")[(i+1)%3]]
        words = [("a","o","d")[(j+2*i)%3]+t for j,t in enumerate(tails)]
        units = [["A"+code[c] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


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
        assert result["outcome"] != "UNASSESSABLE"
        assert all(x["support"]["passes"] for x in result["views"].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json', dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out+'/qualification.json', dict(status='PASS', source_payload_reads=0, complete=receipt,
        checks=['normalized categorical and common-sign laws at fixed margins',
                'known independent and shared score separation', 'predecessor ending is invariant to withheld heads',
                'heterogeneous fraction stress and two complete supported invented phases']))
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
