"""Reconstruct new-output width forecasts and every generated pair ledger."""
from collections import Counter
from decimal import Decimal, localcontext
from math import expm1, fsum, log
from pathlib import Path
from types import SimpleNamespace
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2233 as run
from tools.E2230_verify import indexed_counts
from tools.reused_recall_calibration import CounterForwardRows
from tools.E2221_verify import LiteralMemory
from src.statistics import return_hurdle


def multiply(a, b, limit):
    c = np.convolve(a, b)[:limit+1]
    scale = c.max()
    assert scale > 0 and np.isfinite(scale)
    return c/scale


def reference_logs(profile, count, letters):
    """Coefficient of a polynomial power by squaring, extended precision."""
    maximum = letters-count+1
    if count == 1:
        out = np.full(maximum, -np.inf)
        out[-1] = 0.
        return out, False
    z = np.array(profile[:maximum], dtype=np.longdouble)
    z = np.exp(z-z.max())
    polynomial = np.concatenate((np.array([0.], dtype=np.longdouble), z))
    result, power = np.array([1.], dtype=np.longdouble), count-1
    while power:
        if power % 2:
            result = multiply(result, polynomial, letters-1)
        power //= 2
        if power:
            polynomial = multiply(polynomial, polynomial, letters-1)
    needed = letters-np.arange(1, maximum+1)
    if np.min(z) > 0 and np.min(result[needed]) > 0:
        values = z*result[needed]
        return np.array(np.log(values)-np.log(values.sum()), dtype=float), False
    # Preserve rare support if machine extended precision is insufficient. This
    # independent positive Decimal convolution is not the auditor's log recursion.
    with localcontext() as context:
        context.prec = 70
        p = [Decimal(0)] + [Decimal(str(x)).exp() for x in profile[:maximum]]
        q = [Decimal(1)] + [Decimal(0)]*(letters-1)
        for _ in range(count-1):
            r = [Decimal(0)]*letters
            for total in range(1, letters):
                r[total] = sum((p[w]*q[total-w] for w in range(1, min(total, maximum)+1)), Decimal(0))
            q = r
        values = [p[w]*q[letters-w] for w in range(1, maximum+1)]
        normalizer = sum(values)
        return np.array([float((x/normalizer).ln()) for x in values]), True


def reference_body(rows, memory, fit, word):
    fresh = run.study.FactoredVocabularyKernel(rows, fit['compiled'], len(word), True)
    unknown = int(word not in fit['stock'])
    pool = sorted(w for w in memory.word_counts(len(word)) if int(w not in fit['stock']) == unknown)
    original = fresh.log_probability(word, fit['stock'], fit['vocabulary_offset'])
    if not pool:
        return original, 0
    _, normalizer = fresh.adjusted(fit['vocabulary_offset'])
    class_log = (fresh.log_unknown+fit['vocabulary_offset'] if unknown else fresh.log_known)-normalizer
    values = [fresh.log_probability(w, fit['stock'], fit['vocabulary_offset'])-class_log for w in pool]
    peak = max(values)
    inside = peak+log(fsum(float(np.exp(x-peak)) for x in values))
    fallback = 0
    if inside >= -1e-8:
        reuse = run.study.ReuseKernel(fresh, memory, fit['light_index'], True, include_substitutions=False)
        _, i, o = return_hurdle.class_partition(reuse, unknown, True)[:3]
        inside, outside, fallback = float(i[0]), float(o[0]), 1
    else:
        outside = log(-expm1(inside))
    offset = fit['return_offsets'][unknown]
    event_normalizer = float(np.logaddexp(outside, inside+offset))
    return original+(offset if word in pool else 0.)-event_normalizer, fallback


def forecasts(records, fit, budget):
    page, result, decimal_count, complement_count = None, [], 0, 0
    for record in records:
        if record['page'] != page:
            rows, memory = CounterForwardRows(fit['prior'], True), LiteralMemory()
            static = CounterForwardRows(fit['prior'], True)
            page = record['page']
        rows.reset_context()
        words = record['text'].split(' ')
        count, letters, ledger = len(words), sum(map(len, words)), []
        for position, word in enumerate(words):
            maximum = letters-count+1
            static.a, static.b = rows.a, rows.b
            z_static = run.study.length_logs(static, maximum, True)
            z_page = run.study.length_logs(rows, maximum, True)
            scores = []
            for profile in ([0.]*maximum, z_static, z_page):
                q, used_decimal = reference_logs(profile, count, letters)
                decimal_count += used_decimal
                scores.append(float(q[len(word)-1]))
            common, complemented = reference_body(rows, memory, fit, word)
            complement_count += complemented
            ledger.append(dict(position=position, width=len(word), unfamiliar=word not in fit['stock'],
                common_body_log=float(common), width_logs=scores, count_remaining=count, letters_remaining=letters))
            rows.observe_word(word)
            memory.observe(word, count > 1)
            letters -= len(word)
            count -= 1
        result.append(dict(locus=record['locus'], codepoints=len(record['text']), words=ledger,
            sums=[fsum(w['common_body_log']+w['width_logs'][mi] for w in ledger)/log(2) for mi in range(3)]))
        budget()
    return result, decimal_count, complement_count


def verify(directory):
    started, peak = time.monotonic(), 0

    def budget():
        nonlocal peak
        peak = max(peak, run.files.working_set())
        assert peak < run.MEMORY_BYTES and time.monotonic()-started < run.HARD_SECONDS

    receipt = run.load(directory+'/producer_complete.json')
    audit = run.load(directory+'/auditor_complete.json')
    assert receipt['status'] == 'COMPLETE' and audit['status'] == 'AUDIT_PASS'
    data = run.read_archive(directory+'/producer.json.gz', receipt['outputs'][directory+'/producer.json.gz'], run.MAIN_BYTES)
    models = run.read_archive(directory+'/producer_models.json.gz', receipt['outputs'][directory+'/producer_models.json.gz'], run.TABLE_BYTES)
    original, maximum = models['original_models'], (0., 'start')
    totals = Counter()
    for vi, view in enumerate(run.study.VIEWS):
        frames = data['views'][view]['frames']
        fits = {}
        for fold in range(5):
            definition = original['views'][view][str(fold)]
            fitted = [r for r in frames if r['fold'] not in (fold, (fold+1) % 5)]
            stock = frozenset(w for r in fitted for w in r['text'].split(' '))
            assert run.study.base.digest([r['text']+' ' for r in fitted]) == definition['original_model_input_sha256']
            assert stock == frozenset(definition['stock'])
            dense_prior = run.study.FactoredPrior([r['text']+' ' for r in fitted], run.study.base.ALPHABET, True)
            assert np.max(abs(dense_prior.p-np.array(definition['prior']))) < 1e-12
            prior = SimpleNamespace(p=np.array(definition['prior']), start=len(run.study.base.ALPHABET),
                alphabet=run.study.base.ALPHABET, index={c: i for i, c in enumerate(run.study.base.ALPHABET)})
            offsets = models['return_fits'][view][str(fold)]
            reserved = [r for r in frames if r['fold'] == (fold+1) % 5]
            assert offsets['records_sha256'] == run.study.base.digest(reserved)
            fits[fold] = dict(prior=prior, stock=stock, compiled=run.study.compile_stock(stock, prior.alphabet),
                light_index=run.study.MutationIndex(stock, prior.alphabet, True),
                vocabulary_offset=definition['vocabulary_offset'], substitution_weights=definition['substitution_weights'],
                return_offsets=[offsets['classes'][str(u)]['offset'] for u in (0, 1)])
            totals['models'] += 1
        reconstructed = {}
        for group, old in data['views'][view]['book'].items():
            records = [r for r in frames if r['group'] == group]
            fit = fits[old['fold']]
            new_forecasts, decimal, complement = forecasts(records, fit, budget)
            maximum = run.compare(old['forecasts'], new_forecasts, view+'/'+group+'/forecasts', maximum)
            totals['decimal_convolutions'] += decimal
            totals['positive_complement_helpers'] += complement
            totals['records'] += len(records)
            totals['words'] += sum(len(r['text'].split(' ')) for r in records)
            counted = indexed_counts([r['text'] for r in records], fit['stock'])
            assert counted == old['observed_pairs']
            new = dict(old, forecasts=new_forecasts,
                score_sums=[fsum(r['sums'][mi] for r in new_forecasts) for mi in range(3)], generation={})
            for mode in run.study.MODELS:
                new['generation'][mode] = []
                for cohort in old['generation'][mode]:
                    path = directory+'/generation/producer/'+cohort['output']['key']+'.json.gz'
                    assert receipt['outputs'][path] == cohort['output']['sha256']
                    texts = run.read_archive(path, cohort['output']['sha256'], run.GENERATION_BYTES)
                    assert run.study.base.digest(texts) == cohort['sha256']
                    assert all(len(t) == len(r['text']) and t.count(' ') == r['text'].count(' ') for t, r in zip(texts, records, strict=True))
                    counted = indexed_counts(texts, fit['stock'])
                    assert counted == cohort['pairs']
                    moments = run.study.base.moments(records, texts, fit['stock'], True)
                    assert moments == cohort['moments']
                    new['generation'][mode].append(dict(cohort, pairs=counted, moments=moments))
                    totals['cohorts'] += 1
                    budget()
            reconstructed[group] = new
        assessment = run.study.assess(reconstructed, vi, True, budget)
        maximum = run.compare(data['views'][view]['assessment'], assessment, view+'/assessment', maximum)
    assert maximum[0] < 1e-8
    proof = dict(status='PASS', **dict(totals), maximum_delta=maximum,
        method='EXTENDED_PRECISION_POLYNOMIAL_POWER_BY_SQUARING; DIRECT_RETURN_ODDS; DELETION_BUCKET_PAIR_COUNTS',
        reused='EOS forward masses, fitting prior reconstruction, fresh class law, rare positive-complement helper and fixed-group inference',
        original_source_file_admissions=0, seconds=time.monotonic()-started, peak_working_set_bytes=peak)
    run.write(directory+'/independent_verification.json', proof)
    return proof


if __name__ == '__main__':
    import json
    print(json.dumps(verify(sys.argv[1])))
