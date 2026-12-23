"""Bound capacity for generating an unfamiliar final word from familiar stock."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1838 as earlier

base, page, edits, aligned, encode = earlier.base, earlier.page, earlier.edits, earlier.aligned, earlier.encode
matched, bound, SOURCE = earlier.matched, earlier.bound, earlier.SOURCE
OUT = 'results/E1839'
REG = 'data/metadata/E1839_registration.json'
PROTOCOL = 'experiments/E1839_NOVEL_TERMINAL_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1839.py'
MINIMUM = F(1, 20)


def signature(word, position):
    return position, word[:position], word[position+1:]


def index(stock, audit):
    if audit:
        return stock
    signatures = defaultdict(set)
    for shape, words in stock.items():
        for word in words:
            for i in range(0 if len(word) == 1 else 1, len(word)):
                signatures[shape, signature(word, i)].add(word[i])
    return signatures


def donor_state(word, shape, donor_index, audit):
    """Two bits indicate an exact terminal or exact interior substitution."""
    if audit:
        locations = set()
        for donor in donor_index.get(shape, ()):
            if donor[0] != word[0] and len(word) > 1:
                continue
            difference = [i for i, (a, b) in enumerate(zip(word, donor, strict=True)) if a != b]
            if len(difference) == 1:
                locations.add(difference[0])
        return int(len(word)-1 in locations) + 2*int(any(0 < i < len(word)-1 for i in locations))
    def differs_at(i):
        symbols = donor_index.get((shape, signature(word, i)), set())
        return bool(symbols - {word[i]})
    return int(differs_at(len(word)-1)) + 2*int(any(differs_at(i) for i in range(1, len(word)-1)))


def partition(rows, entries, held):
    veto = {w for line in entries.values() if line['fold'] != held for w in line['tokens']}
    donors = [r for r in rows if r['fold'] != held and r['role'] != 2]
    novel = [r for r in rows if r['fold'] == held and r['word'] not in veto]
    assert not ({r['group'] for r in donors} & {r['group'] for r in novel})
    return donors, novel


def statistics(values, seed, audit):
    n = len(values)
    total = sum(values.values())
    omit = [(total-x)/(n-1) for x in values.values()]
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    intervals = bootstrap([dict(group=g, glyphs=1, gain_bits=float(x))
                           for g, x in sorted(values.items())], seed)['summary']
    return dict(mean=float(total/n), deletion=[float(min(omit)), float(max(omit))],
                range=[intervals['low'], intervals['high']])


def summarize(capacity, matched_strata, seed, audit):
    cap = {g: F(z[1]+z[3], sum(z)) for g, z in capacity.items()}
    pooled = [sum(z[i] for z in capacity.values()) for i in range(4)]
    out = dict(capacity=dict(groups=len(cap), counts=pooled, group_states=capacity))
    if len(cap) >= 2:
        stats = statistics(cap, seed, audit)
        fraction = F(pooled[1]+pooled[3], sum(pooled))
        small = max(float(fraction), stats['mean'], *stats['deletion'], *stats['range']) < .5
        out['capacity'].update(stats, occurrence=float(fraction), below_half=small)
    matched = defaultdict(list)
    weights = Counter()
    events = [0, 0]
    for (g, shape, first), counts in sorted(matched_strata.items()):
        if not all(map(sum, counts)):
            continue
        n = [sum(z) for z in counts]
        weight = min(n)
        weights[g] += weight
        for i in range(2):
            events[i] += sum(counts[i][1:])
        t = [F(z[1]+z[3], n[i]) for i, z in enumerate(counts)]
        h = [F(z[2]+z[3], n[i]) for i, z in enumerate(counts)]
        matched[g].append((weight, t[1]-t[0], h[1]-h[0], shape, first, counts))
    support = len(matched) >= 15 and weights.total() >= 80 and min(events) >= 20
    ledger, values = {}, {}
    term, interior = {}, {}
    for g, rows in sorted(matched.items()):
        term[g] = sum(w*t for w, t, _, _, _, _ in rows)/weights[g]
        interior[g] = sum(w*h for w, _, h, _, _, _ in rows)/weights[g]
        values[g] = term[g]-interior[g]
        ledger[g] = [dict(shape=s, first=c, weight=w, states=z) for w, _, _, s, c, z in rows]
    result = dict(groups=len(matched), matched_weight=weights.total(), events_nonfinal_last=events,
                  support=support, status='UNASSESSABLE', ledger=ledger)
    if len(values) >= 2:
        stats = statistics(values, seed+1, audit)
        d, lo, hi = stats['mean'], *stats['deletion']
        a, b = stats['range']
        status = 'UNASSESSABLE'
        if support:
            status = 'OPEN'
            if min(d, lo) > float(MINIMUM) and a > 0:
                status = 'POSITIVE'
            elif max(d, hi) < -float(MINIMUM) and b < 0:
                status = 'NEGATIVE'
        result.update(stats, status=status, terminal_difference=float(sum(term.values())/len(term)),
                      interior_difference=float(sum(interior.values())/len(interior)))
    return out | dict(matched=result)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    witnesses, policy = edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for wi, (witness, entries) in enumerate(witnesses.items()):
        rows = earlier.observations(matched.whole.project(entries, audit, budget), entries)
        for ui, unit_name in enumerate(('EVA', 'STA1')):
            def word(row):
                if ui == 0:
                    return tuple(row['word'])
                return tuple(entries[row['locus']]['units'][row['index']])
            cap = defaultdict(lambda: [0]*4)
            strata = defaultdict(lambda: [[0]*4, [0]*4])
            coverage = {}
            for held in sorted({r['fold'] for r in rows}):
                budget()
                donors, novel = partition(rows, entries, held)
                stock = defaultdict(set)
                for r in donors:
                    stock[r['shape']].add(word(r))
                donor_index = index(stock, audit)
                states = {}
                finals = 0
                for r in novel:
                    shape, query = r['shape'], word(r)
                    key = shape, query
                    if key not in states:
                        states[key] = donor_state(query, shape, donor_index, audit)
                    state = states[key]
                    final = int(r['role'] == 2)
                    if final:
                        cap[r['group']][state] += 1
                        finals += 1
                    if min(shape[:2]) >= 3:
                        strata[r['group'], shape, r['word'][0]][final][state] += 1
                receipt = dict(donors=len(donors), novel=len(novel), finals=finals, query_shapes=len(states))
                coverage[str(held)] = receipt
                checkpoint(dict(witness=witness, unit=unit_name, fold=held, **receipt))
            view = summarize(cap, strata, 1839000+4*wi+2*ui, audit)
            views[witness+'_'+unit_name] = view | dict(coverage=coverage)
    assert len(views) == 4
    statuses = {z['matched']['status'] for z in views.values()}
    specificity = 'OPEN'
    if 'UNASSESSABLE' in statuses:
        specificity = 'UNASSESSABLE'
    elif statuses in ({'POSITIVE'}, {'NEGATIVE'}):
        specificity = next(iter(statuses))
    below_half = all(z['capacity'].get('below_half', False) for z in views.values())
    outcome = 'MAJORITY_EXCLUDED' if below_half else 'MAJORITY_CAPACITY_OPEN'
    return dict(outcome=outcome, decision=dict(status=outcome, specificity=specificity),
                views=views, source_policy_counts=policy)


def qualify():
    for audit in (False, True):
        options = [tuple(x) for x in ('dalo','dalo','delo','dala','kalo','dell')]
        stock = {(4,4,0):set(options), (1,1,0):{('a',)}}
        donor_index = index(stock, audit)
        for w, shape, expected in (
                ('dalo',(4,4,0),3), ('dela',(4,4,0),3), ('bala',(4,4,0),0),
                ('o',(1,1,0),1), ('a',(1,1,0),0), ('dalo',(4,5,0),0)):
            assert donor_state(tuple(w), shape, donor_index, audit) == expected
        rows = [dict(word='veto', fold=0, role=2, group='g'),
                dict(word='new', fold=0, role=2, group='g'),
                dict(word='final', fold=1, role=2, group='h'),
                dict(word='body', fold=1, role=1, group='h')]
        donors, novel = partition(rows, {'l':dict(fold=1,tokens=['veto','final','body'])}, 0)
        assert [r['word'] for r in donors] == ['body'] and [r['word'] for r in novel] == ['new']
        cap = {str(g): [9,1,0,0] for g in range(20)}
        for d in (1, -1):
            arms = [[1,1,6,1],[1,8,1,2]]
            strata = {(g,(4,4,0),'d'): arms[::d] for g in cap}
            result = summarize(cap, strata, 1839000, audit)
            assert result['capacity']['below_half'] and result['matched']['matched_weight'] == 180
            assert result['matched']['status'] == ('POSITIVE' if d == 1 else 'NEGATIVE')


fixture = earlier.fixture



def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==4 and all(p['capacity']['groups'] for p in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact substitutions and identical-word veto','role isolation and first-word veto','paired widths and weighted contrasts in both directions','both full invented phases']))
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
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
