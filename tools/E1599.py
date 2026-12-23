"""Test one-edit line concentration at fixed page-level equality and vocabulary."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import page_relabel_family as model
from tools import E1598 as prior
from tools.E1519_cost import working_set
from tools.E1580 import finalize

base, encode, convert = prior.base, prior.encode, prior.convert
SOURCE = {prior.CONVERTED: prior.CONVERTED_SHA}
OUT = 'results/E1599'
REG = 'data/metadata/E1599_registration.json'
PROTOCOL = 'experiments/E1599_PAGE_RELABEL_PROTOCOL.md'
DRAWS = 199
CHANNELS = ('ALL', 'NONADJACENT', 'ADJACENT')
EXPECTED = dict(zip(convert.VIEWS, ((682,5000,43),(1575,12676,45)), strict=True))


def collect(entries, view, audit, budget, owned):
    rows = entries[view]
    pages, units, identities = defaultdict(list), {}, []
    for locus, row in sorted(rows.items()):
        budget()
        words = row['tokens'][1:]
        for w, seq in zip(words, row['units'][1:], strict=True):
            canonical = tuple(seq)
            assert units.setdefault(w, canonical) == canonical
        identity = dict(locus=locus,page=row['page'],group=row['group'],fold=row['fold'],
                        tail_sha256=sha256(encode(words)).hexdigest(), conversion_identity=row['role'],
                        words=len(words))
        identities.append(identity)
        pages[row['page']].append((row['group'], words))
    out = {}
    for page, members in sorted(pages.items()):
        budget()
        assert len({g for g,_ in members}) == 1
        out[page] = (members[0][0], model.prepare([words for _,words in members], units, audit, budget))
    totals = len(rows), sum(r['words'] for r in identities), len({r['group'] for r in identities})
    assert owned or totals == EXPECTED[view]
    return out, identities


def combine(pair):
    nonadjacent, adjacent = pair
    return sum(pair), nonadjacent, adjacent


def aggregate(pages):
    groups = defaultdict(lambda: defaultdict(Counter))
    for _, (group, page) in pages.items():
        for key in ('totals','means','movable','original'):
            for name, value in zip(CHANNELS, combine(page[key]), strict=True):
                groups[group][name][key] += value
    return dict(sorted(groups.items()))


def evaluate_view(pages, groups, audit, view_index, budget, draws):
    rng = Random(1599000 + view_index)
    references = []
    for _ in range(draws):
        by_group = defaultdict(Counter)
        digest = sha256()
        for name, (group, page) in pages.items():
            mapping, counts = model.draw(page, rng, audit)
            digest.update(encode((name, mapping)))
            for key, n in zip(CHANNELS, combine(counts), strict=True):
                by_group[group][key] += n
        rates = {}
        for key in CHANNELS:
            cells = [Fraction(by_group[g][key], c[key]['totals']) for g,c in groups.items() if c[key]['totals']]
            rates[key] = str(sum(cells)*1000/len(cells)) if cells else None
        references.append(dict(assignment_sha256=digest.hexdigest(),rates=rates))
        budget()

    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    output = {}
    for j, key in enumerate(CHANNELS):
        cells = [(g,row[key]) for g,row in groups.items() if row[key]['totals']]
        if not cells:
            output[key] = dict(status='NO_SLOTS')
            continue
        details, boot = [], []
        original = Fraction()
        expected = Fraction()
        for g, c in cells:
            n, actual, mean = c['totals'], c['original'], c['means']
            original += Fraction(actual,n)
            expected += Fraction(mean,n)
            delta = 1000*(actual-mean)
            details.append(dict(group=g, slots=n, actual=actual, expected=str(mean),
                                movable=c['movable'], residual=str(delta/n)))
            boot.append(dict(group=g,glyphs=n,gain_bits=float(delta)))
        original *= Fraction(1000,len(cells))
        expected *= Fraction(1000,len(cells))
        result = bootstrap(boot,1599100 + 10*view_index + j)
        result['summary']['negative_groups'] = sum(Fraction(row['residual']) < 0 for row in details)
        null = [Fraction(ref['rates'][key]) for ref in references]
        output[key] = dict(original_rate=str(original), expected_rate=str(expected),
                           reference_at_least=sum(x >= original for x in null),
                           reference_at_most=sum(x <= original for x in null),
                           groups=details, range=result)
    return dict(channels=output,references=references)


def decision(views):
    primary = [view['channels']['ALL'] for view in views.values()]
    if all(c['range']['summary']['low'] > 1 and c['reference_at_least'] == 0 for c in primary):
        return 'SAME_LINE_RELATIVES_BEYOND_EXACT_REPETITION'
    if all(c['range']['summary']['high'] < -1 and c['reference_at_most'] == 0 for c in primary):
        return 'SAME_LINE_RELATIVES_DISPERSED'
    if all(c['range']['summary']['low'] > -1 and c['range']['summary']['high'] < 1 for c in primary):
        return 'SMALL_RELATIVE_PLACEMENT_RESIDUAL'
    return 'UNRESOLVED_PAGE_RELATIVE_PLACEMENT'


def evaluate(raw, split, folds, audit, budget, checkpoint, owned=False, limits=(80,12), draws=DRAWS):
    entries, policies = convert.parse_records(raw, split, folds, audit, budget, owned)
    parts = {v:collect(entries,v,audit,budget,owned) for v in convert.VIEWS}
    groups = {v:aggregate(pages) for v,(pages,_) in parts.items()}
    support = {}
    for v, (pages, rows) in parts.items():
        by_group = groups[v]
        movable = sum(c['ALL']['movable'] for c in by_group.values())
        mobile_groups = sum(c['ALL']['movable'] > 0 for c in by_group.values())
        support[v] = dict(lines=len(rows), pages=len(pages), groups=len(by_group),
                          slots=sum(c['ALL']['totals'] for c in by_group.values()),
                          movable_slots=movable,movable_groups=mobile_groups,
                          passes=movable >= limits[0] and mobile_groups >= limits[1])
    checkpoint(dict(stage='PAGE_RELATIVE_SUPPORT',support=support))
    identities = {v:rows for v,(_,rows) in parts.items()}
    out = dict(support=support,identities=identities,source_policy_counts=policies)
    if not all(s['passes'] for s in support.values()):
        return out | dict(outcome='UNASSESSABLE_PAGE_RELATIVE_PLACEMENT_SUPPORT')
    views = {}
    for i, (v,(pages,_)) in enumerate(parts.items()):
        views[v] = evaluate_view(pages,groups[v],audit,i,budget,draws)
        result = views[v]['channels']['ALL']
        checkpoint(dict(stage='PAGE_RELATIVE_VIEW_COMPLETE',view=v,
                        mean=result['range']['summary']['mean'],reference_at_least=result['reference_at_least']))
    return out | dict(outcome=decision(views),views=views)


def qualify():
    # Three replaceable BODY-only labels. Two spellings are a near pair.
    tails = invented_tails()
    units = {w:tuple(w) for words in tails for w in words}
    p = model.prepare(tails,units,False,lambda:None)
    assert p == model.prepare(tails,units,True,lambda:None)
    all_assignments = []
    for cells in product(*(tuple(permutations(cell)) for cell in p['cells'])):
        mapping = dict(zip((i for cell in p['cells'] for i in cell),
                           (i for cell in cells for i in cell),strict=True))
        replacements = {w:p['vocabulary'][mapping[i]] for i,w in enumerate(p['vocabulary'])}
        for words in tails:
            changed = [replacements[w] for w in words]
            assert [words.count(w) for w in words] == [changed.count(w) for w in changed]
            assert [model.shape(w, units[w]) for w in words] == [model.shape(w, units[w]) for w in changed]
        before = Counter((w,r) for ws in tails for w,r in zip(ws,model.roles(ws),strict=True))
        after = Counter((replacements[w],r) for ws in tails for w,r in zip(ws,model.roles(ws),strict=True))
        assert before == after
        all_assignments.append(model.assigned_counts(p,mapping))
    exact = [Fraction(sum(row[i] for row in all_assignments),len(all_assignments)) for i in (0,1)]
    assert exact == p['means'] and any(n > 0 for n in p['movable'])
    assert p['original'] == [0,2]
    merged = dict(units, ac=units['ab'])
    assert model.prepare(tails,merged,False,lambda:None)['original']==[0,0]
    return dict(complete_owned_orbit=True, exact_repeat_pattern_fixed=True, exact_role_margins_fixed=True,
                distinct_grouped_spellings_required=True)


def invented_tails():
    return [['zzz','ab','ac','ab','yyy'],['zzz','xx','ac','xx','yyy']]


def fixture():
    _, raw, split, folds = prior.prior.prior.prior.fixture()
    codes = dict(zip('abcxyz', ('A1','A2','A3','A4','A5','A6'), strict=True))
    records = []
    for encoded in raw.splitlines():
        source = json.loads(encoded)
        page = source['folio_group'] + 'r'
        for i, tail in enumerate(invented_tails(), 1):
            words = ['a', *tail]
            units = [[codes[c] for c in w] for w in words]
            spans = [[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(seq)] for seq in units]
            records.append(source | dict(locus_id=f'{page}.{i}',tokens=words,units=units,spans=spans))
    return b''.join(map(encode, records)), split, folds


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p = folder+'/invented.jsonl.gz'
    start = time.monotonic()
    base.write(folder+'/started.json', dict(source_payload_reads=0))
    try:
        checks = qualify()
        raw, split, folds = fixture()
        with (ROOT/p).open('xb') as stream:
            stream.write(gzip.compress(raw,mtime=0))
        noop = lambda *args:None
        for audit in (False,True):
            data = prior.prior.prior.read_archive(p,base.sha(p),True)
            result = evaluate(data,split,folds,audit,noop,noop,True,(1,1),19)
            assert 'views' in result
            receipt = finalize(result,audit,'0'*40,folder+'/finalizer',[],0.,0)
        refusal = evaluate(raw,split,folds,False,noop,noop,True,(10_000,10_000),19)
        assert 'views' not in refusal
        checks.update(status='PASS', actual_gzip_json_lines=True, both_witnesses_complete=True,
                      support_refusal=True, maximum_owned_delta=receipt['maximum_audit_delta'],
                      seconds=time.monotonic()-start)
        base.write(folder+'/complete.json',checks)
        print(json.dumps(checks | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,'tools/E1599.py','src/statistics/page_relabel_family.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,source=SOURCE,role='TRAIN_ONLY'))
    start, peak, consumed = time.monotonic(),0,[]

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            p, digest = next(iter(SOURCE.items()))
            base.write(f'{OUT}/{phase}_source_journal.json',dict(path=p,sha256=digest))
            consumed.append(p)
            raw = prior.prior.prior.read_archive(p,digest,True)
            result = evaluate(raw,base.load(prior.previous.SPLIT),base.load(prior.previous.FOLDS)['folds'],
                              audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main()
