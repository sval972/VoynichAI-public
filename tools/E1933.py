"""Frozen prediction of same-page word equality from matched fragment marginals."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations_with_replacement, product
from math import exp2, fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1932 as half

base, page, encode = half.base, half.page, half.encode
markers, partition = half.markers, half.partition
ALPHABET = half.half.transitions.ALPHABET
SOURCE = half.SOURCE
OUT = "results/E1933"
REG = "data/metadata/E1933_registration.json"
PROTOCOL = "experiments/E1933_PAGE_HALF_SHARING_PROTOCOL.md"
CODE = "tools/E1933.py"
MODELS = ("LINE", "PAGE_ROLE", "PAGE_COMMON", "CEILING")
PANELS = ("ALL", "SAME_ROLE", "CROSS_ROLE")
ROLES = (0, 1, 2)
STRENGTH = 20
RATES_MARGIN = 1
BITS_MARGIN = .005


def product_moment(n, m, overlap, audit):
    if audit:
        return sum(overlap, Fraction()) + n*m
    return fsum(overlap) + n*m


class FragmentLaw:
    def __init__(self, rows, size, audit):
        self.size = size
        self.audit = audit
        self.stocks = defaultdict(Counter)
        self.pool = defaultdict(Counter)
        for x in rows:
            width, role, bridge = x.cell
            for side, part in enumerate((x.head, x.tail)):
                key = width, bridge, side
                self.stocks[key,role][part] += 1
                self.pool[key][part] += 1

    def scalar(self, n, m):
        if self.audit:
            return Fraction(n, m)
        return n/m

    @cache
    def half_moments(self, width, bridge, side):
        key = width, bridge, side
        length = width//2 if side == 0 else width-width//2
        space = self.size**max(length-1, 0)
        pool = self.pool.get(key, {})
        rows = [self.stocks.get((key,r), pool) for r in ROLES]
        types = sorted(set().union(*rows))
        assert len(types) <= space
        unseen = space-len(types)
        freq = [{t:self.scalar(space*count.get(t,0)+1, space*(sum(count.values())+1))
                 for t in types} for count in rows]
        rest = [self.scalar(1, space*(sum(count.values())+1)) for count in rows]
        add = sum if self.audit else fsum
        for observed,other in zip(freq,rest,strict=True):
            assert abs(add(observed.values())+unseen*other-1)<1e-12
        common = [min(p[t] for p in freq) for t in types]
        outside = min(rest)
        u = add(common)+unseen*outside
        common_squared = add(z*z for z in common)+unseen*outside*outside
        upper = u*u-common_squared
        assert upper >= -1e-14 and u > 0
        effects = {}
        for a,b in combinations_with_replacement(ROLES,2):
            if self.audit:
                h = sum((freq[a][t]*freq[b][t] for t in types), Fraction())+unseen*rest[a]*rest[b]
            else:
                h = product_moment(rest[a], unseen*rest[b],
                                   (freq[a][t]*freq[b][t] for t in types), False)
            role_gain = (1-h)/(STRENGTH+1) if a == b else 0
            effects[a,b] = (h, h+role_gain, h+upper/(STRENGTH+1), h+upper)
        return effects

    @cache
    def word_moments(self, width, bridge, a, b):
        if width <= 2:
            return (1,)*len(MODELS)
        x, y = (self.half_moments(width,bridge,s)[a,b] for s in (0,1))
        values = tuple(j*k for j,k in zip(x,y,strict=True))
        assert all(0 < p <= 1+1e-14 for p in values)
        assert values[3]+1e-14>=values[2]>=values[0]-1e-14
        return values


def collect(by_line, matches, audit):
    table = Counter()
    if audit:
        def accumulate(output, sign, counts):
            by_context = defaultdict(dict)
            for (ctx,r),n in counts.items():
                by_context[ctx][r] = n
            for ctx,rs in by_context.items():
                for a,b in combinations_with_replacement(sorted(rs),2):
                    output[ctx,a,b] += sign*(half.choose(rs[a]) if a == b else rs[a]*rs[b])
        all_rows = Counter()
        for row in by_line.values():
            accumulate(table,-1,row)
            all_rows.update(row)
        accumulate(table,1,all_rows)
    else:
        chain = defaultdict(Counter)
        for row in by_line.values():
            for (ctx,r),n in row.items():
                for old_role,k in chain[ctx].items():
                    a,b = sorted((r,old_role))
                    table[ctx,a,b] += n*k
            for (ctx,r),n in row.items():
                chain[ctx][r] += n
    assert all(v>=0 for v in table.values())
    if matches:
        result = Counter()
        for (word,a,b),n in table.items():
            head,tail = half.half.split(word)
            result[(len(word),head[-1:]+tail[0]),a,b] += n
        table = result
    return +table


def frame(rows, audit):
    geometry, words = defaultdict(Counter), defaultdict(Counter)
    by_role = defaultdict(Counter)
    for x in rows:
        w,r,m = x.cell
        geometry[x.line][(w,m),r] += 1
        words[x.line][x.word,r] += 1
        by_role[x.line][r] += 1
    n_geom = collect(geometry,False,audit)
    n_match = collect(words,True,audit)
    assert all(n<=n_geom[k] for k,n in n_match.items())
    totals = collect({line:Counter({(0,k):v for k,v in z.items()})
                      for line,z in by_role.items()},False,audit)
    all_pairs = sum(totals.values())
    same = sum(n for (_,a,b),n in totals.items() if a==b)
    widths = (all_pairs,same,all_pairs-same)
    assert sum(n_geom.values())<=all_pairs
    return n_geom,n_match,widths


def effects(d,seed,audit,margin):
    v = partition.effects.effect(d,seed,audit)[0]
    vals = (v["mean"],*v["deletion"],*v["range"])
    return v | dict(
        positive=min(v["mean"],v["deletion"][0])>margin and v["range"][0]>0,
        equivalent=max(map(abs,vals))<margin)


def equality_score(matches,n,p):
    assert 0 <= matches <= n
    if p == 1:
        assert matches == n
        return 0.
    assert 0 < p < 1
    return matches*log2(p)+(n-matches)*log2(1-p)


def group_stats(book, fit, audit, budget):
    geom, found, totals = Counter(),Counter(),[0,0,0]
    for n, k, pop in book:
        geom.update(n)
        found.update(k)
        totals = [a+b for a,b in zip(totals,pop,strict=True)]
    values = [{"expected":{key:[] for key in MODELS},
               "score":{key:[] for key in MODELS[:-1]},
               "valid":0,"matches":0} for _ in PANELS]
    for (ctx,a,b),n in sorted(geom.items()):
        budget()
        q = found[(ctx,a,b)]
        probs = fit.word_moments(*ctx,a,b)
        for i in (0, 1 if a==b else 2):
            row = values[i]
            row["valid"] += n
            row["matches"] += q
            for key,p in zip(MODELS,probs,strict=True):
                row["expected"][key].append(float(n*p))
                if key!="CEILING":
                    row["score"][key].append(equality_score(q,n,p))
    return {name:dict(n=total,n_compatible=r["valid"],observed=r["matches"],
                score={m:fsum(z) for m,z in r["score"].items()},
                expected={m:fsum(z) for m,z in r["expected"].items()})
            for name,total,r in zip(PANELS,totals,values,strict=True)}


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views, geometries = {}, {}
    for view, src in entries.items():
        by_group = defaultdict(lambda:defaultdict(list))
        fold_of = {}
        for l,r in sorted(src.items()):
            g = r["group"]
            assert g not in fold_of or fold_of[g] == r["fold"]
            assert all(set(w)<=set(ALPHABET) for w in r["tokens"])
            fold_of[g] = r["fold"]
            by_group[g][r["page"]].extend(half.span(l,r["tokens"]))
        pages = {g:{p:frame(rows,audit) for p,rows in book.items()} for g,book in by_group.items()}
        support = {r:Counter() for r in PANELS[1:]}
        for g,book in pages.items():
            for n, _, _ in book.values():
                for ((w,_),a,b),count in n.items():
                    if w > 2:
                        role = "SAME_ROLE" if a==b else "CROSS_ROLE"
                        support[role][g] += count
        gate = {role:dict(variable_pairs=z.total(),groups=len(z),passes=z.total()>=200 and len(z)>=25)
                for role,z in support.items()}
        views[view] = dict(support=gate,lines=len(src),groups=len(by_group))
        geometries[view] = (by_group, pages, fold_of)
        checkpoint(dict(view=view,stage="FRAGMENT_SUPPORT",support=gate))
    tag = "PAGE_HALF_SHARING_"
    if not all(s["passes"] for v in views.values() for s in v["support"].values()):
        return dict(outcome=tag+"UNASSESSABLE",views=views,source_policy_counts=policy)
    flags = []
    for vi,(view,(by_group,pages,fold_of)) in enumerate(geometries.items()):
        ledgers = {}
        for fold in sorted(set(fold_of.values())):
            fit_groups = [g for g in by_group if fold_of[g]!=fold]
            held = [g for g in by_group if fold_of[g]==fold]
            rows = (x for g in fit_groups for b in by_group[g].values() for x in b)
            fit = FragmentLaw(rows,len(ALPHABET),audit)
            for g in held:
                budget()
                ledgers[g] = group_stats(pages[g].values(),fit,audit,budget)
                ledgers[g]["by_page"] = {p:[q.total(),totals[0]] for p,(_,q,totals) in pages[g].items()}
            checkpoint(dict(view=view,stage="HELD_FRAGMENT_PREDICTION",fold=fold,fit=len(fit_groups),held=len(held)))
            # The methods cache bound model instances, so release one fold at a time.
            fit.half_moments.cache_clear()
            fit.word_moments.cache_clear()
        contrasts, rates = {}, {}
        for i,(role,first,second) in enumerate((
                ("SAME_ROLE","PAGE_ROLE","LINE"), ("CROSS_ROLE","PAGE_COMMON","PAGE_ROLE"))):
            data = [z[role] for z in ledgers.values()]
            d = {g:(z[role]["score"][first]-z[role]["score"][second])/z[role]["n_compatible"]
                 for g,z in ledgers.items() if z[role]["n_compatible"]}
            contrasts[role] = effects(d,1933000+100*vi+i,audit,BITS_MARGIN)
            flags.append(contrasts[role]["positive"])
        for i,name in enumerate(PANELS):
            scope = {g:z[name] for g,z in ledgers.items() if z[name]["n"]}
            rates[name] = {}
            for j,key in enumerate(MODELS):
                observed = {g:1000*z["observed"]/z["n"] for g,z in scope.items()}
                expected = {g:1000*z["expected"][key]/z["n"] for g,z in scope.items()}
                d = {g:observed[g]-expected[g] for g in scope}
                rates[name][key] = effects(d,1933000+100*vi+10*(i+1)+j,audit,RATES_MARGIN) | dict(
                    observed=fsum(observed.values())/len(scope),expected=fsum(expected.values())/len(scope))
        views[view].update(ledger=ledgers,contrast=contrasts,rates=rates)
    calibrated = [k for k in MODELS[:-1] if all(x["rates"][name][k]["equivalent"]
                  for x in views.values() for name in PANELS)]
    ceiling_short = all(x["rates"]["CROSS_ROLE"]["CEILING"]["positive"] for x in views.values())
    outcome = "SHARED_CALIBRATED" if all(flags) and "PAGE_COMMON" in calibrated else (
        "COMMON_CEILING_SHORT" if ceiling_short else "OPEN")
    return dict(outcome=tag+outcome,views=views,calibrated=calibrated,
                ceiling_short=ceiling_short,source_policy_counts=policy)


def qualify():
    sample = [x for l,words in (("a",["aaabaa","bbabbb","aaabaa","a","ba"]),
          ("b",["aaabaa","aaabaa","bbabbb","a","ba"]),
          ("c",["bbabbb","aaabaa","bbabbb","a","bb"])) for x in half.span(l,words)]
    a,b = [FragmentLaw(sample,2,k) for k in (False,True)]
    for r,s in combinations_with_replacement(ROLES,2):
        x = a.word_moments(6,"ab",r,s)
        y = b.word_moments(6,"ab",r,s)
        assert max(abs(j-k) for j,k in zip(x,y,strict=True)) < 1e-12
        assert (y[1]>y[0]) if r==s else (y[1]==y[0])
        assert y[3]>y[2]>y[0]>0
    assert a.word_moments(1,"a",0,1)==b.word_moments(2,"ba",0,1)==(1,)*4
    f,g = [frame(sample,k) for k in (False,True)]
    assert f==g
    assert f[0].total()<=f[2][0]==75 and f[1].total()==half.observed(sample)[1][0]
    # Finite two-fragment conditional covariance gives exact E[q_r q_s].
    p,q = (Fraction(1,2),Fraction(1,2)), (Fraction(3,4),Fraction(1,4))
    common = [min(j,k) for j,k in zip(p,q,strict=True)]
    u = sum(common)
    all_random = [(v,list(v if i==j else 0 for i in range(2))) for j,v in enumerate(common)]
    direct = sum((v/u)*sum((p[i]-common[i]+(u if i==j else 0))*
                        (q[i]-common[i]+(u if i==j else 0)) for i in range(2))
                 for j,(v,_) in enumerate(all_random))
    dot = sum(v*w for v,w in zip(p,q,strict=True))
    assert direct == dot+u*u-sum(x*x for x in common)
    assert equality_score(1,1,1)==0
    base_p,shared_p = b.word_moments(6,"ab",0,1)[::2]
    assert equality_score(1,2,shared_p)>equality_score(1,2,base_p)


def fixture():
    code = {g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(ALPHABET)}
    for row,split,folds in markers.fixture():
        size = 6
        g = row["folio_group"]
        variant = (int(sha256(g.encode()).hexdigest(),16)%2)
        chosen = ("aaabaa","bbabbb")[variant]
        words = [chosen]*size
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
        if peak>=512*1024**2 or elapsed>=300:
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
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(s['passes'] for v in result['views'].values() for s in v['support'].values())
        assert all(v['contrast']['SAME_ROLE']['positive'] and v['contrast']['CROSS_ROLE']['positive']
                   for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['finite shared moment and marginal identity','both pair accounting paths',
                'structural one and positive calibration','both full-size invented phases']))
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
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
