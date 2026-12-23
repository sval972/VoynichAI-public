"""Compare independent and shared leading-q masks at fixed repeated bases."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import comb, fsum, log, log1p, log2, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1986 as role

ref, base, page, encode, markers = role.ref, role.base, role.page, role.encode, role.markers
SOURCE, VIEWS = role.SOURCE, role.VIEWS
OUT = "results/E1994"
REG = "data/metadata/E1994_registration.json"
PROTOCOL = "experiments/E1994_SHARED_LEADING_Q_MASKS_PROTOCOL.md"
CODE = "tools/E1994.py"


NEG_INF = float("-inf")


def log_sum(a, b):
    hi, lo = max(a, b), min(a, b)
    return hi if hi == NEG_INF else hi + log1p(2**(lo-hi))/log(2)


def log_prob(p):
    return log2(p.numerator) - log2(p.denominator) if p else NEG_INF


def integrated_log_ratio(ratios, audit):
    if not ratios or all(r==1 for r in ratios):
        return 0.0
    terms = [0.0]
    for n,r in enumerate(ratios,1):
        z = log_prob(r)
        grown = [NEG_INF]*(n+1)
        for k,l in enumerate(terms):
            if audit:
                grown[k] = log_sum(grown[k],l)
                grown[k+1] = log_sum(grown[k+1],l+z)
            else:
                grown[k] = log_sum(grown[k],l+log2((n-k)/n))
                grown[k+1] = log_sum(grown[k+1],l+z+log2((k+1)/n))
        terms = grown
    n = len(ratios)
    if audit:
        terms = [t-log2(comb(n,k)) for k,t in enumerate(terms)]
    total = NEG_INF
    for t in terms:
        total = log_sum(total,t)
    return total-log2(n+1)


def mask_terms(probs, bits):
    independent = prod(p if bit else 1-p for p,bit in zip(probs,bits,strict=True))
    ceilings = [p for p,bit in zip(probs,bits,strict=True) if bit]
    floors = [p for p,bit in zip(probs,bits,strict=True) if not bit]
    shared = max(F(0), min(ceilings,default=F(1)) - max(floors,default=F(0)))
    assert 0 < independent <= 1 and 0 <= shared <= 1
    return independent, shared


def base_key(word):
    if word=="q" or word.startswith("qq"):
        return None
    return word[1:] if word.startswith("q") else word


def allow_families(rows, known):
    pools = defaultdict(dict)
    blocked = Counter()
    for x in sorted(rows,key=lambda s:(s.line,s.index)):
        key = base_key(x.word)
        if key is None:
            blocked["degenerate_q"] += 1
        elif key not in known or "q"+key not in known:
            blocked["not_both_familiar"] += 1
        elif x.line in pools[key]:
            blocked["later_same_line"] += 1
        else:
            pools[key][x.line] = x
    choices = {}
    for key,lines in sorted(pools.items()):
        roles = {x.cell[1] for x in lines.values()}
        if len(roles)>1:
            choices[key] = list(lines.values())
        else:
            blocked["single_role_or_line"] += len(lines)
    assert sum(len(g) for g in choices.values())+blocked.total()==len(rows)
    return choices, dict(blocked)


def mark_probability(q, key, y):
    a,b = q[key],q["q"+key]
    if y:
        b *= 2
    assert a>0 and b>0
    return b/(a+b)


def score_part(target, donors, fit, audit):
    source = {(x.line,x.index):x.word for x in target}
    families, blocked = allow_families(target, fit.familiar)
    needed = {x.cell[1] for cohort in families.values() for x in cohort}
    profiles = ref.local_profiles([x for x in donors if x.word in fit.familiar],fit,needed,audit) if needed else {}
    rows = []
    for key,seq in families.items():
        r = [x.cell[1] for x in seq]
        prior_y = [None if not x.index else source[x.line,x.index-1].endswith("y") for x in seq]
        p = [mark_probability(profiles[role],key,y) for role,y in zip(r,prior_y,strict=True)]
        marks = [int(x.word=="q"+key) for x in seq]
        baseline,shared = mask_terms(p,marks)
        observed = capacity = F(0)
        pairs = 0
        for i,j in combinations(range(len(seq)),2):
            assert seq[i].line != seq[j].line
            if r[i]==r[j]:
                continue
            observed += (marks[i]-p[i])*(marks[j]-p[j])
            capacity += min(p[i],p[j])-p[i]*p[j]
            pairs += 1
        assert pairs > 0 and capacity > 0
        stamp = sha256(encode([key,[[x.line,x.index] for x in seq]])).hexdigest()
        rows.append(dict(id_sha256=stamp, roles=r, previous_y=prior_y, marks=marks,
                         probabilities=[str(v) for v in p], baseline=str(baseline), shared=str(shared),
                         pairs=pairs, observed=str(observed), shared_maximum=str(capacity)))
    return dict(eligible_slots=sum(len(r["marks"]) for r in rows), blocked=blocked,
                rows=rows, total=len(target))



def partition_page(rows, fit, audit):
    frame = ref.parity.divide(rows, audit)
    stamp = sha256(encode([[x.line,x.index,x.cell] for x in rows])).hexdigest()
    info = dict(original_slots=len(rows), geometry_sha256=stamp)
    if not frame:
        return info | dict(status="INSUFFICIENT_PARITY_LINES")
    return info | dict(status="SCORED", parts=[
        score_part(target,frame[1-i],fit,audit) for i,target in enumerate(frame)])


def group_score(pages, audit):
    parity = [[],[]]
    for q in pages.values():
        for i,p in enumerate(q.get("parts",())):
            parity[i].extend(p["rows"])
    scores = []
    for rows in parity:
        independent = [F(r["baseline"]) for r in rows]
        ratios = [F(r["shared"])/p for r,p in zip(rows,independent,strict=True)]
        ll = fsum(log_prob(p) for p in independent)
        gain = integrated_log_ratio(ratios,audit)
        scores.append(dict(marked=sum(sum(r["marks"]) for r in rows),
                           slots=sum(len(r["marks"]) for r in rows), families=len(rows),
                           independent_bits=round(ll,12), gain_bits=round(gain,12),
                           pairs=sum(r["pairs"] for r in rows),
                           observed=str(sum((F(r["observed"]) for r in rows),F(0))),
                           shared_maximum=str(sum((F(r["shared_maximum"]) for r in rows),F(0)))))
    return scores


def infer(scores, seed, audit):
    eligible = {g:shards for g,shards in scores.items() if any(s["slots"] for s in shards)}
    detailed = [s for a in eligible.values() for s in a]
    support = dict(groups=len(eligible), slots=sum(s["slots"] for s in detailed),
                   families=sum(s["families"] for s in detailed), pairs=sum(s["pairs"] for s in detailed),
                   marked=sum(s["marked"] for s in detailed))
    support["passes"] = support["groups"]>=20 and support["slots"]>=200
    info = dict(support=support)
    if not support["passes"]:
        return info
    bits, independent, shared, capacity = {}, {}, {}, {}
    for g,rows in eligible.items():
        n = sum(r["slots"] for r in rows)
        d = sum(r["pairs"] for r in rows)
        bits[g] = fsum(r["gain_bits"] for r in rows) / n
        empirical = sum(F(r["observed"]) for r in rows)/d
        upper = sum(F(r["shared_maximum"]) for r in rows)/d
        independent[g] = [empirical,empirical]
        shared[g] = [empirical-upper/2,empirical-upper/2]
        capacity[g] = [empirical-upper,empirical-upper]
    score = role.inference.interval(bits,seed,audit,.02)
    score.pop("passes")
    stats = {k:role.statistic(vals,seed+i,audit,F(1,50)) for i,(k,vals) in
             enumerate((("INDEPENDENT",independent),("SHARED_MIX",shared),("MAX_SHARED",capacity)),1)}
    return info | dict(score=score,covariance=stats)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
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
            fit = ref.hidden.WidthFit([x for g,book in groups.items() if fold_of[g]!=f
                                       for seq in book.values() for x in seq])
            for g,book in sorted(groups.items()):
                if fold_of[g]!=f:
                    continue
                ledger[g] = {p:partition_page(rows,fit,audit) for p,rows in book.items()}
                budget()
                checkpoint(dict(view=v,group=g,stage="LEADING_Q_MASKS",pages=len(book)))
        scores = {g:group_score(pages,audit) for g,pages in ledger.items()}
        views[v] = dict(ledger=ledger,scores=scores) | infer(scores,1994000+100*i,audit)
    if not owned:
        assert sum(len(book) for v in views.values() for book in v["ledger"].values())==183
        assert sum(len(p.get("parts",())) for v in views.values() for book in v["ledger"].values()
                   for p in book.values()) == 252
    result = dict(views=views,protected_access=False,source_policy_counts=policy)
    if not all(v["support"]["passes"] for v in views.values()):
        return result | dict(outcome="UNASSESSABLE")
    outcome = "OPEN"
    for flag,name in (("positive","SHARED_SCORES"),("negative","INDEPENDENT_SCORES")):
        if all(v["score"][flag] for v in views.values()):
            outcome = name
    return result | dict(outcome=outcome)



def exact_integral(ratios):
    degree = len(ratios)
    out = F(0)
    for k in range(degree+1):
        out += sum((prod(x) for x in combinations(ratios,k)), F(0))/((degree+1)*comb(degree,k))
    return out


def qualify():
    for r,s in (((F(2),F(2)),F(7,3)),((F(0),F(0)),F(1,3)),((F(2),F(0)),F(2,3)),((),F(1))):
        assert exact_integral(r)==s
        for audit in (False,True):
            assert abs(integrated_log_ratio(r,audit)-log_prob(s))<1e-12
    p = [F(1,4),F(1,2),F(3,4)]
    possibilities = [mask_terms(p,b) for b in product((0,1),repeat=len(p))]
    assert sum(a for a,b in possibilities)==sum(b for a,b in possibilities)==1
    assert sum(a*b*exact_integral([c/a,d/b])
               for (a,c),(b,d) in product(possibilities,repeat=2))==1
    labels = list(product((0,1),repeat=len(p)))
    for i,v in enumerate(p):
        assert sum(s for t,(_,s) in zip(labels,possibilities,strict=True) if t[i])==v
    outcomes = [mask_terms((F(1,2),F(1,2)),bits) for bits in product((0,1),repeat=2)]
    expected_independent, expected_shared = [], []
    for (a,c),(b,d) in product(outcomes,repeat=2):
        ratio = exact_integral([c/a,d/b])
        expected_independent.append(float(a*b)*log_prob(ratio))
        expected_shared.append(float(a*b*ratio)*log_prob(ratio))
    assert fsum(expected_independent)<0<fsum(expected_shared)
    assert mask_terms(p,(1,0,0))[1] == 0
    assert mask_terms(p,(0,0,1))[1] == F(1,4)
    model = {"aaay": F(1,5), "qaaay":F(1,10)}
    assert mark_probability(model,"aaay",True)==F(1,2)
    assert mark_probability(model,"aaay",None)==F(1,3)
    assert base_key("q") is None and base_key("qqx") is None
    assert base_key("qaaay")==base_key("aaay")=="aaay"

    rows = list(ref.half.span("owned1",["qaaay","aaay","aoyo","q"]))
    rows.extend(ref.half.span("owned2",["aoyo","aaay","aoyo"]))
    x,fail = allow_families(rows,{"aaay","qaaay"})
    assert [t.index for t in x["aaay"]] == [0,1]
    assert fail == dict(later_same_line=1,not_both_familiar=3,degenerate_q=1)
    toggled = list(ref.half.span("owned1",["aaay","qaaay","aoyo","q"])) + rows[4:]
    y,other = allow_families(toggled,{"aaay","qaaay"})
    assert [(t.line,t.index) for t in x["aaay"]]==[(t.line,t.index) for t in y["aaay"]] and fail==other


def fixture():
    code = {g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(ref.hidden.parity.ALPHABET)}
    for row,split,folds in ref.hidden.fixture():
        i = int(row["locus_id"].rsplit(".",1)[1])
        n = len(row["tokens"])
        words = [("aoo","aaaa","aaay")[i%3]]
        words += [("aaay","aaaa","aoo","oody")[(i+j)%4] for j in range(n-2)]
        words += [("aaay","aaaa","aoo")[(i+1)%3]]
        words = ["q"+w if (i+j)%5 in (1,2) else w for j,w in enumerate(words)]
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
        checks=['exact exhaustive mask and group normalization', 'integrated score reference arithmetic',
                'fixed previous-y effect and selection invariance', 'complete supported invented phases']))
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
