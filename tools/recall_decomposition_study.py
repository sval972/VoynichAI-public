"""Apply the recall-event chain rule to separate native and readable frames."""
from collections import defaultdict
from hashlib import sha256
from math import exp, fsum, log
import gzip

import numpy as np

from src.statistics import recall_score_decomposition as model
from src.statistics.factored_word_rows import FactoredPrior, FactoredWordRows, compile_stock
from src.statistics.counter_word_rows import CounterWordRows
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory, MutationIndex, ReuseKernel
from tools import E2223 as native
from tools import E2224 as readable
from tools import shared_vocabulary_reuse as native_reuse

MODELS = ('EXACT','SUBSTITUTION')
FIELDS = model.FIELDS


def pack(event):
    flags=sum(int(event['complements'][name])<<i for i,name in enumerate(('empty','full','fresh_positive','edit_positive')))
    return [event['identity'],event['seen'],event['width'],event['pool_unique'],event['pool_occurrences'],
        event['inside'],event['outside'],event['components'],
        [event['scores'][kind][:2] for kind in MODELS],flags]


def unpack(packed,weights):
    identity,seen,width,unique,occurrences,inside,outside,components,scores,flags=packed
    event=dict(identity=identity,seen=seen,width=width,pool_unique=unique,pool_occurrences=occurrences,
        inside=inside,outside=outside,components=components,
        complements={name:bool(flags&(1<<i)) for i,name in enumerate(('empty','full','fresh_positive','edit_positive'))},
        base_bits=components[0]/log(2),observed_repeat=float(seen),
        repeat_probabilities=[float(exp(readable.study.decoded(inside)[0]))]+
            [float(exp(model.mixture_mass(readable.study.decoded(inside),weights[kind]['weights']))) for kind in MODELS],scores={})
    for kind,(total,event_gain) in zip(MODELS,scores,strict=True):
        conditional=total-event_gain
        event['scores'][kind]=[total,event_gain,conditional,conditional if seen else 0.,
                              conditional if not seen else 0.,event_gain-conditional]
    return event


def projected_native(archive, split, folds, owned):
    assert archive['source_role'] == 'DERIVED_E2222_ALL_TRAIN_FRAMES'
    assert archive['input_container_role'] == 'DERIVED_E2221_ALL_TRAIN_FRAMES'
    for key in ('raw_frames_preserved','original_MS_first_words_omitted','N_and_layout_supplied',
                'counts_widths_spaces_and_signs_predicted','word_frozen_page_rows'):
        assert archive[key] is True
    for key in ('base_model_parameter_changes','conditional_offset_changes','fitting_vocabulary_additions',
                'query_refits','original_table_body_reads','original_generation_sidecar_body_reads'):
        assert archive[key] == 0
    return native.schema.projected(archive,split,folds,owned)


def projected_readable(archive, owned):
    assert archive['source_role'] == 'DERIVED_E2219_HISTORICAL_PAIRED_FRAMES'
    assert archive['input_container_role'] == 'DERIVED_E2209_HISTORICAL_PAIRED_FRAMES'
    assert archive['common_vocabulary_offset'] == 0.
    assert archive['common_offset_invariant_contrasts_and_mixture_fits'] is True
    assert archive['frequency_unfamiliar_density_equals_BASE'] is True
    assert archive['original_spelling_parameter_changes'] == archive['original_stock_changes'] == archive['query_refits'] == 0
    # Earlier projected helper validates all inherited identities and frame census.
    adapted = dict(archive, source_role='DERIVED_E2209_HISTORICAL_PAIRED_FRAMES',
                   input_container_role='DERIVED_E2198_HISTORICAL_PAIRED_FRAMES')
    return readable.study.projected(adapted,owned)


def trace(records, prior, stock, compiled, weights, audit=False, form_index=None, budget=lambda:None, mutation=None):
    """Preserve page memory and record resets, observing every original word."""
    index = mutation if mutation is not None else MutationIndex(stock,prior.alphabet,audit)
    page = None
    events = []
    for record in records:
        here = record['page'] if form_index is None else record['_page']
        if here != page:
            rows = CounterWordRows(prior) if audit else FactoredWordRows(prior)
            memory = Memory()
            page = here
        rows.reset_context()
        words = record['text'].split(' ') if form_index is None else [pair[form_index] for pair in record['words']]
        for position, word in enumerate(words):
            if word not in stock:
                fresh = FactoredVocabularyKernel(rows,compiled,len(word),audit)
                kernel = ReuseKernel(fresh,memory,index,audit)
                masses = model.partition(kernel,audit)
                components = kernel.component_logs(word,0.)
                event = dict(identity=[record['locus'] if form_index is None else record['order'],position],
                    seen=word in masses[0], width=len(word), pool_unique=len(masses[0]),
                    pool_occurrences=kernel.exact_totals[1], inside=model.encoded(masses[1]),
                    outside=model.encoded(masses[2]), complements=masses[3],
                    components=model.encoded(components), base_bits=float(components[0]/log(2)),
                    observed_repeat=float(word in masses[0]),
                    repeat_probabilities=[float(exp(masses[1][0]))]+
                        [float(exp(model.mixture_mass(masses[1],weights[kind]['weights']))) for kind in MODELS],
                    scores={kind:model.score(kernel,word,weights[kind]['weights'],masses) for kind in MODELS})
                events.append(event)
            rows.observe_word(word)
            memory.observe(word,position+1<len(words))
        budget()
    return events


def aggregate(events):
    return dict(n=len(events), seen=sum(event['seen'] for event in events),
        sums={kind:[fsum(row['scores'][kind][i] for row in events) for i in range(len(FIELDS))] for kind in MODELS},
        observed_repeat=fsum(row['observed_repeat'] for row in events),
        repeat_sums=[fsum(row['repeat_probabilities'][i] for row in events) for i in range(3)])


def assess(book, seed, audit=False):
    cells = {group:row['aggregate'] for group,row in book.items() if row['aggregate']['n']}
    support = dict(words=sum(row['n'] for row in cells.values()),groups=len(cells))
    support['passes'] = support['words'] >= 150 and support['groups'] >= 20
    tests = {}
    for mi,kind in enumerate(MODELS):
        tests[kind] = {}
        for fi,field in enumerate(FIELDS):
            values = {group:row['sums'][kind][fi]/row['n'] for group,row in cells.items()}
            tests[kind][field] = (native.base.estimate(values,seed+100*mi+fi,.02,audit)
                if support['passes'] else dict(status='UNASSESSABLE'))
    observed = fsum(row['observed_repeat']/row['n'] for row in cells.values())/len(cells) if cells else 0.
    predicted = [fsum(row['repeat_sums'][i]/row['n'] for row in cells.values())/len(cells) if cells else 0. for i in range(3)]
    # Fixed-fit equal-group descriptive calibration, with the original unfamiliar denominator.
    return dict(support=support,tests=tests,repeat_event=dict(observed=observed,BASE=predicted[0],EXACT=predicted[1],SUBSTITUTION=predicted[2]))


def verdict(representations):
    assessments = [row['assessment'] for row in representations.values()]
    if not all(row['support']['passes'] for row in assessments):
        return 'UNASSESSABLE_RECALL_DECOMPOSITION'
    tests = [row['tests']['SUBSTITUTION'] for row in assessments]
    if all(row['EVENT']['status']=='NEGATIVE' and row['EVENT_MINUS_IDENTITY']['status']=='NEGATIVE' for row in tests):
        return 'EVENT_ALLOCATION_LOSS_DOMINANT'
    if all(row['IDENTITY']['status']=='NEGATIVE' and row['EVENT_MINUS_IDENTITY']['status']=='POSITIVE' for row in tests):
        return 'CONDITIONAL_IDENTITY_LOSS_DOMINANT'
    return 'OPEN_OR_MIXED_RECALL_DECOMPOSITION'


def evaluate_native(archive,split,folds,audit,owned,budget,checkpoint,only_fold=None):
    frames = projected_native(archive,split,folds,owned)
    views,tables = {},{}
    for vi,view in enumerate(native.VIEWS):
        components,tables[view] = native.core.reconstruct(frames[view],audit)
        fitted,book = {},{}
        for held,(old_prior,_,stock) in components.items():
            if only_fold is not None and held != only_fold:
                continue
            fitting = [row for row in frames[view] if row['fold'] not in (held,(held+1)%5)]
            prior = FactoredPrior([row['text']+' ' for row in fitting],old_prior.alphabet,audit)
            assert np.max(abs(prior.p-old_prior.p)) < 1e-12
            info = archive['views'][view]['base_fits'][str(held)]
            assert info['model_training_sha256'] == native.base.digest([row['text']+' ' for row in fitting])
            assert info['stock_sha256'] == native.base.digest(sorted(stock))
            compiled = compile_stock(stock,prior.alphabet)
            reserved = [row for row in frames[view] if row['fold']==(held+1)%5]
            mutation = MutationIndex(stock,prior.alphabet,audit)
            fit = native_reuse.reserve_fit(reserved,prior,stock,compiled,mutation,0.,audit,budget)
            assert fit['support']['passes']
            # Retain exact event identities, with numeric fit comparisons using their tolerance.
            fitting_trace = fit.pop('trace')
            fit['trace_identity_sha256'] = native.base.digest([[row['locus'],row['position'],row['unknown']] for row in fitting_trace])
            fitted[str(held)] = fit
            checkpoint(dict(stage='NATIVE_RATE_IDENTITY_COMPLETE',view=view,fold=held))
            for group in info['held']:
                records = [row for row in frames[view] if row['group']==group]
                events = trace(records,prior,stock,compiled,fit['models'],audit,budget=budget,mutation=mutation)
                old_words = archive['views'][view]['ledger'][group]['words']
                old = {(row['locus'],row['position']):row for row in old_words if row['unknown']}
                assert len(old)==len(events)
                delta = 0.
                offset = archive['views'][view]['calibration_fits'][str(held)]['offset']
                # Calibrated BASE identity uses the same pre-target log class probabilities.
                # A separate trace below checks the old absolute BASE density at every unknown word.
                delta = calibrated_identity(records,prior,stock,compiled,old,offset,audit,budget)
                book[group] = dict(events=[pack(row) for row in events],aggregate=aggregate(events),old_BASE_maximum_delta=delta)
                checkpoint(dict(stage='NATIVE_GROUP_COMPLETE',view=view,fold=held,group=group))
        views[view] = dict(frames=frames[view],base_fits=archive['views'][view]['base_fits'],
            calibration_fits=archive['views'][view]['calibration_fits'],mixture_fits=fitted,ledger=book,
            assessment=assess(book,2225100+100000*vi,audit))
    table_sha = sha256(gzip.compress(native.files.encode(tables),mtime=0)).hexdigest()
    assert table_sha == (native.OWNED_TABLE_SHA if owned else native.TABLE_SHA)
    if only_fold is None and not owned:
        expected = {'ZL_EVA':(-.020025986464098887,-.03010229562002369),'IT_EVA':(-.02316916714693617,-.02806872121722293)}
        for view,data in views.items():
            for kind,value in zip(MODELS,expected[view],strict=True):
                assert abs(data['assessment']['tests'][kind]['TOTAL']['mean']-value) < 1e-8
    return dict(representations=views,outcome=verdict(views),source_role='DERIVED_E2223_ALL_TRAIN_FRAMES',
        input_container_role=archive['source_role'],source_policy_counts=archive['source_policy_counts'],
        protected_access=False,raw_frames_preserved=True,original_MS_first_words_omitted=True,
        table_reconstruction_sha256=table_sha),tables


def calibrated_identity(records,prior,stock,compiled,old,offset,audit,budget):
    page = None
    maximum = 0.
    for record in records:
        if record['page'] != page:
            rows = CounterWordRows(prior) if audit else FactoredWordRows(prior)
            page = record['page']
        rows.reset_context()
        for position,word in enumerate(record['text'].split(' ')):
            if word not in stock:
                fresh = FactoredVocabularyKernel(rows,compiled,len(word),audit)
                current = fresh.log_probability(word,stock,offset)/log(2)
                maximum = max(maximum,abs(current-old[(record['locus'],position)]['conditional_spelling_bits']))
            rows.observe_word(word)
        budget()
    assert maximum < 1e-8
    return maximum


def evaluate_readable(archive,audit,owned,budget,checkpoint,only_fold=None):
    frames,alphabet = projected_readable(archive,owned)
    forms,tables,fit_information = {},{},{}
    for fi,form in enumerate(readable.FORMS):
        book,fit_information[form],tables[form] = {},{},{}
        for held in range(5):
            if only_fold is not None and held != only_fold:
                continue
            prior,stock,info = readable.reference.study.fitting(frames,alphabet,held,fi,audit)
            assert info == archive['fits'][str(held)][form]
            fit_information[form][str(held)],tables[form][str(held)] = info,prior.table
            compiled = compile_stock(stock,alphabet)
            mutation = MutationIndex(stock,alphabet,audit)
            fits = archive['mixture_fits'][str(held)][form]
            assert fits['support']['passes']
            for page in info['held']:
                records = [dict(row,_page=page) for row in frames[page]]
                events = trace(records,prior,stock,compiled,fits['models'],audit,fi,budget,mutation)
                saved = {tuple(row[:2]):row for row in archive['ledger'][page]['forms'][form]['events'] if row[2]}
                assert len(saved)==len(events)
                delta = 0.
                for event in events:
                    old = saved[tuple(event['identity'])]
                    delta = max(delta,abs(event['base_bits']-old[5][0]))
                    for channel,value in enumerate(event['components']):
                        assert (value is None)==(old[4][channel] is None)
                        if value is not None:
                            delta = max(delta,abs(value-old[4][channel]))
                    for kind,index in (('EXACT',1),('SUBSTITUTION',2)):
                        delta = max(delta,abs(event['scores'][kind][0]-(old[5][index]-old[5][0])))
                assert delta < 1e-8
                book[page] = dict(events=[pack(row) for row in events],aggregate=aggregate(events),old_score_maximum_delta=delta)
                checkpoint(dict(stage='READABLE_PAGE_COMPLETE',form=form,fold=held,page=page))
        forms[form] = dict(ledger=book,assessment=assess(book,2225900+100000*fi,audit))
    if only_fold is None:
        ordered = {str(held):{form:tables[form][str(held)] for form in readable.FORMS} for held in range(5)}
        table_sha = sha256(gzip.compress(native.files.encode(ordered),mtime=0)).hexdigest()
        assert table_sha == (readable.OWNED_TABLE_SHA if owned else readable.TABLE_SHA)
    else:
        table_sha = 'PROTOTYPE_PARTIAL'
    if only_fold is None and not owned:
        expected = {'facs':(.2374990824785767,.3562187411569684),'dipl':(.28821317819726666,.40358158303462294)}
        for form,data in forms.items():
            for kind,value in zip(MODELS,expected[form],strict=True):
                assert abs(data['assessment']['tests'][kind]['TOTAL']['mean']-value) < 1e-8
    return dict(representations=forms,outcome=verdict(forms),frames=frames,fits=fit_information,
        mixture_fits={held:{form:{key:value for key,value in fit.items() if key!='trace'}
            for form,fit in forms.items()} for held,forms in archive['mixture_fits'].items()},
        original_alphabet=archive['original_alphabet'],model_alphabet=list(alphabet),
        source_info=archive['source_info'],source_role='DERIVED_E2224_HISTORICAL_PAIRED_FRAMES',
        input_container_role=archive['source_role'],protected_access=False,
        first_source_words_omitted=True,original_paired_source_frames_preserved=True,
        table_reconstruction_sha256=table_sha),tables
