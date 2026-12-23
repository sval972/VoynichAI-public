"""Rebuild the new ten-panel statistics without reopening original inputs."""
from collections import defaultdict
from math import fsum
from pathlib import Path
import json
import sys
import time

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2227 as run
from tools.E2226_verify import quantile


def rebuild(result,sealed):
    panels=run.study.PANELS
    assert set(result['cells'])==set(panels)
    roster=result['group_roster']
    assert len(roster)==len(set(roster))==17
    book={panel:{tuple(row['key']):row['groups'] for row in result['cells'][panel]} for panel in panels}
    common=sorted(key for key in set.intersection(*(set(data) for data in book.values()))
        if all(sum(row['n'] for row in data[key].values())>=5 for data in book.values()))
    assert set(common)<=set(run.study.CELLS)
    support,aggregates={},{}
    maximum=[0.,'']
    for panel,data in book.items():
        assert all(set(entries)<=set(roster) for entries in data.values())
        targets=sum(row['n'] for key in common for row in data[key].values())
        groups={group for key in common for group in data[key]}
        support[panel]=dict(targets=targets,groups=len(groups),
            eligible=sum(row['n'] for entries in data.values() for row in entries.values()),
            passes=len(common)>=6 and targets>=150 and len(groups)>=10)
        counts=result['counts'][panel]
        assert set(counts)==set(roster)
        assert support[panel]['eligible']==sum(row['eligible'] for row in counts.values())
        view,fold=panel.split('/fit')
        weights=sealed['views'][view][fold]['weights']
        assert weights[1]==0
        for row in counts.values():
            assert row['words']==row['familiar']+row['unfamiliar']
            assert row['unfamiliar']==sum(row[k] for k in ('outside_width','no_pool','uncertain_edge','outside_cells','eligible'))
        for entries in data.values():
            for row in entries.values():
                assert 0<=row['observed']<=row['n']
                assert all(0<=value<=row['n']+1e-8 for value in row['expected'])
                assert abs(row['expected'][1]-(weights[2]*row['n']+weights[0]*row['expected'][0]))<1e-8
    assessment=result['assessment']
    assert assessment['common_cells']==[list(key) for key in common]
    maximum=run.compare(support,assessment['support'],'support',maximum)
    if not all(row['passes'] for row in support.values()):
        assert assessment['aggregates']==assessment['summaries']==assessment['sampling']=={}
        assert result['outcome']=='REUSED_UNASSESSABLE_RETURN_OVERLAP'
        return dict(status='PASS',common_cells=len(common),support_gate=False,
            matched_targets=sum(row['targets'] for row in support.values()),maximum_delta=maximum[0])
    for panel,data in book.items():
        aggregates[panel]={}
        for mi,model in enumerate(run.study.MODELS):
            pieces=defaultdict(lambda:dict(observed=[],expected=[],weight=[],targets=0))
            for key in common:
                count=sum(row['n'] for row in data[key].values())
                for group,row in data[key].items():
                    pieces[group]['observed'].append(row['observed']/count)
                    pieces[group]['expected'].append(row['expected'][mi]/count)
                    pieces[group]['weight'].append(row['n']/count)
                    pieces[group]['targets']+=row['n']
            aggregates[panel][model]={group:dict(observed=fsum(row['observed']),expected=fsum(row['expected']),
                weight=fsum(row['weight']),targets=row['targets']) for group,row in sorted(pieces.items())}
    maximum=run.compare(aggregates,assessment['aggregates'],'aggregates',maximum)
    names=sorted(roster)
    zero=dict(observed=0.,expected=0.,weight=0.,targets=0)
    candidates=np.random.Generator(np.random.PCG64(2227000)).integers(0,17,size=(20000,17)).tolist()
    accepted=[]
    attempts=0
    for draw in candidates:
        attempts+=1
        if all(fsum(aggregates[panel]['BASE'].get(names[index],zero)['weight'] for index in draw)>0 for panel in panels):
            accepted.append(draw)
        if len(accepted)==2000:
            break
    sampling=assessment['sampling']
    if len(accepted)<2000:
        assert sampling['status']!='PASS' and sampling['valid_draws']==len(accepted)
        assert assessment['summaries']=={} and result['outcome']=='REUSED_UNASSESSABLE_RETURN_RESAMPLING'
        return dict(status='PASS',support_gate=True,resampling_gate=False,maximum_delta=maximum[0])
    assert sampling['status']=='PASS' and sampling['groups']==names and sampling['indices']==accepted
    assert sampling['attempts']==attempts and sampling['rejected']==attempts-2000
    summaries={}
    for panel in panels:
        summaries[panel]={}
        for model in run.study.MODELS:
            rows=[aggregates[panel][model].get(name,zero) for name in names]
            weights=[row['weight'] for row in rows]
            residual=[row['observed']-row['expected'] for row in rows]
            total=fsum(weights)
            draws=[fsum(residual[i] for i in draw)/fsum(weights[i] for i in draw) for draw in accepted]
            mean=fsum(residual)/total
            deletion=[(fsum(residual)-value)/(total-weight) for value,weight in zip(residual,weights,strict=True)]
            low,high=quantile(draws,.025),quantile(draws,.975)
            positive=mean>.010000001 and min(deletion)>.010000001 and low>1e-9
            negative=mean<-.010000001 and max(deletion)<-.010000001 and high< -1e-9
            equivalent=low>-.009999999 and high<.009999999 and min(deletion)>-.009999999 and max(deletion)<.009999999
            status='POSITIVE' if positive else 'NEGATIVE' if negative else 'EQUIVALENT' if equivalent else 'OPEN'
            summaries[panel][model]=dict(status=status,mean=mean,range=[low,high],deletion=[min(deletion),max(deletion)],
                observed=fsum(row['observed'] for row in rows)/total,
                predicted=fsum(row['expected'] for row in rows)/total,margin=.01,guard=1e-9)
    maximum=run.compare(summaries,assessment['summaries'],'summary',maximum)
    statuses=[summaries[panel]['EXACT']['status'] for panel in panels]
    outcome='REUSED_OPEN_OR_MIXED_RETURN_CALIBRATION'
    if set(statuses)=={'NEGATIVE'}:
        outcome='REUSED_OVERPREDICTION_TRANSPORTED_ALL_FITS'
    if set(statuses)=={'POSITIVE'}:
        outcome='REUSED_RETURN_SHORTFALL_ALL_FITS'
    if set(statuses)=={'EQUIVALENT'}:
        outcome='REUSED_RECALL_WITHIN_MARGIN_ALL_FITS'
    assert result['outcome']==outcome
    return dict(status='PASS',common_cells=len(common),support_gate=True,resampling_gate=True,
        matched_targets=sum(row['targets'] for row in support.values()),maximum_delta=maximum[0])


def verify(directory,owned=False):
    started=time.monotonic()
    receipts={phase:run.load(directory+'/'+phase+'_complete.json') for phase in ('producer','auditor')}
    assert receipts['producer']['status']=='COMPLETE' and receipts['auditor']['status']=='AUDIT_PASS'
    assert receipts['producer']['freeze_commit']==receipts['auditor']['freeze_commit']
    for receipt in receipts.values():
        assert all(run.files.digest(ROOT/path)==digest for path,digest in receipt['outputs'].items())
    p=receipts['producer']
    main=directory+'/producer.json.gz'
    seal=directory+'/producer_train_models.json.gz'
    result=run.read_archive(main,p['outputs'][main],run.MAIN_BYTES)
    sealed=run.read_archive(seal,p['outputs'][seal],run.SEAL_BYTES)
    assert result['role']==run.TAG and result['independent_confirmation'] is False
    assert result['global_model_parameters_changed']==result['new_rates']==result['new_generations']==0
    proof=rebuild(result,sealed)
    for phase in ('producer','auditor'):
        journal=[json.loads(row) for row in (ROOT/directory/(phase+'_source_journal.jsonl')).read_text().splitlines()]
        assert [row['path'] for row in journal]==receipts[phase]['sources_consumed']
        assert len(journal)==len({row['path'] for row in journal})==4
        assert all(row['role']==run.TAG for row in journal[2:])
        progress=[json.loads(row) for row in (ROOT/directory/(phase+'_progress.jsonl')).read_text().splitlines()]
        assert progress[0]['stage']=='ALL_TRAIN_MODELS_SEALED'
        assert run.load(directory+'/'+phase+'_train_seal.json')['sealed_before_any_protected_read'] is True
    proof.update(owned=owned,seconds=time.monotonic()-started,original_source_admissions=0,
        original_probability_integration_reused=True,group_cell_weights_and_shared_resampling_rebuilt=True,
        fitting_rosters_rates_priors_sealed_before_query=True,query_spelling_copied=False)
    assert proof['seconds']<run.HARD_SECONDS and run.files.working_set()<768*1024**2
    run.write(directory+'/independent_verification.json',proof)
    return proof


if __name__=='__main__':
    print(json.dumps(verify(sys.argv[1],'--owned' in sys.argv)))
