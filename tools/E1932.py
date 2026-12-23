"""Test finite exchangeability of observed word halves within literal pages."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations, groupby, permutations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1928 as half
from tools import E1912 as previous

base, page, encode = previous.base, previous.page, previous.encode
markers, partition = previous.markers, half.partition
SOURCE = previous.SOURCE
OUT = "results/E1932"
REG = "data/metadata/E1932_registration.json"
PROTOCOL = "experiments/E1932_PAGE_HALF_RECURRENCE_PROTOCOL.md"
CODE = "tools/E1932.py"
MODELS = ("HEAD_FIXED", "TAIL_FIXED")
ENDPOINTS = ("CROSS", "ALL", "WITHIN")
MARGIN = 1.0


def choose(n):
    return n*(n-1)//2


@dataclass(frozen=True)
class Slot:
    line: str
    index: int
    head: str
    tail: str
    cell: tuple

    @property
    def word(self):
        return self.head+self.tail


def span(line, words):
    for i, word in enumerate(words):
        role = 0 if i == 0 else 2 if i == len(words)-1 else 1
        head, tail = half.split(word)
        bridge = head[-1:]+tail[0]
        yield Slot(line, i, head, tail, (len(word), role, bridge))


def stock(rows, key):
    return {cell: Counter(map(key, cs))
            for cell, cs in groupby(sorted(rows, key=lambda s:s.cell), key=lambda s:s.cell)}


def support(rows):
    cells = defaultdict(list)
    for x in rows:
        cells[x.cell].append(x)
    mobile = [cs for cs in cells.values() if
              min(len({x.head for x in cs}), len({x.tail for x in cs})) > 1]
    return (len(mobile), sum(map(len, mobile)),
            sum(len({x.line for x in cs}) > 1 for cs in mobile))


def pair_counts(hist):
    return sum(choose(x) for x in hist.values())


def observed(rows):
    lengths = Counter(x.line for x in rows)
    ans = pair_counts(Counter(x.word for x in rows))
    within = pair_counts(Counter((x.line, x.word) for x in rows))
    n = choose(len(rows))
    n_within = pair_counts(lengths)
    return (n-n_within, n, n_within), (ans-within, ans, within)


def pair_oracle(rows):
    by_line = defaultdict(list)
    for x in rows:
        by_line[x.line].append(x.word)
    opportunities = [0,0,0]
    matches = [0,0,0]
    for words in by_line.values():
        for a, b in combinations(words, 2):
            opportunities[2] += 1
            matches[2] += a == b
    for a, b in combinations(by_line.values(), 2):
        opportunities[0] += len(a)*len(b)
        matches[0] += sum(x == y for x in a for y in b)
    opportunities[1] = opportunities[0]+opportunities[2]
    matches[1] = matches[0]+matches[2]
    return tuple(opportunities), tuple(matches)


def expected(rows, fixed, audit):
    constant = (lambda x:x.head) if fixed == "HEAD_FIXED" else (lambda x:x.tail)
    moving = (lambda x:x.tail) if fixed == "HEAD_FIXED" else (lambda x:x.head)
    bins = defaultdict(list)
    for x in rows:
        bins[constant(x)].append(x)
    stocks = stock(rows, moving)
    totals = {k:v.total() for k,v in stocks.items()}

    @cache
    def probability(a,b):
        x, y = stocks[a], stocks[b]
        n, m = totals[a], totals[b]
        if audit:
            if a == b:
                assert n > 1
                return sum((Fraction(i*(i-1), n*(n-1)) for i in x.values()), Fraction())
            return sum((Fraction(i, n)*Fraction(y[f], m) for f,i in x.items()), Fraction())
        if a == b:
            return Fraction(2*pair_counts(x), n*(n-1))
        return Fraction(sum(i*y[f] for f,i in x.items()), n*m)

    table = [Counter(), Counter()]
    for same in bins.values():
        if audit:
            for x, y in combinations(same, 2):
                table[x.line == y.line][tuple(sorted((x.cell, y.cell)))] += 1
        else:
            def add(lst, counts):
                cells = Counter(x.cell for x in lst)
                for a, n in cells.items():
                    if n > 1:
                        counts[a,a] += choose(n)
                for a, b in combinations(sorted(cells), 2):
                    counts[a,b] += cells[a]*cells[b]
            add(same, table[0])
            ordered = sorted(same, key=lambda s:s.line)
            for _, members in groupby(ordered, key=lambda s:s.line):
                add(members, table[1])
    first, within = (sum((n*probability(*pair) for pair,n in c.items()), Fraction()) for c in table)
    cross = first if audit else first-within
    return cross, cross+within, within


def encode_fraction(x):
    return [x.numerator, x.denominator]


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views, rosters = {}, {}
    for view, src in entries.items():
        groups = defaultdict(lambda:defaultdict(list))
        for l, r in sorted(src.items()):
            groups[r["group"]][r["page"]].extend(span(l, r["tokens"]))
        per_group = {g:{p:support(rows) for p,rows in ps.items()} for g,ps in groups.items()}
        cells, tokens, spanning = [sum(col) for col in zip(
            *(z for pg in per_group.values() for z in pg.values()), strict=True)]
        mobile_groups = sum(any(z[2] > 0 for z in pg.values()) for pg in per_group.values())
        check = dict(cells=cells, tokens=tokens, spanning=spanning, mobile_groups=mobile_groups,
                     passes=tokens>=200 and mobile_groups>=25)
        rosters[view] = groups
        views[view] = dict(support=check, by_page_support=per_group, lines=len(src), groups=len(groups))
        checkpoint(dict(view=view, stage="PAGE_HALF_SUPPORT", **check))
    prefix = "PAGE_HALF_RECURRENCE_"
    if not all(v["support"]["passes"] for v in views.values()):
        return dict(outcome=prefix+"UNASSESSABLE", views=views, source_policy_counts=policy)

    primary = []
    observe = pair_oracle if audit else observed
    for vi, (view, groups) in enumerate(rosters.items()):
        results = {}
        for g, book in groups.items():
            budget()
            totals, collisions = [0]*3, [0]*3
            expectation = {key:[Fraction() for _ in ENDPOINTS] for key in MODELS}
            by_page = {}
            for p, rows in sorted(book.items()):
                budget()
                n, o = observe(rows)
                bounds = {key:expected(rows,key,audit) for key in MODELS}
                assert n[0]+n[2]==n[1] and o[0]+o[2]==o[1]
                assert all(z[0]+z[2]==z[1] for z in bounds.values())
                assert all(0 <= x <= d for z in bounds.values() for x,d in zip(z,n,strict=True))
                for i in range(3):
                    totals[i] += n[i]
                    collisions[i] += o[i]
                    for key in MODELS:
                        expectation[key][i] += bounds[key][i]
                by_page[p] = dict(opportunity=n, observed=o,
                    stocks_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest(),
                    expectation={key:list(map(encode_fraction,z)) for key,z in bounds.items()})
            all_group_rows = [x for rows in book.values() for x in rows]
            e1929_n, e1929_o = observe(all_group_rows)
            stats = dict(opportunities=totals, observed=collisions,
                expectation={key:list(map(encode_fraction,z)) for key,z in expectation.items()},
                groupwide_cross=[e1929_n[0],e1929_o[0]], page=by_page)
            results[g] = stats
            checkpoint(dict(view=view, stage="GROUP_RECURRENCE",group=g,pages=len(book)))
        comparison = {}
        for ei, name in enumerate(ENDPOINTS):
            rates = {}
            for mi, key in enumerate(MODELS):
                pairs = {g:(Fraction(x["observed"][ei], x["opportunities"][ei]),
                            Fraction(*x["expectation"][key][ei])/x["opportunities"][ei])
                         for g,x in results.items() if x["opportunities"][ei]}
                differences = {g:float(1000*(a-b)) for g,(a,b) in pairs.items()}
                seed = 1932000+100*vi+10*ei+mi
                z = partition.effects.effect(differences,seed,audit)[0]
                vals = (z["mean"], *z["deletion"], *z["range"])
                vals_match = dict(positive=min(z["mean"],z["deletion"][0])>MARGIN and z["range"][0]>0,
                                  negative=max(z["mean"],z["deletion"][1])<-MARGIN and z["range"][1]<0,
                                  equivalent=max(map(abs,vals))<MARGIN)
                rates[key] = z | vals_match | dict(
                    observed=float(1000*sum(a for a,_ in pairs.values())/len(pairs)),
                    expected=float(1000*sum(b for _,b in pairs.values())/len(pairs)),groups=len(pairs))
                if name != "WITHIN":
                    primary.append(vals_match)
            comparison[name] = rates
        views[view].update(ledger=results, comparison=comparison)
    decision = "PAIRING_EXCESS" if all(x["positive"] for x in primary) else (
        "EQUIVALENT" if all(x["equivalent"] for x in primary) else "OPEN")
    return dict(outcome=prefix+decision, views=views, source_policy_counts=policy)


def brute(rows,key):
    side = 1 if key=="HEAD_FIXED" else 0
    cells = defaultdict(list)
    for i,x in enumerate(rows):
        cells[x.cell].append(i)
    components = [[(x.head,x.tail) for x in rows]]
    for indices in cells.values():
        seq = [(rows[i].head,rows[i].tail)[side] for i in indices]
        updated = []
        for old,moved in product(components,permutations(seq)):
            new = old.copy()
            for i, half_word in zip(indices,moved,strict=True):
                a,b = new[i]
                new[i] = (a,half_word) if side==1 else (half_word,b)
            updated.append(new)
        components = updated
    z = [
        observed([Slot(x.line,x.index,*parts,x.cell) for x,parts in zip(rows,new,strict=True)])[1]
        for new in components
    ]
    return tuple(Fraction(sum(a),len(a)) for a in zip(*z,strict=True))


def qualify():
    example = [x for line, words in (
        ("1",["aaabaa","aaabaa","bbabbb","z"]),
        ("2",["bbabbb","aaabaa","bbabbb","z"]),
        ("3",["z","aaabaa","bbabbb","aaabaa"]))
        for x in span(line,words)]
    assert observed(example)==pair_oracle(example)
    assert support(example)==(2,8,2)
    for model in MODELS:
        a = expected(example,model,False)
        assert a == expected(example,model,True) == brute(example,model)
        assert all(0<x for x in a)
        assert a[0]+a[2]==a[1]
    all_one = list(span("1",["a","a","b","a"]))
    assert support(all_one)==(0,0,0)
    for model in MODELS:
        assert expected(all_one,model,False)==(0,3,3)
    assert all(x.cell[-1]=="ab" for x in example if len(x.word)>1)


def fixture():
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    css = {g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(
        half.transitions.ALPHABET)}
    for row, split, folds in markers.fixture():
        words = ["aaabaa","bbabbb","aaabaa","bbabbb","aaabaa","bbabbb"]
        assert set("".join(words))<=set(alphabet)
        units = [["A"+css[c] for c in w] for w in words]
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
        assert result['outcome']=='PAGE_HALF_RECURRENCE_PAIRING_EXCESS'
        assert all(v['support']['passes'] for v in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['finite exact permutations with duplicate fragments','singletons immobile',
                'accounted same- and different-cell rates','both full-size invented phases']))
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
