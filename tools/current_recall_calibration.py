"""Common-support calibration of the previously frozen unfamiliar-return laws."""
from collections import defaultdict
from hashlib import sha256
from math import exp, fsum, isfinite, log

import numpy as np

from tools import E2225 as reference
from tools import E1339 as matching

VIEWS=('ZL_EVA','IT_EVA','facs','dipl')
MODELS=('BASE','EXACT','SUBSTITUTION')
EDGES=(.001,.01,.1)
EDGE_GUARD=1e-10
GUARD=1e-9
MARGIN=.01


def select_cell(width,occurrences,mass,audit=False):
    assert 1<=width<=512 and 1<=occurrences<=512 and 0<=mass<=1+GUARD
    if any(abs(mass-edge)<=EDGE_GUARD for edge in EDGES):
        return None
    if audit:
        return width,min(occurrences,3),sum(mass>=edge for edge in EDGES)
    def forbidden_exact():
        raise AssertionError('An uncertain boundary escaped the guard')
    return matching.prior.cell_key(width,occurrences,mass,forbidden_exact)


def projected(archive,owned=False):
    assert archive['unfamiliar_cohort_only'] is True
    assert archive['supplied_widths_counts_alphabet_layout'] is True
    assert archive['all_pieces_original_unfamiliar_denominator'] is True
    assert archive['old_native_historical_TOTAL_identity_checks'] is True
    assert archive['changed_model_parameters']==archive['new_rate_searches']==archive['new_generations']==0
    assert archive['native']['source_role']=='DERIVED_E2223_ALL_TRAIN_FRAMES'
    assert archive['readable']['source_role']=='DERIVED_E2224_HISTORICAL_PAIRED_FRAMES'
    assert archive['native']['protected_access'] is archive['readable']['protected_access'] is False
    assert archive['native']['raw_frames_preserved'] is archive['native']['original_MS_first_words_omitted'] is True
    assert archive['readable']['first_source_words_omitted'] is archive['readable']['original_paired_source_frames_preserved'] is True
    assert set(archive['native']['representations'])==set(VIEWS[:2])
    assert set(archive['readable']['representations'])==set(VIEWS[2:])
    result={}
    for view in VIEWS:
        corpus='native' if view in VIEWS[:2] else 'readable'
        data=archive[corpus]['representations'][view]
        folds={}
        fits=data['base_fits'] if corpus=='native' else archive['readable']['fits'][view]
        for fold,fit in fits.items():
            for group in fit['held']:
                assert group not in folds
                folds[group]=fold
        assert set(data['ledger'])==set(folds)
        expected_groups=(45 if owned else 43) if view=='ZL_EVA' else 45 if view=='IT_EVA' else 87 if owned else 123
        assert len(data['ledger'])==expected_groups
        count=sum(len(row['events']) for row in data['ledger'].values())
        assert count==data['assessment']['support']['words']
        if not owned:
            assert count==dict(zip(VIEWS,(1452,2877,9889,9453),strict=True))[view]
        models=(data['mixture_fits'] if corpus=='native' else archive['readable']['mixture_fits'])
        result[view]=dict(ledger=data['ledger'],folds=folds,models=models,native=corpus=='native',words=count)
    assert sum(row['words'] for row in result.values())==(86101 if owned else 23671)
    return result


def probability(logs,weights,audit):
    if audit:
        return fsum(weight*(exp(value) if value is not None else 0.) for value,weight in zip(logs,weights,strict=True))
    decoded=np.array([-np.inf if value is None else value for value in logs])
    return exp(reference.study.model.mixture_mass(decoded,weights))


def projection(archive,audit=False,owned=False,budget=lambda:None):
    views=projected(archive,owned)
    cells,accounting,identities={}, {},{}
    for view,data in views.items():
        selected=defaultdict(list)
        counts=dict(all_unknown=0,no_pool=0,uncertain_mass_edge=0,eligible=0)
        digests={name:sha256() for name in ('all','no_pool','uncertain_mass_edge','eligible')}
        for group,saved in sorted(data['ledger'].items()):
            fold=data['folds'][group]
            fitted=(data['models'][fold] if data['native'] else data['models'][fold][view])
            models=fitted['models']
            assert fitted['support']['passes']
            for model in MODELS:
                weights=models[model]['weights']
                assert len(weights)==3 and min(weights)>=0 and abs(fsum(weights)-1)<1e-9
            assert saved['aggregate']['n']==len(saved['events'])
            seen_ids=set()
            for row in saved['events']:
                assert len(row)==10
                identity,seen,width,unique,occurrences,inside,outside,components,scores,flags=row
                assert tuple(identity) not in seen_ids
                seen_ids.add(tuple(identity))
                assert isinstance(seen,bool) and type(width) is int and 1<=width<=512
                assert type(unique) is type(occurrences) is int and 0<=unique<=occurrences<=512
                assert len(inside)==len(outside)==len(components)==3 and len(scores)==2
                assert 0<=flags<16 and bool(flags&1)==(unique==0)
                assert not seen or unique>0
                logs=[np.array([-np.inf if item is None else item for item in values]) for values in (inside,outside)]
                assert np.max(abs(np.logaddexp(*logs)))<1e-8
                probabilities=[probability(inside,models[model]['weights'],audit) for model in MODELS]
                assert all(isfinite(p) and 0<=p<=1+GUARD for p in probabilities)
                chosen=logs[0] if seen else logs[1]
                for mi,model in enumerate(MODELS[1:]):
                    event=(reference.study.model.mixture_mass(chosen,models[model]['weights'])-chosen[0])/log(2)
                    assert abs(event-scores[mi][1])<1e-8
                tag=reference.files.encode([view,group,identity])
                digests['all'].update(tag)
                counts['all_unknown']+=1
                if not unique:
                    assert not seen and all(abs(p)<GUARD for p in probabilities)
                    counts['no_pool']+=1
                    digests['no_pool'].update(tag)
                    continue
                key=select_cell(width,occurrences,probabilities[0],audit)
                if key is None:
                    counts['uncertain_mass_edge']+=1
                    digests['uncertain_mass_edge'].update(tag)
                    continue
                selected[key].append((group,int(seen),*probabilities))
                counts['eligible']+=1
                digests['eligible'].update(reference.files.encode([view,group,identity,key]))
            budget()
        assert counts['all_unknown']==data['words']==sum(counts[key] for key in ('no_pool','uncertain_mass_edge','eligible'))
        cells[view],accounting[view]=dict(selected),counts
        identities[view]={name:digest.hexdigest() for name,digest in digests.items()}
    return cells,accounting,identities


def compact_cells(cells):
    result={}
    for view,bycell in cells.items():
        rows=[]
        for key,cases in sorted(bycell.items()):
            groups=defaultdict(list)
            for case in cases:
                groups[case[0]].append(case)
            rows.append(dict(key=list(key),groups={group:dict(n=len(records),observed=sum(row[1] for row in records),
                expected=[fsum(row[mi+2] for row in records) for mi in range(3)])
                for group,records in sorted(groups.items())}))
        result[view]=rows
    return result


def group_aggregates(cells,keys):
    result={}
    for view,bycell in cells.items():
        result[view]={model:matching.aggregate({key:[(row[0],row[1],row[mi+2]) for row in bycell[key]]
            for key in keys},keys) for mi,model in enumerate(MODELS)}
    return result


def paired_indices(weights,seed):
    n=len(next(iter(weights.values())))
    assert n and all(len(row)==n and min(row)>=0 and fsum(row)>0 for row in weights.values())
    rng=np.random.Generator(np.random.PCG64(seed))
    proposed=rng.integers(0,n,size=(20000,n))
    valid=np.ones(20000,dtype=bool)
    for row in weights.values():
        valid &= np.array(row)[proposed].sum(axis=1)>0
    positions=np.flatnonzero(valid)[:2000]
    if len(positions)<2000:
        return dict(status='UNASSESSABLE_RESAMPLING_SUPPORT',valid_draws=len(positions),attempts=20000),None
    return dict(status='PASS',valid_draws=2000,attempts=int(positions[-1])+1,
                rejected=int(positions[-1])+1-2000),proposed[positions]


def bootstrap(groups,views,seed,audit=False):
    names=sorted(set.union(*(set(groups[view]['BASE']) for view in views)))
    zero=dict(observed=0.,expected=0.,weight=0.,targets=0)
    weights={view:np.array([groups[view]['BASE'].get(group,zero)['weight'] for group in names]) for view in views}
    sampling,indices=paired_indices(weights,seed)
    if sampling['status']!='PASS':
        return sampling
    summaries={}
    quantile=matching.original.train.prior.oracle.quantile if audit else np.quantile
    for view in views:
        summaries[view]={}
        for model in MODELS:
            rows=[groups[view][model].get(group,zero) for group in names]
            obs=[row['observed'] for row in rows]
            expected=[row['expected'] for row in rows]
            residual=[left-right for left,right in zip(obs,expected,strict=True)]
            w=weights[view]
            total=fsum(w)
            if audit:
                draws=[fsum(residual[i] for i in draw)/fsum(w[i] for i in draw) for draw in indices]
            else:
                draws=(np.array(residual)[indices].sum(axis=1)/w[indices].sum(axis=1)).tolist()
            mean=fsum(residual)/total
            deletions=[(fsum(residual)-value)/(total-weight) for value,weight in zip(residual,w,strict=True)]
            low,high=float(quantile(draws,.025)),float(quantile(draws,.975))
            positive=mean>MARGIN+GUARD and min(deletions)>MARGIN+GUARD and low>GUARD
            negative=mean< -MARGIN-GUARD and max(deletions)< -MARGIN-GUARD and high< -GUARD
            equivalent=low> -MARGIN+GUARD and high<MARGIN-GUARD and min(deletions)> -MARGIN+GUARD and max(deletions)<MARGIN-GUARD
            status='POSITIVE' if positive else 'NEGATIVE' if negative else 'EQUIVALENT' if equivalent else 'OPEN'
            summaries[view][model]=dict(status=status,mean=mean,range=[low,high],deletion=[min(deletions),max(deletions)],
                observed=fsum(obs)/total,predicted=fsum(expected)/total,margin=MARGIN,guard=GUARD)
    return dict(sampling,groups=names,indices=indices.tolist(),summaries=summaries)


def decide(support,summaries):
    if not all(row['passes'] for row in support.values()):
        return 'UNASSESSABLE_CURRENT_RECALL_OVERLAP'
    if not summaries:
        return 'UNASSESSABLE_RESAMPLING_SUPPORT'
    statuses=[summaries[view]['EXACT']['status'] for view in VIEWS[:2]]
    if statuses==['NEGATIVE','NEGATIVE']:
        return 'LEARNED_RECALL_OVERPREDICTS_UNFAMILIAR_RETURNS'
    if statuses==['POSITIVE','POSITIVE']:
        return 'LEARNED_RECALL_UNDERPREDICTS_UNFAMILIAR_RETURNS'
    if statuses==['EQUIVALENT','EQUIVALENT']:
        return 'LEARNED_RECALL_WITHIN_RETURN_MARGIN'
    return 'OPEN_OR_MIXED_CURRENT_RECALL'


def evaluate(archive,audit=False,owned=False,budget=lambda:None):
    cells,accounting,identities=projection(archive,audit,owned,budget)
    keys,support=matching.prior.common_support(cells)
    for view,row in support.items():
        row.update(accounting[view],unmatched=row['eligible']-row['targets'])
    groups,resampling,summaries={},{},{}
    if all(row['passes'] for row in support.values()):
        groups=group_aggregates(cells,keys)
        for ci,views in enumerate((VIEWS[:2],VIEWS[2:])):
            packet=bootstrap(groups,views,2226000+ci,audit)
            resampling['native' if ci==0 else 'readable']=packet
            budget()
        if all(row['status']=='PASS' for row in resampling.values()):
            for row in resampling.values():
                summaries.update(row['summaries'])
    return dict(outcome=decide(support,summaries),support=support,common_cells=[list(key) for key in keys],
        cells=compact_cells(cells),group_aggregates=groups,resampling=resampling,summaries=summaries,
        identity_digests=identities,source_role='DERIVED_E2225_CURRENT_RECALL_NUMERIC_RECORDS',
        input_container_roles={name:archive[name]['source_role'] for name in ('native','readable')},
        protected_access=False,original_frames_processed=False,original_source_table_generation_body_reads=0,
        new_fitted_parameters=0,new_probability_models=0,new_rates=0,new_generations=0,
        source_policy_counts=archive['native']['source_policy_counts'],source_info=archive['readable']['source_info'],
        native_and_historical_numeric_roles_separate=True,word_widths_alphabet_counts_layout_supplied=True,
        numerical_cross_corpus_effect_contrast=False,within_bin_and_adaptive_fit_uncertainty=True)
