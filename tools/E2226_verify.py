"""Rebuild support, fixed-cell aggregates and paired calibration from new output."""
from collections import defaultdict
from math import fsum
from pathlib import Path
import json
import sys
import time

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2226 as run


def quantile(values,p):
    ordered=sorted(values)
    position=(len(values)-1)*p
    lower=int(position)
    fraction=position-lower
    return ordered[lower]+fraction*(ordered[min(lower+1,len(ordered)-1)]-ordered[lower])


def rebuild(result):
    views=run.study.VIEWS
    byview={view:{tuple(row['key']):row['groups'] for row in result['cells'][view]} for view in views}
    common=sorted(key for key in set.intersection(*(set(data) for data in byview.values()))
                  if all(sum(row['n'] for row in data[key].values())>=5 for data in byview.values()))
    assert [list(key) for key in common]==result['common_cells']
    support={}
    for view,data in byview.items():
        selected=sum(row['n'] for key in common for row in data[key].values())
        groups={group for key in common for group in data[key]}
        eligible=sum(row['n'] for entries in data.values() for row in entries.values())
        old=result['support'][view]
        assert old['all_unknown']==old['no_pool']+old['uncertain_mass_edge']+eligible
        support[view]=dict(targets=selected,groups=len(groups),eligible=eligible,
            passes=len(common)>=6 and selected>=150 and len(groups)>=10,
            all_unknown=old['all_unknown'],no_pool=old['no_pool'],uncertain_mass_edge=old['uncertain_mass_edge'],
            unmatched=eligible-selected)
    maximum=run.compare(support,result['support'],'support')
    groups={}
    if not all(row['passes'] for row in support.values()):
        assert result['group_aggregates']==result['resampling']==result['summaries']=={}
        assert result['outcome']=='UNASSESSABLE_CURRENT_RECALL_OVERLAP'
        return dict(status='PASS',common_cells=len(common),matched_targets=sum(row['targets'] for row in support.values()),
                    support_gate=False,maximum_delta=maximum[0])
    for view,data in byview.items():
        groups[view]={}
        for mi,model in enumerate(run.study.MODELS):
            pieces=defaultdict(lambda:dict(observed=[],expected=[],weight=[],targets=0))
            for key in common:
                count=sum(row['n'] for row in data[key].values())
                for group,row in data[key].items():
                    pieces[group]['observed'].append(row['observed']/count)
                    pieces[group]['expected'].append(row['expected'][mi]/count)
                    pieces[group]['weight'].append(row['n']/count)
                    pieces[group]['targets']+=row['n']
            groups[view][model]={group:dict(observed=fsum(row['observed']),expected=fsum(row['expected']),
                weight=fsum(row['weight']),targets=row['targets']) for group,row in sorted(pieces.items())}
    maximum=run.compare(groups,result['group_aggregates'],'group_aggregates',maximum)
    summaries={}
    resampling_failed=False
    zero=dict(observed=0.,expected=0.,weight=0.,targets=0)
    for ci,pair in enumerate((views[:2],views[2:])):
        packet=result['resampling']['native' if ci==0 else 'readable']
        names=sorted(set.union(*(set(groups[view]['BASE']) for view in pair)))
        proposed=np.random.Generator(np.random.PCG64(2226000+ci)).integers(0,len(names),size=(20000,len(names))).tolist()
        accepted=[]
        attempts=0
        for draw in proposed:
            attempts+=1
            if all(fsum(groups[view]['BASE'].get(names[index],zero)['weight'] for index in draw)>0 for view in pair):
                accepted.append(draw)
            if len(accepted)==2000:
                break
        if packet['status']!='PASS':
            assert len(accepted)<2000 and packet['valid_draws']==len(accepted) and packet['attempts']==20000
            resampling_failed=True
            continue
        assert names==packet['groups']
        assert packet['indices']==accepted and packet['attempts']==attempts and packet['rejected']==attempts-2000
        for view in pair:
            summaries[view]={}
            for model in run.study.MODELS:
                rows=[groups[view][model].get(name,zero) for name in names]
                obs=fsum(row['observed'] for row in rows)
                expected=fsum(row['expected'] for row in rows)
                weight=fsum(row['weight'] for row in rows)
                residual=[row['observed']-row['expected'] for row in rows]
                draws=[fsum(residual[i] for i in draw)/fsum(rows[i]['weight'] for i in draw) for draw in accepted]
                mean=fsum(residual)/weight
                deletion=[(fsum(residual)-residual[i])/(weight-row['weight']) for i,row in enumerate(rows)]
                low,high=quantile(draws,.025),quantile(draws,.975)
                positive=mean>.010000001 and min(deletion)>.010000001 and low>1e-9
                negative=mean<-.010000001 and max(deletion)<-.010000001 and high< -1e-9
                equivalent=low>-.009999999 and high<.009999999 and min(deletion)>-.009999999 and max(deletion)<.009999999
                status='POSITIVE' if positive else 'NEGATIVE' if negative else 'EQUIVALENT' if equivalent else 'OPEN'
                summaries[view][model]=dict(status=status,mean=mean,range=[low,high],deletion=[min(deletion),max(deletion)],
                    observed=obs/weight,predicted=expected/weight,margin=.01,guard=1e-9)
        maximum=run.compare({view:summaries[view] for view in pair},packet['summaries'],'resample_summary',maximum)
    if resampling_failed:
        assert result['summaries']=={} and result['outcome']=='UNASSESSABLE_RESAMPLING_SUPPORT'
        return dict(status='PASS',common_cells=len(common),matched_targets=sum(row['targets'] for row in support.values()),
                    support_gate=True,resampling_gate=False,maximum_delta=maximum[0])
    maximum=run.compare(summaries,result['summaries'],'summary',maximum)
    statuses=[summaries[view]['EXACT']['status'] for view in views[:2]]
    wanted={('NEGATIVE','NEGATIVE'):'LEARNED_RECALL_OVERPREDICTS_UNFAMILIAR_RETURNS',
        ('POSITIVE','POSITIVE'):'LEARNED_RECALL_UNDERPREDICTS_UNFAMILIAR_RETURNS',
        ('EQUIVALENT','EQUIVALENT'):'LEARNED_RECALL_WITHIN_RETURN_MARGIN'}.get(tuple(statuses),'OPEN_OR_MIXED_CURRENT_RECALL')
    assert result['outcome']==wanted
    return dict(status='PASS',common_cells=len(common),matched_targets=sum(row['targets'] for row in support.values()),
                support_gate=True,maximum_delta=maximum[0])


def verify(directory,owned=False):
    started=time.monotonic()
    receipts={phase:run.load(directory+'/'+phase+'_complete.json') for phase in ('producer','auditor')}
    assert receipts['producer']['status']=='COMPLETE' and receipts['auditor']['status']=='AUDIT_PASS'
    assert receipts['producer']['freeze_commit']==receipts['auditor']['freeze_commit']
    for receipt in receipts.values():
        assert all(run.files.digest(ROOT/path)==expected for path,expected in receipt['outputs'].items())
    path=directory+'/producer.json.gz'
    result=run.read_archive(path,receipts['producer']['outputs'][path],run.MAIN_BYTES)
    proof=rebuild(result)
    proof.update(owned=owned,seconds=time.monotonic()-started,original_input_admissions=0,
        inherited_probability_masses_not_recomputed=True,group_cell_weights_and_bootstrap_rebuilt=True)
    assert proof['seconds']<run.HARD_SECONDS and run.files.working_set()<768*1024**2
    run.write(directory+'/independent_verification.json',proof)
    return proof


if __name__=='__main__':
    print(json.dumps(verify(sys.argv[1],'--owned' in sys.argv)))
