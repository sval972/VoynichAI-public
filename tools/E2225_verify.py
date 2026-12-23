"""Rebuild new-output priors, native rates, cache accounting and selected masses."""
from collections import Counter
from math import exp, fsum, isfinite, log
from pathlib import Path
import json
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2225 as run
from tools.E2219_verify import independent_prior
from tools.E2221_verify import LiteralMemory,literal_words
from src.statistics.stopped_word_stock import word_log_probability

study = run.study


def literal_mass(rows,stock,compiled,memory,width,target):
    """Enumerate donor edges directly, independently of MutationIndex/ReuseKernel."""
    fresh = study.FactoredVocabularyKernel(rows,compiled,width,True)
    bank = memory.word_counts(width)
    pool = set(bank)-set(stock)
    if not pool:
        inside,outside = np.full(3,-np.inf),np.zeros(3)
    elif len(pool) == rows.glyphs**width-sum(len(word)==width for word in stock):
        inside,outside = np.zeros(3),np.full(3,-np.inf)
    else:
        fresh_inside = study.model.log_sum([word_log_probability(rows,word,fresh.normalizer)-fresh.log_unknown for word in sorted(pool)])
        if fresh_inside >= -1e-8:
            excluded = study.FactoredVocabularyKernel(rows,study.compile_stock(set(stock)|pool,rows.law.alphabet),width,True)
            fresh_outside = excluded.log_unknown-fresh.log_unknown
            fresh_inside = study.model.log_complement(fresh_outside)
        else:
            fresh_outside = study.model.log_complement(fresh_inside)
        terms = [[],[]]
        for parent,count in sorted(bank.items()):
            codes = [rows.law.index[char] for char in parent]
            for site,original in enumerate(parent):
                a = rows.a if site==0 else rows.b if site==1 else codes[site-2]
                b = rows.b if site==0 else codes[site-1]
                weights = rows.p[a,b,:rows.glyphs]*fresh.harmonics[width-site-1][b,:rows.glyphs]
                weights = weights.copy()
                weights[codes[site]]=0.
                denominator=fsum(weights)
                if not denominator:
                    continue
                for code,char in enumerate(rows.law.alphabet[:-1]):
                    candidate=parent[:site]+char+parent[site+1:]
                    if char!=original and candidate not in stock:
                        terms[int(candidate not in pool)].append(count*float(weights[code])/denominator)
        totals=[fsum(part) for part in terms]
        total=fsum(totals)
        edit_inside,edit_outside = ((log(totals[0]/total) if totals[0] else -np.inf,
                                    log(totals[1]/total) if totals[1] else -np.inf)
                                   if total else (fresh_inside,fresh_outside))
        inside=np.array([fresh_inside,edit_inside,0.])
        outside=np.array([fresh_outside,edit_outside,-np.inf])
    return pool,inside,outside


def verify_trace(records,prior,stock,compiled,events,weights,form_index=None,budget=lambda:None):
    expected = {tuple(event['identity']):event for event in events}
    page=None
    selected=unknown=0
    maximum=[0.,'']
    for record in records:
        here=record['page'] if form_index is None else record['_page']
        if here!=page:
            rows=study.CounterWordRows(prior)
            memory=LiteralMemory()
            page=here
            checked=set()
        rows.reset_context()
        words=record['text'].split(' ') if form_index is None else [pair[form_index] for pair in record['words']]
        for position,word in enumerate(words):
            if word not in stock:
                identity=(record['locus'] if form_index is None else record['order'],position)
                event=expected.pop(identity)
                bank=memory.word_counts(len(word))
                pool=set(bank)-set(stock)
                assert event['pool_unique']==len(pool)
                assert event['pool_occurrences']==sum(bank[word] for word in pool)
                assert event['seen']==(word in pool) and event['width']==len(word)
                category='SEEN' if word in pool else 'NEW'
                choose='FIRST' not in checked or (pool and category not in checked)
                if choose:
                    _,inside,outside=literal_mass(rows,stock,compiled,memory,len(word),word)
                    maximum=run.compare([study.model.encoded(inside),study.model.encoded(outside)],
                        [event['inside'],event['outside']],'literal_mass',maximum)
                    checked.add('FIRST')
                    if pool:
                        checked.add(category)
                    selected+=1
                vector=study.readable.study.decoded(event['components'])
                inside=study.readable.study.decoded(event['inside'])
                outside=study.readable.study.decoded(event['outside'])
                for kind in study.MODELS:
                    full=(study.readable.study.reuse.log_mixture(vector,weights[kind]['weights'])-vector[0])/log(2)
                    event_logs=inside if word in pool else outside
                    event_gain=(study.model.mixture_mass(event_logs,weights[kind]['weights'])-event_logs[0])/log(2)
                    conditional=full-event_gain
                    scores=[full,event_gain,conditional,conditional if word in pool else 0.,
                        conditional if word not in pool else 0.,event_gain-conditional]
                    maximum=run.compare(scores,event['scores'][kind],'chain_rule',maximum)
                unknown+=1
            rows.observe_word(word)
            memory.observe(word,position+1<len(words))
        budget()
    assert not expected
    return dict(unknown=unknown,selected_literal_mass_checks=selected,maximum_delta=maximum[0])


def verify(directory,owned=False):
    start=time.monotonic()
    def budget():
        assert time.monotonic()-start<run.HARD_SECONDS and run.files.working_set()<768*1024**2
    receipts={phase:run.load(directory+'/'+phase+'_complete.json') for phase in ('producer','auditor')}
    assert receipts['producer']['status']=='COMPLETE' and receipts['auditor']['status']=='AUDIT_PASS'
    assert receipts['producer']['freeze_commit']==receipts['auditor']['freeze_commit']
    for receipt in receipts.values():
        assert all(run.files.digest(ROOT/path)==expected for path,expected in receipt['outputs'].items())
    result=run.read_archive(directory+'/producer.json.gz',receipts['producer']['outputs'][directory+'/producer.json.gz'])
    tables=run.read_archive(directory+'/producer_model_tables.json.gz',receipts['producer']['outputs'][directory+'/producer_model_tables.json.gz'],run.TABLE_BYTES)
    checks=[]
    maximum=[0.,'']
    for vi,view in enumerate(study.native.VIEWS):
        data=result['native']['representations'][view]
        frames=data['frames']
        for held in range(5):
            fitting=[row for row in frames if row['fold'] not in (held,(held+1)%5)]
            alphabet=study.native.core.reference.ALPHABET
            prior,_=independent_prior([row['text']+' ' for row in fitting],alphabet)
            maximum=run.compare(prior.p.tolist(),tables['native'][view][str(held)]['spelling'],'native_prior',maximum)
            stock={word for row in fitting for word in row['text'].split(' ')}
            compiled=study.compile_stock(stock,alphabet)
            reserved=[row for row in frames if row['fold']==(held+1)%5]
            traced=literal_words(reserved,prior.p,stock,compiled,study.MutationIndex(stock,alphabet,True),0.)
            totals=Counter()
            for row in reserved:
                totals[row['group']]+=len(row['text'].split(' '))
            groups={row['locus']:row['group'] for row in reserved}
            cases=[dict(weight=1000/totals[groups[row['locus']]]) for row in traced]
            vectors=[study.readable.study.decoded(row['components']) for row in traced]
            models=study.native_reuse.model.fit_mixtures(cases,vectors)
            maximum=run.compare(models,data['mixture_fits'][str(held)]['models'],'native_rates',maximum)
            for group in data['base_fits'][str(held)]['held']:
                records=[row for row in frames if row['group']==group]
                saved=data['ledger'][group]
                events=[study.unpack(row,models) for row in saved['events']]
                checks.append(verify_trace(records,prior,stock,compiled,events,models,budget=budget))
                maximum=run.compare(study.aggregate(events),saved['aggregate'],'native_aggregate',maximum)
            budget()
        maximum=run.compare(study.assess(data['ledger'],2225100+100000*vi,True),data['assessment'],'native_assessment',maximum)
    historical=result['readable']
    frames=historical['frames']
    alphabet=tuple(historical['model_alphabet'])
    for fi,form in enumerate(study.readable.FORMS):
        data=historical['representations'][form]
        for held in range(5):
            fit=historical['fits'][form][str(held)]
            texts=[' '.join(pair[fi] for pair in row['words']) for page in sorted(fit['train']) for row in frames[page]]
            prior,table=independent_prior([text+' ' for text in texts],alphabet)
            maximum=run.compare(json.loads(run.files.encode(table)),tables['readable'][form][str(held)],'readable_prior',maximum)
            stock={word for text in texts for word in text.split(' ')}
            compiled=study.compile_stock(stock,alphabet)
            models=historical['mixture_fits'][str(held)][form]['models']
            for page in fit['held']:
                records=[dict(row,_page=page) for row in frames[page]]
                saved=data['ledger'][page]
                events=[study.unpack(row,models) for row in saved['events']]
                checks.append(verify_trace(records,prior,stock,compiled,events,models,fi,budget))
                maximum=run.compare(study.aggregate(events),saved['aggregate'],'readable_aggregate',maximum)
            budget()
        maximum=run.compare(study.assess(data['ledger'],2225900+100000*fi,True),data['assessment'],'readable_assessment',maximum)
    for corpus in ('native','readable'):
        assert study.verdict(result[corpus]['representations'])==result[corpus]['outcome']
    receipt=dict(status='PASS',actual_original_input_admissions=0,owned=owned,seconds=time.monotonic()-start,
        unknown_targets=sum(row['unknown'] for row in checks),selected_literal_mass_checks=sum(row['selected_literal_mass_checks'] for row in checks),
        maximum_delta=max(maximum[0],max(row['maximum_delta'] for row in checks)),
        independent_prior_tables=20,native_rate_reconstructions=10,
        literal_cache_all_targets=True,literal_edge_mass_selected_targets=True,
        qualified_class_kernel_and_MAP_estimator_reused=True,all_chain_rules_and_assessments_recomputed=True)
    run.write(directory+'/independent_verification.json',receipt)
    return receipt


if __name__=='__main__':
    print(json.dumps(verify(sys.argv[1],'--owned' in sys.argv)))
