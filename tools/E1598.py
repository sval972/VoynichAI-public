"""Compare prior-line-prefix and same-page donor context for hidden count."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import prefix_count_context as model
from tools import E1597 as previous
from tools.E1519_cost import working_set
from tools.E1580 import finalize

prior = previous.prior
base, encode = prior.base, prior.encode
convert = prior.prior.prior.prior
CONVERTED, CONVERTED_SHA = convert.CONVERTED, convert.CONVERTED_SHA
SOURCES = {phase: paths | {CONVERTED: CONVERTED_SHA} for phase, paths in previous.SOURCES.items()}
OUT = 'results/E1598'
REG = 'data/metadata/E1598_registration.json'
PROTOCOL = 'experiments/E1598_PREFIX_COUNT_PROTOCOL.md'
CONTRASTS = (('PREFIX', 'PAGE'), ('PREFIX', 'BASE'), ('PAGE', 'BASE'))
LIMITS = ((30, 12), (8, 6))


def context(raw, split, folds, audit, budget, owned):
    entries, policies = convert.parse_records(raw, split, folds, audit, budget, owned)
    zl, it = (entries[v] for v in convert.VIEWS)
    tails, units, incidence, pages = {}, {v: {} for v in convert.VIEWS}, defaultdict(set), defaultdict(Counter)
    tokens = []
    for locus in sorted(zl.keys() & it.keys()):
        a, b = zl[locus], it[locus]
        assert all(a[key] == b[key] for key in ('page', 'group', 'fold'))
        tail = tuple(a['tokens'][1:])
        if tail != tuple(b['tokens'][1:]):
            continue
        tails[locus] = (a['page'], a['group'], a['fold'], tail)
        pages[a['page']].update(tail)
        for i, word in enumerate(tail, 1):
            incidence[word].add(a['group'])
            role = 'FIRST' if i == 1 else 'LAST' if i == len(tail) else 'BODY'
            tokens.append((word, role, a['fold']))
            for v, row in zip(convert.VIEWS, (a, b), strict=True):
                seq = tuple(row['units'][i])
                assert units[v].setdefault(word, seq) == seq
    shapes = {word: (len(word), *(len(units[v][word]) for v in convert.VIEWS))
              for word, groups in sorted(incidence.items()) if len(groups) >= 2}
    if not owned:
        assert (len(zl.keys() & it.keys()), len(tails), len(tokens), len(shapes)) == (679, 441, 3063, 338)
    fits = {f: prior.priors.fit([(w,r) for w,r,other in tokens if other != f], [], shapes)
            for f in sorted({f for _,_,f in tokens})}
    return tails, units, shapes, pages, fits, policies


def by_shape(words, shapes):
    stock = defaultdict(Counter)
    for word, n in words.items():
        if word in shapes:
            stock[shapes[word]][word] = n
    return stock


def probabilities(row, tails, units, shapes, pages, fit, audit):
    identity = row['identity']
    locus, start = identity['locus'], identity['start'] - 1
    page, group, fold, tail = tails[locus]
    end = start + row['count']
    assert (identity['page'], identity['group'], row['fold']) == (page, group, fold)
    assert row['words'] == list(tail[start:end])
    assert row['anchors'] == [start == 0, end == len(tail)]
    key = prior.span_key(row['words'], units)
    assert row['shape'] == list(map(len, key))
    assert sha256(encode(key)).hexdigest() == row['stream_sha256']
    assert list(map(list, prior.masks(key, shapes, units))) == row['candidates']
    prefix = by_shape(Counter(tail[:start]), shapes)
    page_other = by_shape(pages[page] - Counter(tail), shapes)
    base_probs = tuple(map(Fraction, row['forecasts']['SPELL']['mask_probabilities']))
    all_probs = model.forecasts(row['candidates'], row['anchors'], base_probs, shapes, fit, prefix, page_other, audit)
    count_probs = {law: tuple(sum((p for m, p in zip(row['candidates'], weights, strict=True)
                                  if len(m) == k), Fraction()) for k in (1, 2))
                   for law, weights in all_probs.items()}
    assert count_probs['BASE'] == tuple(map(Fraction, row['forecasts']['SPELL']['count_probabilities']))
    return all_probs, count_probs, dict(prefix=sum(c.total() for c in prefix.values()),
                                         page_other=sum(c.total() for c in page_other.values()))


def score(rows, audit):
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    contrasts, ranks = {}, {}
    for count in (1, 2):
        key = str(count)
        strata = defaultdict(list)
        for row in rows:
            if row['count'] == count:
                strata[row['identity']['group']].append(row)
        contrasts[key] = {}
        for left, right in CONTRASTS:
            groups = []
            for group, members in sorted(strata.items()):
                ratios = [Fraction(row['count_probabilities'][left][count-1]) /
                          Fraction(row['count_probabilities'][right][count-1]) for row in members]
                total = fsum(log2(x.numerator) - log2(x.denominator) for x in ratios)
                groups.append(dict(group=group, glyphs=len(members), gain_bits=total))
            result = bootstrap(groups, 1598000 + count)
            result['summary']['negative_groups'] = sum(g['gain_bits']/g['glyphs'] < -1e-10 for g in groups)
            contrasts[key][left+'_'+right] = result | dict(groups=groups)
        ranks[key] = {law: {metric: sum(r['ranks'][law][metric] for rs in strata.values() for r in rs)
                            for metric in ('count_correct','count_tie','unique_correct_mask')} for law in model.LAWS}
    return contrasts, ranks


def decision(contrasts):
    for law in model.LAWS:
        comparisons = []
        for stratum in contrasts.values():
            for left, right in CONTRASTS:
                if law in (left, right):
                    s = stratum[left+'_'+right]['summary']
                    mean, low = (s['mean'], s['low']) if law == left else (-s['mean'], -s['high'])
                    comparisons.append(mean > .02 and low > 1e-10)
        if all(comparisons):
            return law + '_COUNT_CONTEXT_FAVORED'
    return 'UNRESOLVED_PREFIX_COUNT_CONTEXT'


def evaluate(saved, raw, split, folds, audit, budget, checkpoint, owned=False, limits=LIMITS):
    target, original = previous.validate(saved, split, folds, budget)
    tails, units, shapes, pages, fits, policies = context(raw, split, folds, audit, budget, owned)
    rows = []
    for row in target:
        budget()
        masks, counts, donors = probabilities(row, tails, units, shapes, pages, fits[row['fold']], audit)
        count = row['count']
        truth = row['candidates'].index(row['words'])
        ranks = {law: dict(count_correct=counts[law][count-1] > Fraction(1, 2),
                           count_tie=counts[law][count-1] == Fraction(1, 2),
                           unique_correct_mask=[i for i,p in enumerate(masks[law]) if p == max(masks[law])] == [truth])
                 for law in model.LAWS}
        rows.append({k:row[k] for k in ('identity','fold','count','anchors','words','candidates','stream_sha256','shape')}
                    | dict(masks={law:list(map(str, ps)) for law,ps in masks.items()},
                           count_probabilities={law:list(map(str, ps)) for law,ps in counts.items()}, ranks=ranks,
                           donors=donors, distinguishes=counts['PREFIX'] not in (counts['BASE'], counts['PAGE'])))
    movable = {}
    for count in (1, 2):
        admitted = [r for r in rows if r['count'] == count and r['distinguishes']]
        movable[str(count)] = dict(windows=len(admitted), groups=len({r['identity']['group'] for r in admitted}))
    support = dict(original=original, movable=movable, source_policy_counts=policies)
    checkpoint(dict(stage='CONTEXT_SUPPORT_COMPLETE', support=support))
    ready = all(movable[str(count)]['windows'] >= n and movable[str(count)]['groups'] >= g
                for count, (n, g) in zip((1, 2), limits, strict=True))
    if not ready:
        # Preserve every forecast and identity, with no native outcome contrasts.
        return dict(outcome='UNASSESSABLE_PREFIX_COUNT_CONTEXT_SUPPORT', support=support, rows=rows)
    contrasts, ranks = score(rows, audit)
    return dict(outcome=decision(contrasts), support=support, rows=rows, contrasts=contrasts, ranks=ranks)


def fixture():
    c = prior.prior.prior
    old, raw, split, folds = c.fixture()
    views = {v: dict(rows=[]) for v in convert.VIEWS}
    records = []
    tails = (['ab','ba','ab','a','b','ab','ba','b','a'],
             ['b','ab','a','ba','b','a','ba','a','b'])
    code = {'a':'A1','b':'A2'}
    for line in raw.splitlines():
        original = json.loads(line)
        g = original['folio_group']
        page = g+'r'
        for i, tail in enumerate(tails, 1):
            words = ['a', *tail]
            units = [[code[x] for x in word] for word in words]
            locus = f'{page}.{i}'
            spans = [[dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(seq)] for seq in units]
            records.append(original | dict(locus_id=locus,tokens=words,units=units,spans=spans))
            views[original['source']+'_EVA']['rows'].append(dict(locus=locus,page=page,group=g,fold=folds[g],
                actual_first_word_included=True,word_hashes=list(map(convert.word_hash,words)),
                canonical_word_hashes=[sha256(encode(u)).hexdigest() for u in units],
                tail_digest=sha256(encode(tail)).hexdigest()))
    raw = b''.join(map(encode, records))
    rows, policies = convert.parse_records(raw, split, folds, False, lambda:None, True)
    _, positions, common = convert.paired_anchors(rows)
    old.update(views=views,agreement_positions=positions,common=common,source_policy_counts=policies)
    noop = lambda *args: None
    collisions = c.evaluate(old, raw, split, folds, False, noop, noop, True)
    result = prior.evaluate(collisions, raw, split, folds, False, noop, noop, True, (1,1,1,1))
    return result, raw, split, folds


def owned():
    folder = f'{OUT}/owned/{time.time_ns()}'
    p, q = folder+'/invented.json.gz', folder+'/conversion.jsonl.gz'
    start = time.monotonic()
    base.write(folder+'/started.json', dict(source_payload_reads=0))
    try:
        saved, raw, split, folds = fixture()
        base.write(p, saved, True)
        with (ROOT/q).open('xb') as stream:
            stream.write(gzip.compress(raw, mtime=0))
        for audit in (False, True):
            result = evaluate(previous.read(p,base.sha(p)), prior.prior.read_archive(q,base.sha(q),True),
                              split, folds, audit, lambda:None, lambda r:None, True, ((1,1),(1,1)))
            assert 'contrasts' in result
            assert any(r['donors']['prefix'] == 0 and len(set(map(tuple,r['masks'].values()))) == 1
                       for r in result['rows'])
            assert all(r['donors']['page_other']==9 for r in result['rows'])
            receipt = finalize(result, audit, '0'*40, folder+'/finalizer', [], 0., 0)
        refused = evaluate(json.loads(encode(saved)), raw, split, folds, False, lambda:None, lambda r:None,
                           True, ((1000,1000),(1000,1000)))
        assert refused['outcome']=='UNASSESSABLE_PREFIX_COUNT_CONTEXT_SUPPORT' and 'contrasts' not in refused
        output = dict(status='PASS', source_payload_reads=0, actual_json_gzip_and_jsonl_adapters=True,
                      exact_donor_normalization_and_mass=True, empty_prefix_controls_unchanged=True,
                      other_line_inventory_exact=True, both_count_strata_movable=True, support_refusal=True,
                      complete_candidate_saved=True, maximum_owned_delta=receipt['maximum_audit_delta'],
                      seconds=time.monotonic()-start)
        base.write(folder+'/complete.json', output)
        print(json.dumps(output | dict(receipt=folder+'/complete.json')))
    except BaseException as error:
        base.write(folder+'/original_failure.json',dict(type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit') + 1]
    reg = base.load(REG)
    assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG, PROTOCOL, 'tools/E1598.py', 'src/statistics/prefix_count_context.py'):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    closure = base.load(previous.CLOSURE)
    assert closure['audit']=='PASS' and closure['passes_remaining']==0 and closure['protected_passes']==0
    allowed = SOURCES[phase]
    assert all(closure['artifacts'][p]==h for p,h in allowed.items() if p!=CONVERTED)
    base.write(f'{OUT}/{phase}_started.json',dict(freeze_commit=freeze,sources=allowed,role='TRAIN_ONLY'))
    start, peak, consumed = time.monotonic(), 0, []

    def budget():
        nonlocal peak
        assert time.monotonic()-start < 180, 'TIME_CAP'
        peak = max(peak,working_set())
        assert peak < 512*1024**2, 'MEMORY_CAP'

    try:
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('xb') as journal, (
                ROOT/OUT/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for path,digest in allowed.items():
                budget()
                journal.write(encode(dict(path=path,sha256=digest)))
                journal.flush()
                consumed.append(path)
                inputs.append(prior.prior.read_archive(path,digest,path==CONVERTED))

            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2

            result = evaluate(*inputs,base.load(previous.SPLIT),base.load(previous.FOLDS)['folds'],audit,budget,checkpoint)
        budget()
        print(json.dumps(finalize(result,audit,freeze,OUT,consumed,time.monotonic()-start,peak)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main()
