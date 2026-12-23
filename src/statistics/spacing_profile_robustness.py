"""Prospective matched VARIABLE TRAIN frame, frozen query group folds only."""
from collections import Counter
POLICIES=('uncertain-split-v1','uncertain-join-v1')

def frame(records,members,scope,split):
    by={p:{} for p in POLICIES};n=0
    for i,r in enumerate(records):
        if r['split']!='train' or split[r['folio_group']]['split']!='train' or r['page'] not in split[r['folio_group']]['pages']:raise ValueError('TRAIN-only E030 source')
        n+=1
        if r['view'] not in ['ZL|'+p for p in POLICIES]:continue
        p=r['view'].split('|')[1];locus=r['locus_id']
        if locus in by[p]:raise ValueError('Duplicate source view/locus')
        by[p][locus]=(i,r)
    ms=[members['ZL|'+p+'|spacing_matched'] for p in POLICIES]
    if ms[0]!=ms[1]:raise ValueError('Original matched cohorts disagree')
    selected=[];excluded=[]
    for locus in ms[0]:
        pair=[by[p][locus] for p in POLICIES];a,b=[r for i,r in pair]
        if a['folio_group']!=b['folio_group'] or a['page']!=b['page'] or ''.join(a['tokens'])!=''.join(b['tokens']):raise ValueError('Inconsistent matched identity/underlying glyphstream')
        group=a['folio_group'];reason='GROUP_OUTSIDE_ORIGINAL_QUERY_FRAME' if group not in scope['group_folds'] else 'IDENTICAL_TOKENIZATION' if a['tokens']==b['tokens'] else None
        if reason:excluded.append(dict(locus=locus,group=group,reason=reason,source_indices=[i for i,r in pair]));continue
        f=scope['group_folds'][group]
        if group in scope['fit_groups'][str(f)]:raise ValueError('Query group entered model fit')
        for i,r in pair:
            if not 3<=len(r['tokens'])<=64 or any(not w or set(w)-set(scope['alphabet']) for w in r['tokens']):raise ValueError('Unrepresented original target')
        selected.append(dict(locus=locus,group=group,page=a['page'],fold=f,policies={p:dict(source_index=i,tokens=r['tokens']) for p,(i,r) in zip(POLICIES,pair)}))
    groups=Counter(r['group'] for r in selected);folds=sorted({r['fold'] for r in selected});ready=dict(source_records=n,matched=len(ms[0]),variable_pairs=len(selected),groups=len(groups),folds=folds,group_lines=dict(sorted(groups.items())),ready=len(selected)>=100 and len(groups)>=10 and len(folds)>=3)
    return selected,excluded,ready
