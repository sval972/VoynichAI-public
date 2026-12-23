"""Attribute a complete-word clock gain to exact width and spelling."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1719 as familiar

whole, swap, prior = familiar.whole, familiar.swap, familiar.prior
base, page, edits, aligned, encode = familiar.base, familiar.page, familiar.edits, familiar.aligned, familiar.encode
SOURCE = familiar.SOURCE
OUT = 'results/E1722'
REG = 'data/metadata/E1722_registration.json'
PROTOCOL = 'experiments/E1722_EXACT_WIDTH_SCORE_ATTRIBUTION_PROTOCOL.md'
CODE = 'tools/E1722.py'
PANELS = {'FULL': (500, 20), 'CLASS': (80, 15), 'NOVEL': (80, 15), 'NOVEL_CLASS': (80, 15)}
TERMS = ('complete', 'width', 'conditional')


def markov_width(start, trans, sign, cap, audit):
    """Exact stopping masses for all words, one i run, and collapsed i runs."""
    other = [j for j in range(len(start)) if j != sign]
    sub = trans[np.ix_(other, other)]
    entry, exit = trans[other, sign], trans[sign, other]
    stop, stay = trans[other, -1], trans[sign, sign]
    width, accepted, skeleton = (np.zeros(cap+1) for _ in range(3))
    state = start.copy()
    for n in range(1, cap+1):
        width[n] = state @ trans[:, -1]
        state = state @ trans[:, :-1]
    if audit:
        for repeat, out in ((stay, accepted), (0., skeleton)):
            before, run, after = start[other].copy(), 0., np.zeros(len(other))
            for n in range(1, cap+1):
                out[n] = after @ stop
                before, run, after = before@sub, before@entry+repeat*run, after@sub+run*exit
    else:
        left, right = np.zeros(cap+1), np.zeros(cap+1)
        prefix, suffix = start[other].copy(), stop.copy()
        for n in range(1, cap+1):
            left[n], right[n] = prefix@entry, exit@suffix
            prefix, suffix = prefix@sub, sub@suffix
        skeleton[1:] = np.convolve(left, right)[:cap]
        for n in range(3, cap+1):
            accepted[n] = fsum(skeleton[t]*stay**(n-t) for t in range(3, n+1))
    return width, accepted, skeleton


def width_law(spec, clock, stock, cells, calibration, cap, audit):
    all_markov, class_markov, scaffold = markov_width(spec['p0'], spec['trans'], whole.SIGN, cap, audit)
    mix = spec['mix']
    empirical, template, known = np.zeros((2, cap+1)), np.zeros(cap+1), np.zeros((2, 2, cap+1))
    for word, weight in spec['empirical'].items():
        kind = whole.typed(word, audit)
        n = len(word)
        if n <= cap:
            empirical[int(bool(kind)), n] += mix*weight
        if kind and n-kind[1]+1 <= cap:
            template[n-kind[1]+1] += mix*weight
    template += (1-mix)*scaffold/(1-spec['trans'][whole.SIGN, whole.SIGN])
    clock_mass = np.array([prior.duration_pmf('CLOCK', clock, k, audit)[-1] for k in range(1, cap+1)])
    no_class = empirical[0]+(1-mix)*(all_markov-class_markov)
    class_base = empirical[1]+(1-mix)*class_markov
    class_clock = np.convolve(template, clock_mass)[:cap+1]
    total = np.array(((no_class, no_class), (class_base, class_clock)))
    for word in stock:
        if len(word) <= cap:
            kind = whole.typed(word, audit)
            known[int(bool(kind)), :, len(word)] += familiar.pair_probability(spec, clock, word, kind, audit)
    unknown = total-known
    assert unknown.min() >= -1e-12
    unknown = np.maximum(unknown, 0.)
    result = np.zeros((2, cap+1))
    for c in (0, 1):
        pi = calibration[c]['unseen']
        mass = cells[c]['class_mass']
        for j in (0, 1):
            assert known[c,j].sum() <= cells[c]['known'][j]+1e-12
            assert unknown[c,j].sum() <= cells[c]['unseen'][j]+1e-12
            result[j] += mass*((1-pi)*known[c,j]/cells[c]['known'][j]+pi*unknown[c,j]/cells[c]['unseen'][j])
    assert result[:, 1:].min() > 0 and result.sum(axis=1).max() <= 1+1e-10
    return result


def fit_words(rows, cap, audit, budget):
    eta, nested = whole.fit_eta(rows, audit, budget)
    laws = {r: swap.initialize(s) for r,s in whole.word_model(rows, audit, True).items()}
    admitted = [r | {'k': r['kind'][1]} for r in rows if r['kind']]
    clock, _ = swap.transfer.reuse.clock(admitted, audit)
    stock = sorted({r['word']: r['kind'] for r in rows}.items())
    cells = {role: familiar.fit_cells(spec, clock, stock, audit) for role,spec in laws.items()}
    pi = familiar.calibration(rows, laws, eta, audit, budget)
    widths = {role: width_law(spec, clock, [w for w,_ in stock], cells[role], pi[role], cap, audit)
              for role,spec in laws.items()}
    fit = dict(base=laws, eta=eta, clock=clock, cells=cells, calibration=pi,
               stock={w for w,_ in stock}, widths=widths)
    receipt = dict(eta=eta, nested=nested, clock=clock,
                   widths={role: w.tolist() for role,w in widths.items()})
    return fit, receipt


def score(rows, fits, seed, audit, budget):
    history, word_counts, width_counts = Counter(), defaultdict(Counter), defaultdict(Counter)
    panels = {k: defaultdict(list) for k in PANELS}
    ledger = []
    for i, row in enumerate(rows):
        if i%200 == 0:
            budget()
        fit = fits[row['fold']]
        p, role, word = (row[k] for k in ('page', 'role', 'word'))
        n = len(word)
        raw, novel = familiar.probabilities(fit, row, audit)
        eta = fit['eta'] if history[p] else 0.
        cp = eta*word_counts[p][word]/history[p] if history[p] else 0.
        cl = eta*width_counts[p][n]/history[p] if history[p] else 0.
        complete = [(1-eta)*r+cp for r in raw[2:]]
        width = (1-eta)*fit['widths'][role][:, n]+cl
        assert all(0 < w <= l+1e-12 <= 1+2e-12 for w,l in zip(complete, width, strict=True))
        total_bits = log2(complete[1]/complete[0])
        width_bits = log2(width[1]/width[0])
        conditional = log2((complete[1]/width[1])/(complete[0]/width[0]))
        assert abs(total_bits-width_bits-conditional) < 1e-12
        effects = (total_bits, width_bits, conditional)
        for k,include in zip(PANELS, (True, bool(row['kind']), novel, novel and bool(row['kind'])), strict=True):
            if include:
                panels[k][row['group']].append(effects)
        ledger.append(dict(locus=row['locus'], index=row['i'], group=row['group'], word_sha=edits.word_hash(word),
                           width=n, kind=bool(row['kind']), novel=novel, gains=effects))
        history[p] += 1
        word_counts[p][word] += 1
        width_counts[p][n] += 1
    out = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for i,(k,gs) in enumerate(panels.items()):
        n = sum(map(len, gs.values()))
        a,b = PANELS[k]
        support = dict(words=n, groups=len(gs), passes=n>=a and len(gs)>=b)
        contrasts = {}
        if support['passes']:
            for j,term in enumerate(TERMS):
                values = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[j] for r in rs)) for g,rs in sorted(gs.items())]
                contrasts[term] = boot(values, seed+i)['summary']
        out[k] = dict(support=support, contrasts=contrasts)
    return out, ledger


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for i,view in enumerate(prior.prefix.VIEWS):
        rows = whole.project(entries[view], audit, budget)
        cap = max(len(r['word']) for r in rows)
        fits, training = {}, {}
        for f in sorted({r['fold'] for r in rows}):
            budget()
            build = [r for r in rows if r['fold'] != f]
            assert not ({r['group'] for r in build} & {r['group'] for r in rows if r['fold'] == f})
            fits[f], training[str(f)] = fit_words(build, cap, audit, budget)
        forecasts, ledger = score(rows, fits, 1722000+100*i, audit, budget)
        views[view] = dict(forecasts=forecasts, ledger=ledger, training=training, evaluated_widths_through=cap)
        checkpoint(dict(view=view, words=len(rows), evaluated_widths_through=cap))
    full = [r['forecasts']['FULL'] for r in views.values()]
    status = 'UNASSESSABLE'
    if all(q['support']['passes'] for q in full):
        contrasts = [q['contrasts'] for q in full]
        if all(q['conditional']['mean'] > .03 and q['conditional']['low'] > 1e-10 for q in contrasts):
            status = 'SPELLING_BEYOND_WIDTH'
        elif all(q['width']['mean'] > .03 and q['width']['low'] > 1e-10
                 and -.02 < q['conditional']['low'] <= q['conditional']['high'] < .02 for q in contrasts):
            status = 'WIDTH_DOMINANT'
        else:
            status = 'UNRESOLVED'
    return dict(outcome=status, decision=dict(score=status), views=views, source_policy_counts=policy)


def qualify():
    start = np.array([.5, .48, .02])
    trans = np.array([[.23,.31,.02,.44], [.05,.79,.08,.08], [.29,.03,.2,.48]])
    totals = [np.zeros(7) for _ in range(3)]
    for n in range(1, 7):
        for w in product(range(3), repeat=n):
            p = start[w[0]]
            for a,b in zip(w, (*w[1:], 3), strict=True):
                p *= trans[a,b]
            totals[0][n] += p
            kind = whole.typed(''.join('aib'[a] for a in w), True)
            if kind:
                totals[1][n] += p
                if kind[1] == 1:
                    totals[2][n] += p
    for audit in (False, True):
        for p,q in zip(markov_width(start, trans, 1, 6, audit), totals, strict=True):
            assert np.max(np.abs(p-q)) < 1e-14
    rows = [dict(word=w, role='SECOND', group=str(i)) for i,w in enumerate(('aib','aiib','ab','z'))]
    spec = swap.initialize(whole.word_model(rows, False, True)['SECOND'])
    clock = (.73,.12)
    stock = sorted((r['word'], whole.typed(r['word'])) for r in rows)
    cells = familiar.fit_cells(spec, clock, stock, False)
    fit = dict(base={'SECOND':spec}, clock=clock, cells={'SECOND':cells}, stock={w for w,_ in stock},
               calibration={'SECOND':{0:{'unseen':.15},1:{'unseen':.55}}})
    for audit in (False, True):
        mass = width_law(spec, clock, fit['stock'], cells, fit['calibration']['SECOND'], 3, audit)
        for n in range(1, 4):
            events = [familiar.probabilities(fit, dict(word=w, role='SECOND', kind=whole.typed(w,audit)), audit)[0][2:]
                      for seq in product(whole.ALPHABET, repeat=n) for w in (''.join(seq),)]
            assert all(abs(fsum(r[j] for r in events)-mass[j,n]) < 1e-13 for j in (0,1))


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = 'auditor' if audit else 'producer'
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f'{out}/{phase}_started.json', dict(freeze=freeze, owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        assert peak < 512*1024**2 and time.monotonic()-start < 120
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
        for row,split,folds in whole.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False, True):
        receipt = run_once(path, digest, split, folds, out, audit, '0'*40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['forecasts']['FULL']['support']['passes'] for z in r['views'].values())
    base.write(out+'/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
               checks=['exhaustive exact widths and class mass', 'convolution versus product automaton',
                       'complete calibrated width marginal by finite enumeration', 'complete invented replay']))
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
    assert len(freeze) == 40 and subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'], cwd=ROOT)).hexdigest() == base.sha(path)
    split, folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)))


if __name__ == '__main__':
    main()
