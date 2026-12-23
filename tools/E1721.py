"""Compare global and exact remainder-pair allocation of boundary odds."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log2, sqrt
from pathlib import Path
from random import Random
from statistics import median
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1720 as boundary

whole, familiar, base = boundary.whole, boundary.familiar, boundary.base
page, edits, aligned, encode = boundary.page, boundary.edits, boundary.aligned, boundary.encode
SOURCE = boundary.SOURCE
OUT = 'results/E1721'
REG = 'data/metadata/E1721_registration.json'
PROTOCOL = 'experiments/E1721_PAIR_LOCAL_BOUNDARY_PROTOCOL.md'
CODE = 'tools/E1721.py'
MODELS = ('BASE', 'GLOBAL', 'PAIR')
PANELS = {'ELIGIBLE': (500, 20), 'PAIRED': (200, 15), 'NOVEL': (80, 15)}


def intercept(nonq, q, y_rate, audit):
    total = nonq + q
    nonq, q = nonq / total, q / total
    if audit:
        lo, hi = .5, 1.
        for _ in range(52):
            mid = (lo + hi) / 2
            difference = ((1-y_rate)*(mid-1)/(nonq+mid*q)
                          + y_rate*(2*mid-1)/(nonq+2*mid*q))
            if difference < 0:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    b = (1+y_rate)*nonq + (y_rate-2)*q
    d = sqrt(b*b + 8*nonq*q)
    return 2*nonq/(b+d) if b >= 0 else (d-b)/(4*q)


def pair_spec(fit, role, word, audit):
    raw = word[1:] if word.startswith('q') else word
    cache = fit['pairs'][role]
    if raw not in cache:
        prefixed = 'q' + raw
        if not raw or raw.startswith('q'):
            cache[raw] = 'NONCANONICAL', None
        elif (raw in fit['stock']) != (prefixed in fit['stock']):
            cache[raw] = 'MIXED_FAMILIARITY', None
        else:
            left, right = whole.typed(raw, audit), whole.typed(prefixed, audit)
            if bool(left) != bool(right):
                cache[raw] = 'MIXED_CLASS', None
            else:
                spec, clock = fit['base'][role], fit['clock']
                p = familiar.pair_probability(spec, clock, raw, left, audit)[1]
                q = familiar.pair_probability(spec, clock, prefixed, right, audit)[1]
                assert min(p, q) > 0
                # The calibration multiplier cancels inside a shared cell.
                w = intercept(p, q, fit['y_context'].get(role, 0.), audit)
                assert .5-1e-12 <= w <= 1.+1e-12
                cache[raw] = 'PAIRED', (raw, p, q, w)
    return cache[raw]


def factors(fit, row, y, pair, novel):
    if y is None:
        return (1.,) * 3
    q = fit['q'][row['role']][int(bool(row['kind']))][novel]
    starts = row['word'].startswith('q')
    w = q['weights'][1][int(y)]
    global_factor = (w if starts else 1.) / (1-q['q']+q['q']*w)
    local = 1.
    if pair:
        _, p, q, w = pair
        w *= 2 if y else 1
        local = (p+q)/(p+w*q)*(w if starts else 1.)
    return 1., global_factor, local


def score(rows, fits, seed, audit, budget):
    history, counts = Counter(), defaultdict(Counter)
    panels = {k: defaultdict(list) for k in PANELS}
    exclusions, ledger, previous = Counter(), [], None
    for i, row in enumerate(rows):
        if i % 200 == 0:
            budget()
        fit = fits[row['fold']]
        p, role, word = (row[k] for k in ('page', 'role', 'word'))
        y = previous['word'].endswith('y') if previous and previous['locus'] == row['locus'] else None
        raw, novel = familiar.probabilities(fit, row, audit)
        reason, pair = pair_spec(fit, role, word, audit) if y is not None else ('NO_CUE', None)
        exclusions[reason] += 1
        eta = fit['eta'] if history[p] else 0.
        copy = eta * counts[p][word] / history[p] if history[p] else 0.
        bits = [log2((1-eta)*raw[3]*f + copy) for f in factors(fit, row, y, pair, novel)]
        for panel, use in zip(PANELS, (y is not None, bool(pair), y is not None and novel), strict=True):
            if use:
                panels[panel][row['group']].append(bits)
        ledger.append(dict(locus=row['locus'], index=row['i'], group=row['group'], prior_y=y,
                           word_sha=edits.word_hash(word), pair=reason, novel=novel, bits=bits))
        history[p] += 1
        counts[p][word] += 1
        previous = row
    output = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for j, (panel, groups) in enumerate(panels.items()):
        n = sum(map(len, groups.values()))
        a, b = PANELS[panel]
        support = dict(words=n, groups=len(groups), passes=n >= a and len(groups) >= b)
        contrasts = {}
        if support['passes']:
            for x, y in ((1, 0), (2, 0), (2, 1), (1, 2)):
                values = [dict(group=g, glyphs=len(q), gain_bits=fsum(v[x]-v[y] for v in q))
                          for g, q in sorted(groups.items())]
                contrasts[MODELS[x]+'-'+MODELS[y]] = boot(values, seed+j)['summary']
        output[panel] = dict(support=support, contrasts=contrasts)
    return output, ledger, dict(exclusions)


def sample(rows, fits, seed, audit, budget):
    branch, memory, shared, global_rng, pair_rng = [Random(seed+i) for i in range(5)]
    history, words = defaultdict(list), {m: [] for m in MODELS}
    assignments, previous_locus, max_attempts = [], None, 0
    for i, row in enumerate(rows):
        if i % 500 == 0:
            budget()
        fit = fits[row['fold']]
        p, role, locus = (row[k] for k in ('page', 'role', 'locus'))
        past = history[p]
        if past and memory.random() < fit['eta']:
            donor = past[memory.randrange(len(past))]
            assignments.append(('memory', donor))
            for mode in MODELS:
                words[mode].append(words[mode][donor])
        else:
            c = int(branch.random() < fit['base'][role]['class_mass'])
            novel = branch.random() < fit['calibration'][role][c]['unseen']
            assignments.append((c, novel))
            w = boundary.draw_cell(fit, role, c, novel, shared)
            glob, local = w, w
            if previous_locus == locus:
                global_y = words['GLOBAL'][-1].endswith('y')
                weight = fit['q'][role][c][novel]['weights'][1][int(global_y)]
                for attempt in range(1, 1001):
                    accept = (weight if glob.startswith('q') else 1.) / max(1., weight)
                    if accept == 1. or global_rng.random() < accept:
                        break
                    glob = boundary.draw_cell(fit, role, c, novel, global_rng)
                else:
                    raise ValueError('GLOBAL_TILT_REJECTION_CAP')
                max_attempts = max(max_attempts, attempt)
                _, pair = pair_spec(fit, role, w, audit)
                if pair:
                    raw, nonq, q, weight = pair
                    if words['PAIR'][-1].endswith('y'):
                        weight *= 2
                    local = 'q'+raw if pair_rng.random() < weight*q/(nonq+weight*q) else raw
            for mode, word in zip(MODELS, (w, glob, local), strict=True):
                assert bool(whole.typed(word)) == bool(c) and (word not in fit['stock']) == novel
                words[mode].append(word)
        past.append(i)
        previous_locus = locus
    return words, dict(shared_assignments=sha256(encode(assignments)).hexdigest(), max_attempts=max_attempts)


def generate(rows, fits, seed, audit, budget):
    def measures(words):
        summary = whole.measures(rows, words, fits)
        q = boundary.boundary(rows, words)
        summary['metrics'].update({k: q[k] for k in boundary.Q_METRICS})
        return summary | dict(boundary_support=q['support'])
    native = measures([r['word'] for r in rows])
    simulated, shared = {m: [] for m in MODELS}, []
    for j in range(39):
        budget()
        results, receipt = sample(rows, fits, seed+100*j, audit, budget)
        shared.append(receipt)
        for mode, words in results.items():
            simulated[mode].append(measures(words))
    checks = {}
    for mode, draws in simulated.items():
        metrics = {}
        for k, tol in zip(whole.METRICS+boundary.Q_METRICS, whole.MARGINS+boundary.Q_TOLS, strict=True):
            x = native['metrics'][k]
            ys = [s['metrics'][k] for s in draws]
            if x is None or any(y is None for y in ys):
                metrics[k] = dict(passes=False)
            else:
                lo, mid, hi = min(ys), median(ys), max(ys)
                metrics[k] = dict(minimum=lo, median=mid, maximum=hi, passes=lo<=x<=hi and abs(x-mid)<=tol)
        q_support = native['boundary_support']['passes'] and all(s['boundary_support']['passes'] for s in draws)
        word_support = (native['class_pairs'] >= 30 and native['class_pair_groups'] >= 10
                        and native['class_groups'] >= 20 and min(s['class_groups'] for s in draws) >= 20)
        checks[mode] = dict(metrics=metrics, q_support=q_support, word_support=word_support,
                            joint=q_support and word_support and all(z['passes'] for z in metrics.values()))
    x = native['metrics']['matched_excess']
    errors = {m: [abs(z['metrics']['matched_excess']-x) for z in simulated[m]]
              if x is not None and all(z['metrics']['matched_excess'] is not None for z in simulated[m]) else []
              for m in ('GLOBAL', 'PAIR')}
    closer = {m: sum(a < b-1e-12 for a,b in zip(errors[m], errors[other]))
              for m,other in (('GLOBAL', 'PAIR'), ('PAIR', 'GLOBAL'))}
    improved = {m: bool(checks[m]['q_support'] and checks[other]['q_support'] and closer[m] >= 27
                        and abs(checks[m]['metrics']['matched_excess']['median']-x)
                        < abs(checks[other]['metrics']['matched_excess']['median']-x)-1e-12)
                for m,other in (('GLOBAL', 'PAIR'), ('PAIR', 'GLOBAL'))}
    return dict(native=native, simulations=simulated, shared=shared, summary=checks,
                matched_error_draws=errors, closer_draws=closer, improved=improved)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for i, view in enumerate(boundary.prior.prefix.VIEWS):
        rows = whole.project(entries[view], audit, budget)
        fits, training = {}, {}
        for f in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold'] != f]
            assert not ({r['group'] for r in train} & {r['group'] for r in rows if r['fold'] == f})
            fits[f], training[str(f)] = boundary.fit_train(train, audit, budget)
            fits[f].update(y_context=training[str(f)]['y_context'], pairs=defaultdict(dict))
        forecasts, ledger, reasons = score(rows, fits, 1721000+100*i, audit, budget)
        generation = generate(rows, fits, 1721100+10000*i, audit, budget)
        views[view] = dict(forecasts=forecasts, generation=generation, training=training, exclusions=reasons, ledger=ledger)
        checkpoint(dict(view=view, words=len(rows), generated_cohorts=117))
    eligible = [z['forecasts']['ELIGIBLE'] for z in views.values()]
    supported = all(z['support']['passes'] for z in eligible)
    winner = [m for m, rival in (('GLOBAL','PAIR'), ('PAIR','GLOBAL')) if supported and
              all(t['mean'] > .01 and t['low'] > 1e-10 for z in eligible
                  for t in (z['contrasts'][m+'-BASE'], z['contrasts'][m+'-'+rival]))]
    outcome = winner[0]+'_SCORE_ADVANTAGE' if winner else 'UNRESOLVED' if supported else 'UNASSESSABLE'
    decision = dict(score=outcome, joint=[m for m in MODELS if all(z['generation']['summary'][m]['joint'] for z in views.values())],
                    matched_improvement=[m for m in ('PAIR','GLOBAL') if all(z['generation']['improved'][m] for z in views.values())])
    return dict(outcome=outcome, decision=decision, views=views, source_policy_counts=policy)


def qualify():
    for p, q in ((1., 1.), (.01, 7.), (7., .01), (1e-20, 1.), (1., 1e-20)):
        for y_rate in (0., .1, .5, .9, 1.):
            weight = intercept(p, q, y_rate, False)
            assert abs(weight-intercept(p, q, y_rate, True)) < 1e-14
            after_other, after_y = (w*q/(p+w*q) for w in (weight, 2*weight))
            assert abs((1-y_rate)*after_other+y_rate*after_y-q/(p+q)) < 1e-14
            for w in (weight, 2*weight):
                den = p+w*q
                local_p, local_q = p*(p+q)/den, w*q*(p+q)/den
                assert abs((local_p+local_q)/(p+q)-1) < 1e-14
                assert abs((local_q/local_p)/(q/p)-w) < 1e-14
    fit = dict(stock={'tor'}, pairs=defaultdict(dict))
    for w, expected in (('q', 'NONCANONICAL'), ('qqor', 'NONCANONICAL'),
                        ('qior', 'MIXED_CLASS'), ('qtor', 'MIXED_FAMILIARITY')):
        assert pair_spec(fit, 'INTERIOR', w, False) == (expected, None)


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = 'auditor' if audit else 'producer'
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f'{out}/{phase}_started.json', dict(freeze=freeze, owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        assert peak < 512*1024**2 and time.monotonic()-start < 180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 4*1024**2
            base.write(f'{out}/{phase}_source_journal.json', dict(path=path, sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path, digest, True), split, folds, audit, budget, checkpoint, owned)
        budget()
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic()-start, peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json', dict(freeze=freeze, error_type=type(error).__name__,
                   error=str(error), consumed=consumed, remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json', dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path, 'xb') as f:
        for row, split, folds in boundary.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False, True):
        receipt = run_once(path, digest, split, folds, out, audit, '0'*40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['forecasts']['PAIRED']['support']['passes'] and len(z['generation']['shared']) == 39
               for z in r['views'].values())
    base.write(out+'/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
               checks=['paired mass conservation', 'fitting mixture and odds identity', 'analytical and bisection',
                       'exclusions', 'full forecast and generated-history replay']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source'] == SOURCE and all(base.sha(p) == h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status'] == 'PASS'
    assert len(freeze) == 40 and subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'], cwd=ROOT)).hexdigest() == base.sha(path)
    split, folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)))


if __name__ == '__main__':
    main()
