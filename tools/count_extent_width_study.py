"""Conditional K/N width planners with one unchanged H_FRESH spelling body."""
from math import fsum, log
from random import Random

import numpy as np

from src.statistics.count_extent_planner import width_logs, uniform_logs, draw_width
from src.statistics.endogenous_width_words import length_logs
from src.statistics.factored_word_rows import FactoredPrior, FactoredWordRows, compile_stock
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory, MutationIndex, ReuseKernel
from tools.E2221_verify import LiteralMemory
from tools.readable_hurdle_study import FreshHurdleKernel
from tools import E2211 as base
from tools import pair_class_accounting as pairs

VIEWS = ('ZL_EVA', 'IT_EVA')
MODELS = ('UNIFORM', 'FITTING', 'PAGE_UPDATED')
CONTRASTS = (('PAGE_FITTING', 2, 1), ('PAGE_UNIFORM', 2, 0), ('FITTING_UNIFORM', 1, 0))


class FittingProfile:
    """Cache unchanged fitting profiles at the current shared boundary context."""

    def __init__(self, prior, audit):
        self.rows = CounterWordRows(prior) if audit else FactoredWordRows(prior)
        self.audit, self.cache = audit, {}

    def logs(self, context, maximum):
        old = self.cache.get(context, ())
        if len(old) < maximum:
            self.rows.a, self.rows.b = context
            old = length_logs(self.rows, maximum, self.audit)
            self.cache[context] = old
        return old[:maximum]


def project(archive, packet, split, folds, owned, audit, budget=lambda: None):
    assert archive['source_role'] == 'DERIVED_TRAIN_VOCABULARY_STATE_COMPARISON'
    assert archive['protected_access'] is False and archive['raw_frames_preserved'] is True
    assert archive['original_MS_first_words_omitted'] is True
    assert archive['supplied_record_layout_wordwidths_and_page_identity'] is True
    assert archive['target_page_inventory_supplied'] is False
    assert archive['target_hand_section_or_Currier_labels_supplied'] is False
    assert archive['original_base_priors_stocks_and_offsets_changed'] is False
    assert packet['prior_changes'] == packet['stock_changes'] == packet['vocabulary_offset_changes'] == 0
    original = packet['original_models']
    assert original['role'] == 'FROZEN_TRAIN_MODEL_DEFINITION'
    assert original['protected_data_in_model_definitions'] is False
    assert original['alphabet'] == list(base.ALPHABET)
    if not owned:
        assert original['original_native_block_sha256'] == '213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2'
    frames, fits = {}, {}
    for vi, view in enumerate(VIEWS):
        records = archive['views'][view]['frames']
        assert len(records) == (682, 1575)[vi]
        assert sum(len(x['text'].split(' ')) for x in records) == (5000, 12676)[vi]
        assert len({x['group'] for x in records}) == ((45 if owned else 43), 45)[vi]
        assert set(archive['views'][view]['book']) == {x['group'] for x in records}
        assert records == sorted(records, key=lambda x: (x['page'], x['start'], x['locus']))
        assert len({x['locus'] for x in records}) == len(records)
        for row in records:
            assert split[row['group']]['split'] == 'train'
            assert row['page'] in split[row['group']]['pages'] and row['fold'] == folds[row['group']]
            text, indices = row['text'], row['source_word_indices']
            assert 1 <= len(text) <= 512 and '  ' not in text
            words = text.split(' ')
            assert all(word and set(word) <= set(base.ALPHABET[:-1]) for word in words)
            assert len(words) == len(indices) and indices == sorted(set(indices)) and min(indices) >= 1
        frames[view], fits[view] = records, {}
        for fold in range(5):
            definition = original['views'][view][str(fold)]
            fitting = [x for x in records if x['fold'] not in (fold, (fold+1) % 5)]
            reserved = [x for x in records if x['fold'] == (fold+1) % 5]
            texts = [x['text']+' ' for x in fitting]
            stock = frozenset(w for x in fitting for w in x['text'].split(' '))
            assert stock == frozenset(definition['stock'])
            assert base.digest(sorted(stock)) == definition['original_stock_sha256']
            assert base.digest(texts) == definition['original_model_input_sha256']
            assert sorted({x['group'] for x in fitting}) == sorted(definition['train_groups'])
            assert sorted({x['group'] for x in reserved}) == sorted(definition['reserve_groups'])
            assert sorted({x['group'] for x in records if x['fold'] == fold}) == sorted(definition['held_train_groups'])
            returned = packet['return_fits'][view][str(fold)]
            assert returned['records_sha256'] == base.digest(reserved)
            assert returned['support']['passes'] is True
            assert all(returned['classes'][str(u)]['status'] == 'FINITE_OFFSET' for u in (0, 1))
            prior = FactoredPrior(texts, base.ALPHABET, audit)
            assert np.max(abs(prior.p-np.array(definition['prior']))) < 1e-12
            prior.p.flags.writeable = False
            fits[view][fold] = dict(prior=prior, stock=stock,
                compiled=compile_stock(stock, base.ALPHABET),
                light_index=MutationIndex(stock, base.ALPHABET, audit),
                vocabulary_offset=definition['vocabulary_offset'],
                substitution_weights=definition['substitution_weights'],
                return_offsets=[returned['classes'][str(u)]['offset'] for u in (0, 1)],
                fitting_profile=FittingProfile(prior, audit))
            budget()
    return frames, fits


def plan(rows, fit, mode, count, letters, audit=False):
    assert mode in MODELS
    if mode == 'UNIFORM':
        return uniform_logs(count, letters)
    maximum = letters-count+1
    if count == 1:
        return width_logs([0.]*maximum, count, letters, audit)
    profile = (fit['fitting_profile'].logs((rows.a, rows.b), maximum) if mode == 'FITTING'
               else length_logs(rows, maximum, audit))
    return width_logs(profile, count, letters, audit)


def body(rows, memory, fit, width, audit=False):
    fresh = FactoredVocabularyKernel(rows, fit['compiled'], width, audit)
    reuse = ReuseKernel(fresh, memory, fit['light_index'], audit, include_substitutions=False)
    return FreshHurdleKernel(reuse, fit['vocabulary_offset'], fit['return_offsets'],
                             fit['substitution_weights'], audit)


def schedule(records):
    """Project supplied count/extent before the generator can see source spelling."""
    return [dict(page=row['page'], locus=row['locus'], N=len(row['text']),
                 K=row['text'].count(' ')+1) for row in records]


def draw_schedule(supplied, fit, mode, seed, audit=False, budget=lambda: None):
    rng, page, texts = Random(seed), None, []
    for record in supplied:
        assert set(record) == {'page', 'locus', 'N', 'K'}
        if record['page'] != page:
            rows = CounterWordRows(fit['prior']) if audit else FactoredWordRows(fit['prior'])
            memory = LiteralMemory() if audit else Memory()
            page = record['page']
        rows.reset_context()
        count, letters = record['K'], record['N']-record['K']+1
        assert 1 <= count <= letters <= 512
        generated = []
        while count:
            width = draw_width(plan(rows, fit, mode, count, letters, audit), rng)
            word = body(rows, memory, fit, width, audit).draw(rng)
            assert len(word) == width
            generated.append(word)
            rows.observe_word(word)
            memory.observe(word, count > 1)
            count, letters = count-1, letters-width
        text = ' '.join(generated)
        assert letters == 0 and len(text) == record['N'] and len(generated) == record['K']
        texts.append(text)
        budget()
    return texts


def forecast(records, fit, audit=False, budget=lambda: None):
    page, result = None, []
    for row in records:
        if row['page'] != page:
            rows = CounterWordRows(fit['prior']) if audit else FactoredWordRows(fit['prior'])
            memory = LiteralMemory() if audit else Memory()
            page = row['page']
        rows.reset_context()
        words = row['text'].split(' ')
        count, letters = len(words), sum(map(len, words))
        ledgers = []
        for position, word in enumerate(words):
            width = len(word)
            width_scores = [float(plan(rows, fit, mode, count, letters, audit)[width-1])
                            for mode in MODELS]
            common = float(body(rows, memory, fit, width, audit).log_probability(word))
            assert all(np.isfinite(x) for x in width_scores+[common])
            ledgers.append(dict(position=position, width=width, unfamiliar=word not in fit['stock'],
                                common_body_log=common, width_logs=width_scores,
                                count_remaining=count, letters_remaining=letters))
            rows.observe_word(word)
            memory.observe(word, count > 1)
            count, letters = count-1, letters-width
        assert count == letters == 0
        sums = [fsum(x['common_body_log']+x['width_logs'][i] for x in ledgers)/log(2)
                for i in range(len(MODELS))]
        for _, plus, minus in CONTRASTS:
            width_only = fsum(x['width_logs'][plus]-x['width_logs'][minus] for x in ledgers)/log(2)
            assert abs(sums[plus]-sums[minus]-width_only) < 1e-9
        result.append(dict(locus=row['locus'], codepoints=len(row['text']),
                           words=ledgers, sums=sums))
        budget()
    return result


def opportunity_inference(book, model, seed, audit=False, budget=lambda: None):
    groups = sorted(book)
    cells = sorted({key for group in groups for counted in
                    [book[group]['observed_pairs']]+[r['pairs'] for r in book[group]['generation'][model]]
                    for key in counted['cells']}, key=lambda k: tuple(map(int, k.split('_'))))
    values = np.zeros((len(groups), 4, len(cells)))
    for gi, group in enumerate(groups):
        row = book[group]
        actual = row['observed_pairs']
        denominator = actual['all_pairs']
        assert denominator > 0
        generated = [x['pairs'] for x in row['generation'][model]]
        assert len(generated) == 19 and all(x['all_pairs'] == denominator for x in generated)
        for ci, key in enumerate(cells):
            n, y = actual['cells'].get(key, [0, 0])
            values[gi, 0, ci], values[gi, 1, ci] = n/denominator, y/denominator
            values[gi, 2, ci] = fsum(x['cells'].get(key, [0, 0])[0] for x in generated)/19/denominator
            values[gi, 3, ci] = fsum(x['cells'].get(key, [0, 0])[1] for x in generated)/19/denominator
    support = dict(groups=len(groups), records=sum(x['records'] for x in book.values()),
                   same_width_groups=sum(x['observed_pairs']['same_width_pairs'] > 0 for x in book.values()),
                   observed_near_pairs=sum(x['observed_pairs']['near_pairs'] for x in book.values()))
    support['passes'] = min(support['groups'], support['same_width_groups']) >= 20 and support['records'] >= 200 and support['observed_near_pairs'] >= 50
    if not support['passes']:
        return dict(status='UNASSESSABLE', support=support)
    point = pairs.components(values, list(range(len(groups))), audit, True, cells)
    deletions = {group: pairs.components(values, [i for i in range(len(groups)) if i != gi], audit)
                 for gi, group in enumerate(groups)}
    draws = pairs.draw_indices(len(groups), seed)
    samples = []
    for i, indices in enumerate(draws):
        samples.append(pairs.components(values, indices, audit)['residual'])
        if i % 100 == 0:
            budget()
    interval = [pairs.quantile([x[0] for x in samples], .025),
                pairs.quantile([x[1] for x in samples], .975)]
    return dict(status=pairs.decision(point, deletions, interval), support=support,
                point=point, deletions=deletions, range=interval, residual_samples=samples,
                cells=cells, group_order=groups, margin=.002, guard=1e-9,
                variable_width_opportunities=True)


def assess(book, vi, audit=False, budget=lambda: None):
    support = dict(groups=len(book), records=sum(x['records'] for x in book.values()),
                   words=sum(x['observed'][1] for x in book.values()),
                   within_pair_groups=sum(x['observed'][3] > 0 for x in book.values()),
                   adjacent_pair_groups=sum(x['observed'][6] > 0 for x in book.values()))
    support['passes'] = support['records'] >= 200 and support['words'] >= 150 and min(support[k] for k in ('groups', 'within_pair_groups', 'adjacent_pair_groups')) >= 20
    tests = {}
    for ci, (name, plus, minus) in enumerate(CONTRASTS):
        values = {g: (x['score_sums'][plus]-x['score_sums'][minus])/x['codepoints'] for g, x in book.items()}
        tests[name] = base.estimate(values, 2233100+100000*vi+ci, .005, audit) if support['passes'] else dict(status='UNASSESSABLE')
    observed = np.mean([base.rates(x['observed']) for x in book.values()], axis=0)
    generation = {}
    for model in MODELS:
        cohorts = np.array([np.mean([base.rates(x['generation'][model][i]['moments']) for x in book.values()], axis=0) for i in range(19)])
        metrics = {}
        for i, (metric, margin) in enumerate(zip(base.METRICS, base.MARGINS, strict=True)):
            low, high, mean = float(cohorts[:, i].min()), float(cohorts[:, i].max()), float(cohorts[:, i].mean())
            metrics[metric] = dict(actual=float(observed[i]), mean=mean, range=[low, high],
                margin=margin, supplied=i == 0, passes=bool(low <= observed[i] <= high and abs(mean-observed[i]) <= margin))
        standardized = opportunity_inference(book, model, 2233200+100000*vi, audit, budget)
        rawjoint = all(metrics[m]['passes'] for m in base.METRICS[1:])
        generation[model] = dict(tests=metrics, raw_joint=rawjoint, standardized_near=standardized,
                                conditional_joint=rawjoint and standardized['status'] == 'EQUIVALENT')
    return dict(support=support, forecasts=tests, generation=generation)


def verdict(views):
    if len(views) != 2 or not all(x['assessment']['support']['passes'] for x in views.values()):
        return 'UNASSESSABLE_COUNT_EXTENT_WIDTHS'
    a = [x['assessment'] for x in views.values()]
    primary = [x['forecasts']['PAGE_FITTING']['status'] for x in a]
    winner = None
    if all(s == 'POSITIVE' for s in primary) and all(x['forecasts']['PAGE_UNIFORM']['status'] == 'POSITIVE' for x in a):
        winner = 'PAGE_UPDATED'
    if all(s == 'NEGATIVE' for s in primary) and all(x['forecasts']['FITTING_UNIFORM']['status'] == 'POSITIVE' for x in a):
        winner = 'FITTING'
    if winner:
        qualified = all(x['generation'][winner]['conditional_joint'] for x in a)
        return winner + ('_PREDICTIVE_AND_CONDITIONAL_JOINT' if qualified else '_PREDICTIVE_ONLY')
    if all(s == 'EQUIVALENT' for s in primary):
        return 'WIDTH_PROFILES_WITHIN_PRACTICAL_BAND'
    return 'OPEN_OR_MIXED_COUNT_EXTENT_WIDTHS'


def evaluate(archive, packet, split, folds, audit, owned, budget, checkpoint, seal, save_cohort):
    frames, fits = project(archive, packet, split, folds, owned, audit, budget)
    sealed = dict(original_models=packet['original_models'], return_fits=packet['return_fits'],
                  new_fits=0, original_parameters_changed=False,
                  frame_digests={v: base.digest(x) for v, x in frames.items()})
    seal(sealed)
    fingerprint = base.digest(sealed)
    views = {}
    for vi, view in enumerate(VIEWS):
        groups = sorted({x['group'] for x in frames[view]})
        book = {}
        for gi, group in enumerate(groups):
            records = [x for x in frames[view] if x['group'] == group]
            fold = folds[group]
            fit = fits[view][fold]
            scores = forecast(records, fit, audit, budget)
            observed = base.moments(records, [x['text'] for x in records], fit['stock'], audit)
            previous = archive['views'][view]['book'][group]
            assert previous['observed'] == observed
            row = dict(records=len(records), fold=fold, forecasts=scores, observed=observed,
                       codepoints=sum(x['codepoints'] for x in scores),
                       score_sums=[fsum(x['sums'][m] for x in scores) for m in range(len(MODELS))],
                       observed_pairs=pairs.pair_counts([x['text'] for x in records], fit['stock'], audit),
                       generation={}, old_fixed_width_H_FRESH=previous['generation']['HURDLE_FRESH'])
            supplied = schedule(records)
            for mi, mode in enumerate(MODELS):
                row['generation'][mode] = []
                for draw in range(19):
                    seed = 2233000+100000*vi+10000*fold+100*gi+1000000*mi+draw
                    texts = draw_schedule(supplied, fit, mode, seed, audit, budget)
                    moments = base.moments(records, texts, fit['stock'], audit)
                    assert [moments[i] for i in (0, 1, 3, 6)] == [observed[i] for i in (0, 1, 3, 6)]
                    counted = pairs.pair_counts(texts, fit['stock'], audit)
                    assert counted['near_pairs'] == moments[5]
                    output = save_cohort(view, group, mode, draw, texts)
                    row['generation'][mode].append(dict(moments=moments, pairs=counted,
                        sha256=base.digest(texts), seed=seed, output=output))
                    checkpoint(dict(stage='COHORT_COMPLETE', view=view, group=group, model=mode, draw=draw))
            book[group] = row
            checkpoint(dict(stage='GROUP_COMPLETE', view=view, group=group))
        views[view] = dict(frames=frames[view], book=book, assessment=assess(book, vi, audit, budget))
    assert base.digest(sealed) == fingerprint
    return dict(outcome=verdict(views), views=views, source_role='DERIVED_TRAIN_COUNT_EXTENT_WIDTH_COMPARISON',
        protected_access=False, raw_frames_preserved=True, original_MS_first_words_omitted=True,
        supplied_counts_extents_layout=True, individual_widths_predicted=True,
        original_parameters_changed=False, new_fits=0, pristine_confirmation=False,
        related_readings=True, old_verdicts_regraded=False, original_source_role=archive['source_role'])
