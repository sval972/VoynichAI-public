"""Compare learned whole-half pairing against midpoint signs alone."""

from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, permutations
from math import fsum, gcd, lcm, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1938 as pairing

bridge, half = pairing.bridge, pairing.half
base, page, encode = pairing.base, pairing.page, pairing.encode
markers = pairing.markers
SOURCE = pairing.SOURCE
OUT = "results/E1946"
REG = "data/metadata/E1946_registration.json"
PROTOCOL = "experiments/E1946_LEARNED_HALF_ASSOCIATIONS_PROTOCOL.md"
CODE = "tools/E1946.py"
ORIENTATIONS, VIEWS = pairing.ORIENTATIONS, pairing.VIEWS
MODELS = ("JOIN", "FIXED_DETAIL", "MOVING_DETAIL", "BOTH")
DRAWS, STRENGTH, ALPHABET = pairing.DRAWS, pairing.STRENGTH, pairing.ALPHABET
METRICS = (("EXACT", 1, -1), ("UNFAMILIAR", 20, 1), ("NEAR", 5, -1))


class Associations:
    def __init__(self, training_pages, orientation, audit):
        self.orientation = orientation
        self.audit = audit
        self.labels = defaultdict(Counter)
        self.fragments = defaultdict(Counter)
        self.joined = defaultdict(Counter)
        self.fixed = defaultdict(Counter)
        self.moving = defaultdict(Counter)
        self.cache = {}
        for rows in training_pages:
            for slot in rows:
                width, role, _ = slot.cell
                if width == 1:
                    continue
                a, b = bridge.fragments(slot, orientation)
                u = bridge.fixed_sign(a, orientation)
                v = bridge.moving_sign(b, orientation)
                key = width, role
                self.labels[key][v] += 1
                self.fragments[key, v][b] += 1
                self.joined[key, u][v] += 1
                self.fixed[key, a][v] += 1
                self.moving[key, u, v][b] += 1

    def posterior(self, n, total, parent):
        if self.audit:
            return (Fraction(n) + STRENGTH * parent) / (total + STRENGTH)
        return Fraction(n * parent.denominator + STRENGTH * parent.numerator,
                        parent.denominator * (total + STRENGTH))

    def rows(self, key, fixed, candidates):
        index = key, fixed, candidates
        if index in self.cache:
            return self.cache[index]
        u = bridge.fixed_sign(fixed, self.orientation)
        labels = self.labels[key]
        n = labels.total()
        joint = self.joined[key, u]
        detailed = self.fixed[key, fixed]
        joint_total, detailed_total = joint.total(), detailed.total()
        size = len(ALPHABET)
        support = size ** (len(candidates[0]) - 1)
        weights = [[] for _ in MODELS]
        for b in candidates:
            v = bridge.moving_sign(b, self.orientation)
            marginal = Fraction(size * labels[v] + 1, size * (n + 1))
            conditional = self.posterior(joint[v], joint_total, marginal)
            fixed_detail = self.posterior(detailed[v], detailed_total, conditional)
            stock, pool = self.fragments[key, v], self.moving[key, u, v]
            own_label = Fraction(support * stock[b] + 1, support * (stock.total() + 1))
            opposite = self.posterior(pool[b], pool.total(), own_label)
            modifier = opposite / own_label
            join, fixed_factor = conditional / marginal, fixed_detail / marginal
            for row, value in zip(weights, (join, fixed_factor, join * modifier, fixed_factor * modifier), strict=True):
                row.append(value)
        result = tuple(tickets(row) for row in weights)
        self.cache[index] = result
        return result


def tickets(weights):
    denominator = lcm(*(w.denominator for w in weights))
    integers = [w.numerator * (denominator // w.denominator) for w in weights]
    common = gcd(*integers)
    return tuple(w // common for w in integers)


def prepare(rows, law):
    for key, slots in sorted(pairing.cells(rows).items()):
        if key[0] == 1:
            continue
        fixed, actual = map(tuple, zip(*(bridge.fragments(x, law.orientation) for x in slots), strict=True))
        stock = Counter(actual)
        names = tuple(sorted(stock))
        levels = {name: i for i, name in enumerate(names)}
        matrices = tuple(law.rows(key, a, names) for a in fixed)
        yield key, slots, fixed, tuple(levels[b] for b in actual), names, [stock[b] for b in names], matrices


def score(actual, stock, rows, order, model, audit):
    remaining = stock.copy()
    logs = []
    for i in order:
        which = actual[i]
        weights = rows[i][model]
        mass = sum(n * w for n, w in zip(remaining, weights, strict=True))
        part = remaining[which] * weights[which]
        assert 0 < part <= mass
        logs.append(log2(Fraction(part, mass)) if audit else log2(part) - log2(mass))
        remaining[which] -= 1
    assert not any(remaining)
    return fsum(logs)


def assign(stock, rows, order, model, rng, audit):
    remaining = stock.copy()
    assigned = [None] * len(order)
    for i in order:
        mass = [n * w for n, w in zip(remaining, rows[i][model], strict=True)]
        ticket = rng.randrange(sum(mass))
        if audit:
            j = bisect_right(list(accumulate(mass)), ticket)
        else:
            for j, weight in enumerate(mass):
                if ticket < weight:
                    break
                ticket -= weight
        assert remaining[j] > 0
        remaining[j] -= 1
        assigned[i] = j
    assert not any(remaining)
    return assigned


def cohort_page(rows, cells, vocabulary, orientation, key, audit, budget):
    recorded = pairing.frame(rows, audit)
    observed = recorded[2], sum(x.word not in vocabulary for x in rows), recorded[3]
    target_table = pairing.statistics(rows, orientation)
    unchanged = [x for x in rows if x.cell[0] == 1]
    by_mode = [[] for _ in MODELS]
    logs = [[] for _ in MODELS]
    for cell, _, _, actual, _, stock, matrices in cells:
        order = list(range(len(actual)))
        pairing.rng_for("slot order", *key, *cell, -1).shuffle(order)
        for model in range(len(MODELS)):
            logs[model].append(score(actual, stock, matrices, order, model, audit))
    for draw in range(DRAWS):
        budget()
        generated = [unchanged.copy() for _ in MODELS]
        for cell, slots, fixed, _, names, stock, matrices in cells:
            order = list(range(len(slots)))
            pairing.rng_for("slot order", *key, *cell, draw).shuffle(order)
            for model, words in enumerate(generated):
                indexes = assign(stock, matrices, order, model, pairing.rng_for("ticket", *key, *cell, draw), audit)
                words.extend(pairing.projected(slots, fixed, (names[i] for i in indexes), orientation))
        for words, ledger in zip(generated, by_mode, strict=True):
            extent = pairing.frame(words, audit)
            assert len(words) == len(rows) and extent[:2] == recorded[:2]
            table = pairing.statistics(words, orientation)
            distance = (table - target_table).total()
            assert distance == (target_table - table).total()
            identity = sha256(encode(sorted((x.line, x.index, x.word) for x in words))).hexdigest()
            ledger.append((extent[2],sum(x.word not in vocabulary for x in words),extent[3],distance,identity))
    return dict(slots=len(rows), scores=[round(fsum(values), 8) for values in logs],
                denominators=(recorded[0],len(rows),recorded[1]), observed=observed, cohorts=by_mode,
                stock_sha=sha256(encode([[x.line,x.index,x.head,x.tail,x.cell] for x in rows])).hexdigest())


def comparison(groups, seed, audit):
    total_slots = {g:sum(row["slots"] for row in pages.values()) for g,pages in groups.items()}
    scores = {}
    for j, (high, low) in enumerate(((3,0), (1,0), (2,0), (3,1), (3,2))):
        values = {g: fsum(row["scores"][high]-row["scores"][low] for row in pages.values()) / total_slots[g]
                  for g,pages in groups.items()}
        scores[MODELS[high]+"_OVER_"+MODELS[low]] = pairing.interval(values,seed+j,audit,.02)
    rates = {}
    for i,(metric,margin,direction) in enumerate(METRICS):
        denom = {g:sum(row["denominators"][i] for row in pages.values()) for g,pages in groups.items()}
        observed = {g:Fraction(1000*sum(row["observed"][i] for row in pages.values()),denom[g])
                    for g,pages in groups.items() if denom[g]}
        rates[metric] = {}
        for j, model in enumerate(MODELS):
            draws = {g:[Fraction(1000*sum(row["cohorts"][j][r][i] for row in pages.values()),denom[g])
                        for r in range(DRAWS)] for g,pages in groups.items() if g in observed}
            fitted = {g:sum(v)/DRAWS for g,v in draws.items()}
            gaps = {g:float(direction*(fitted[g]-o)) for g,o in observed.items()}
            interval = pairing.interval(gaps,seed+10+4*i+j,audit,margin)
            generated = [float(sum(v[r] for v in draws.values())/len(draws)) for r in range(DRAWS)]
            rates[metric][model] = interval | dict(observed=float(sum(observed.values())/len(observed)),
                expected=float(sum(fitted.values())/len(fitted)), cohort_range=[min(generated),max(generated)])
    return dict(scores=scores, rates=rates,
                join_table_error={model:fsum(
                    sum(row["cohorts"][j][r][3] for row in pages.values() for r in range(DRAWS))
                    / (DRAWS*total_slots[g]) for g,pages in groups.items())/len(groups)
                    for j,model in enumerate(MODELS)})


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries, policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views, prepared = {}, {}
    for view in VIEWS:
        groups = defaultdict(lambda:defaultdict(list))
        fold_of = {}
        for locus, record in sorted(entries[view].items()):
            group, fold = record["group"], record["fold"]
            assert fold_of.setdefault(group,fold) == fold
            groups[group][record["page"]].extend(half.span(locus,record["tokens"]))
        views[view] = dict(lines=len(entries[view]),groups=len(groups),support={})
        for orientation in ORIENTATIONS:
            books, vocabulary, count = {}, {}, {}
            for fold in sorted(set(fold_of.values())):
                training = [rows for g,pages in groups.items() if fold_of[g] != fold for rows in pages.values()]
                law = Associations(training,orientation,audit)
                vocab = {slot.word for rows in training for slot in rows}
                for g,pages in groups.items():
                    if fold_of[g] != fold:
                        continue
                    budget()
                    books[g] = {literal:list(prepare(rows,law)) for literal,rows in pages.items()}
                    vocabulary[g] = vocab
                    placed = [item for cell_list in books[g].values() for cell in cell_list for item in cell[-1]]
                    count[g] = [sum(matrix[j] != matrix[0] for matrix in placed) for j in (1,2)]
                checkpoint(dict(view=view,orientation=orientation,stage="FIT_OTHER_FOLDS",fold=fold,
                                training_pages=len(training),vocabulary=len(vocab),vocabulary_sha=sha256(encode(sorted(vocab))).hexdigest()))
            slots = list(map(sum,zip(*count.values(),strict=True)))
            breadth = [sum(n>0 for n in axis) for axis in zip(*count.values(),strict=True)]
            support = dict(slots=slots, groups=breadth, by_group=count,
                           passes=all(n>=200 and g>=25 for n,g in zip(slots,breadth,strict=True)))
            views[view]["support"][orientation] = support
            prepared[view,orientation] = groups,books,vocabulary
            checkpoint(dict(view=view,orientation=orientation,stage="DETAIL_SUPPORT",slots=slots,groups=breadth))
    prefix = "LEARNED_HALF_ASSOCIATIONS_"
    if not all(q["passes"] for v in views.values() for q in v["support"].values()):
        return dict(outcome=prefix+"UNASSESSABLE", views=views, source_policy_counts=policy)
    qualified, calibrated = [], []
    for vi, view in enumerate(VIEWS):
        for oi, orientation in enumerate(ORIENTATIONS):
            groups, books, vocabulary = prepared[view,orientation]
            ledger = {}
            for g,pages in groups.items():
                ledger[g] = {literal:cohort_page(rows,books[g][literal],vocabulary[g],orientation,
                                  (view,g,literal,orientation),audit,budget) for literal,rows in pages.items()}
                checkpoint(dict(view=view,orientation=orientation,stage="GROUP_COHORTS",group=g,pages=len(pages)))
            stats = comparison(ledger,1946000+100*vi+40*oi,audit)
            qualified.append(stats["scores"]["BOTH_OVER_JOIN"]["positive"])
            calibrated.append(all(stats["rates"][metric]["BOTH"]["equivalent"] for metric in ("EXACT","UNFAMILIAR")))
            views[view][orientation] = dict(ledger=ledger,comparison=stats)
    outcome = "JOINT" if all(qualified) and all(calibrated) else "SCORE_ONLY" if all(qualified) else "OPEN"
    return dict(outcome=prefix+outcome, views=views, source_policy_counts=policy, cohorts=DRAWS)


def qualify():
    pairing.qualify()
    novel = ["aabbaa","cabbad","aabbaa","aaddaa","caddad","cabbad","abbbaa","cbbaad","abddaa","cbdaad"]
    rows = [x for i in range(16) for x in half.span(str(i),novel)]
    toy = [x for x in half.span("out",novel) if x.cell[:2] == (6,0)][:4]
    for orientation in ORIENTATIONS:
        for audit in (False,True):
            law = Associations([rows],orientation,audit)
            assert any(len(pool)>1 for pool in law.fragments.values())
            baseline = pairing.JoinLaw(pairing.statistics(rows,orientation),audit)
            for cell,_,fixed,_,names,stock,matrix in prepare(toy,law):
                labels = tuple(sorted({bridge.moving_sign(b,orientation) for b in names}))
                for a,table in zip(fixed,matrix,strict=True):
                    expected = baseline.weights(*cell,bridge.fixed_sign(a,orientation),labels)
                    expanded = [Fraction(expected[bridge.moving_sign(b,orientation)]) for b in names]
                    assert table[0] == tickets(expanded)
                order = list(range(len(toy)))
                assignments = set(permutations(i for i,n in enumerate(stock) for _ in range(n)))
                for mode in range(len(MODELS)):
                    assert abs(fsum(2**score(p,stock,matrix,order,mode,audit) for p in assignments)-1)<1e-12
            assert toy
    empty = Associations([], "HEAD_FIXED", False)
    assert len(set(empty.rows((6,0),"aab",("baa","bad","daa"))))==1


def fixture():
    code = {g:"123456789abcdefghijklmnopq"[i] for i,g in enumerate(ALPHABET)}
    for row,split,folds in pairing.fixture():
        # Pairs of fixed halves share a join sign. With the same moving join sign,
        # the abundance of complete moving halves depends on the opposite sign.
        words = ["aaabaa","caabad","aaabaa","baadaa","bbabaa","dbabad","bbabaa","dbadaa",
                 "baabca","baadad","ababca","abadad","cabbaa","cabdab","cabbaa","caabad"]
        units = [["A"+code[c] for c in word] for word in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(unit)] for unit in units]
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
        assert all(k['passes'] for v in result['views'].values() for k in v['support'].values()), result
        assert all(v[o]['comparison']['scores']['BOTH_OVER_JOIN']['positive'] for v in result['views'].values() for o in ORIENTATIONS)
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['original sign-only weights','duplicate-stock normalization','independently checked counts and exact draw paths','both full-size invented phases']))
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
