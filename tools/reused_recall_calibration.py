"""Frozen five-fit cache-return forecasts on scope-first reused EVA records."""
from collections import defaultdict
from hashlib import sha256
from math import exp, fsum, isfinite
from types import SimpleNamespace
import gzip

import numpy as np

from tools import E2197 as custody
from tools import E2225 as original
from tools import current_recall_calibration as matched
from tools.E2221_verify import LiteralMemory
from src.statistics import vocabulary_tilt as words
from src.statistics.stopped_word_stock import forward_normalizer
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import Memory,MutationIndex,ReuseKernel
from src.statistics import recall_score_decomposition as partition

VIEWS=tuple(original.study.native.VIEWS)
ALPHABET=tuple(original.study.native.core.reference.ALPHABET)
MODELS=('BASE','EXACT')
CELLS=((4,1,0),(4,1,1),(4,2,1),(4,3,2),(5,1,0),(5,1,1),(5,2,1),(5,3,1),
       (6,1,0),(6,2,0),(6,3,1),(7,1,0),(7,2,0),(7,3,0),(8,1,0),(8,2,0),(9,1,0))
WIDTHS=frozenset(key[0] for key in CELLS)
PANELS=tuple(view+'/fit'+str(fold) for view in VIEWS for fold in range(5))


class DenseForwardRows(words.WordRows):
    """Supply the qualified complement kernel's forward interface for dense priors."""
    forward_normalizer=forward_normalizer


class CounterForwardRows(words.AuditWordRows):
    """Independent Counter updates and direct forward masses for the exported prior."""
    forward_normalizer=forward_normalizer


def seal_models(metadata,tables,grant,split,owned=False):
    assert metadata['native']['source_role']=='DERIVED_E2223_ALL_TRAIN_FRAMES'
    assert metadata['native']['protected_access'] is False
    assert metadata['native']['original_MS_first_words_omitted'] is True
    assert metadata['changed_model_parameters']==metadata['new_rate_searches']==metadata['new_generations']==0
    parent=sha256(gzip.compress(original.files.encode(tables['native']),mtime=0)).hexdigest()
    assert parent==metadata['native']['table_reconstruction_sha256']
    if not owned:
        assert parent=='213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2'
    fits,packet={},dict(role='FROZEN_TRAIN_MODEL_DEFINITION',alphabet=list(ALPHABET),views={},
        original_native_block_sha256=parent,original_MS_first_words_omitted=True,new_fit_parameters=0,
        new_rates=0,protected_data_in_model_definitions=False)
    for view in VIEWS:
        fits[view],packet['views'][view]=[],{}
        data=metadata['native']['representations'][view]
        allgroups=set()
        for fold in range(5):
            key=str(fold)
            info=data['base_fits'][key]
            groups=set(info['train']+info['calibration']+info['held'])
            assert not groups&set(grant['groups'])
            assert all(split[group]['split']=='train' for group in groups)
            allgroups|=groups
            table=tables['native'][view][key]
            stock=frozenset(table['stock'])
            assert stock and len(stock)==len(table['stock'])
            assert all(word and len(word)<=512 and set(word)<=set(ALPHABET[:-1]) for word in stock)
            assert original.study.native.base.digest(sorted(stock))==info['stock_sha256']
            prior=np.array(table['spelling'],dtype=float)
            size=len(ALPHABET)
            assert prior.shape==(size+1,size+1,size)
            assert np.isfinite(prior).all() and prior.min()>0 and np.max(abs(prior.sum(axis=2)-1))<1e-12
            weights=data['mixture_fits'][key]['models']['EXACT']['weights']
            assert len(weights)==3 and weights[1]==0 and weights[0]>0 and weights[2]>0 and abs(fsum(weights)-1)<1e-12
            prior.flags.writeable=False
            law=SimpleNamespace(p=prior,start=size,alphabet=ALPHABET,index={char:i for i,char in enumerate(ALPHABET)})
            fit=dict(prior=law,stock=stock,compiled=words.compile_stock(stock,ALPHABET),
                index=MutationIndex(stock,ALPHABET,audit=True),weights=tuple(weights),fold=fold)
            fits[view].append(fit)
            packet['views'][view][key]=dict(prior=prior.tolist(),stock=sorted(stock),weights=list(weights),
                train_groups=info['train'],reserve_groups=info['calibration'],held_train_groups=info['held'],
                original_stock_sha256=info['stock_sha256'],original_model_input_sha256=info['model_training_sha256'])
        assert len(allgroups)==((45 if owned else 43) if view=='ZL_EVA' else 45)
    return fits,packet


def export_models(fits,packet):
    value=dict(packet,views={view:{fold:dict(model) for fold,model in models.items()} for view,models in packet['views'].items()})
    for view,models in fits.items():
        for fit in models:
            item=value['views'][view][str(fit['fold'])]
            item.update(prior=fit['prior'].p.tolist(),stock=sorted(fit['stock']),weights=list(fit['weights']))
    return value


def forecasts(rows,memory,fit,width,audit=False):
    bank=memory.word_counts(width)
    if not any(word not in fit['stock'] for word in bank):
        return frozenset(),0,0.,0.
    fresh=FactoredVocabularyKernel(rows,fit['compiled'],width,audit)
    assert isfinite(fresh.log_unknown)
    kernel=ReuseKernel(fresh,memory,fit['index'],audit,include_substitutions=False)
    pool,inside,outside,flags=partition.partition(kernel,audit)
    baseline=exp(inside[0])
    exact=(fit['weights'][2]+fit['weights'][0]*baseline if pool else 0.) if audit else exp(partition.mixture_mass(inside,fit['weights']))
    assert 0<=baseline<=1+1e-9 and 0<=exact<=1+1e-9
    return pool,kernel.exact_totals[1],baseline,exact


def project_view(records,fits,view,audit=False,budget=lambda:None,checkpoint=lambda row:None):
    cells={view+'/fit'+str(fold):defaultdict(list) for fold in range(5)}
    counts={panel:defaultdict(lambda:dict(words=0,unfamiliar=0,familiar=0,outside_width=0,
        no_pool=0,uncertain_edge=0,outside_cells=0,eligible=0)) for panel in cells}
    digests={panel:sha256() for panel in cells}
    page=None
    rows=[]
    for record in records:
        if record['page']!=page:
            rows=[CounterForwardRows(fit['prior']) if audit else DenseForwardRows(fit['prior']) for fit in fits]
            memory=LiteralMemory() if audit else Memory()
            page=record['page']
        for state in rows:
            state.reset_context()
        tokens=record['text'].split(' ')
        for position,word in enumerate(tokens):
            assert word and set(word)<=set(ALPHABET[:-1])
            width=len(word)
            for fold,(fit,state) in enumerate(zip(fits,rows,strict=True)):
                panel=view+'/fit'+str(fold)
                group=record['group']
                count=counts[panel][group]
                count['words']+=1
                # Width is supplied. No current spelling enters a probability feature.
                feature=forecasts(state,memory,fit,width,audit) if width in WIDTHS else None
                unfamiliar=word not in fit['stock']
                count['unfamiliar' if unfamiliar else 'familiar']+=1
                if unfamiliar:
                    tag=[record['locus'],record['source_index'],position]
                    digests[panel].update(original.files.encode([group,tag]))
                    if feature is None:
                        count['outside_width']+=1
                    else:
                        pool,occurrences,base,exact=feature
                        if not pool:
                            count['no_pool']+=1
                        else:
                            key=matched.select_cell(width,occurrences,base,audit)
                            if key is None:
                                count['uncertain_edge']+=1
                            elif key not in CELLS:
                                count['outside_cells']+=1
                            else:
                                cells[panel][key].append((group,int(word in pool),base,exact))
                                count['eligible']+=1
                state.observe_word(word)
            memory.observe(word,position+1<len(tokens))
        budget()
    for panel,groups in counts.items():
        for row in groups.values():
            assert row['words']==row['familiar']+row['unfamiliar']
            assert row['unfamiliar']==sum(row[key] for key in ('outside_width','no_pool','uncertain_edge','outside_cells','eligible'))
        checkpoint(dict(stage='FROZEN_FIT_FORECAST_COMPLETE',panel=panel,
            words=sum(row['words'] for row in groups.values()),unfamiliar=sum(row['unfamiliar'] for row in groups.values())))
    return ({name:dict(value) for name,value in cells.items()},
            {name:dict(value) for name,value in counts.items()},
            {name:value.hexdigest() for name,value in digests.items()})


def compact(cells):
    result={}
    for panel,bycell in cells.items():
        rows=[]
        for key,cases in sorted(bycell.items()):
            groups=defaultdict(list)
            for case in cases:
                groups[case[0]].append(case)
            rows.append(dict(key=list(key),groups={group:dict(n=len(data),observed=sum(row[1] for row in data),
                expected=[fsum(row[mi+2] for row in data) for mi in range(2)]) for group,data in sorted(groups.items())}))
        result[panel]=rows
    return result


def assess(cells,audit=False,group_roster=()):
    keys,support=matched.matching.prior.common_support(cells)
    aggregates,summaries,sampling={},{},{}
    if all(row['passes'] for row in support.values()):
        for panel,bycell in cells.items():
            aggregates[panel]={model:matched.matching.aggregate({key:[(row[0],row[1],row[mi+2]) for row in bycell[key]]
                for key in keys},keys) for mi,model in enumerate(MODELS)}
        represented=set.union(*(set(row['BASE']) for row in aggregates.values()))
        assert not group_roster or represented<=set(group_roster)
        names=sorted(group_roster or represented)
        zero=dict(observed=0.,expected=0.,weight=0.,targets=0)
        weights={panel:np.array([aggregates[panel]['BASE'].get(group,zero)['weight'] for group in names]) for panel in PANELS}
        sampling,indices=matched.paired_indices(weights,2227000)
        if sampling['status']=='PASS':
            sampling.update(groups=names,indices=indices.tolist())
            quantile=matched.matching.original.train.prior.oracle.quantile if audit else np.quantile
            for panel in PANELS:
                summaries[panel]={}
                for model in MODELS:
                    data=[aggregates[panel][model].get(group,zero) for group in names]
                    residual=[row['observed']-row['expected'] for row in data]
                    w=weights[panel]
                    total=fsum(w)
                    draws=([fsum(residual[i] for i in draw)/fsum(w[i] for i in draw) for draw in indices] if audit else
                        (np.array(residual)[indices].sum(axis=1)/w[indices].sum(axis=1)).tolist())
                    mean=fsum(residual)/total
                    deletion=[(fsum(residual)-value)/(total-weight) for value,weight in zip(residual,w,strict=True)]
                    low,high=float(quantile(draws,.025)),float(quantile(draws,.975))
                    positive=mean>.01+1e-9 and min(deletion)>.01+1e-9 and low>1e-9
                    negative=mean<-.01-1e-9 and max(deletion)<-.01-1e-9 and high< -1e-9
                    equivalent=low>-.01+1e-9 and high<.01-1e-9 and min(deletion)>-.01+1e-9 and max(deletion)<.01-1e-9
                    status='POSITIVE' if positive else 'NEGATIVE' if negative else 'EQUIVALENT' if equivalent else 'OPEN'
                    summaries[panel][model]=dict(status=status,mean=mean,range=[low,high],deletion=[min(deletion),max(deletion)],
                        observed=fsum(row['observed'] for row in data)/total,predicted=fsum(row['expected'] for row in data)/total,
                        margin=.01,guard=1e-9)
    return dict(common_cells=[list(key) for key in keys],support=support,aggregates=aggregates,sampling=sampling,summaries=summaries)


def verdict(assessment):
    if not all(row['passes'] for row in assessment['support'].values()):
        return 'REUSED_UNASSESSABLE_RETURN_OVERLAP'
    if not assessment['summaries']:
        return 'REUSED_UNASSESSABLE_RETURN_RESAMPLING'
    statuses=[assessment['summaries'][panel]['EXACT']['status'] for panel in PANELS]
    if all(status=='NEGATIVE' for status in statuses):
        return 'REUSED_OVERPREDICTION_TRANSPORTED_ALL_FITS'
    if all(status=='EQUIVALENT' for status in statuses):
        return 'REUSED_RECALL_WITHIN_MARGIN_ALL_FITS'
    if all(status=='POSITIVE' for status in statuses):
        return 'REUSED_RETURN_SHORTFALL_ALL_FITS'
    return 'REUSED_OPEN_OR_MIXED_RETURN_CALIBRATION'
