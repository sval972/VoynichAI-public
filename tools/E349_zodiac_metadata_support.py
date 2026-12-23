"""Metadata grouping only; no corpus text, images or semantic labels."""
from collections import Counter

ALLOWED_FIELDS=set('codes effective_variables fold folio_group locus_id locus_type origins page page_header page_header_line page_variables source source_line source_sha256 split states transcriber'.split())

def qualified_rows(rows, split, folds):
    identities=set(); out=[]
    for r in rows:
        if set(r)-ALLOWED_FIELDS: raise ValueError('content-bearing or unknown metadata fields')
        if r['split']!='train' or split[r['folio_group']]['split']!='train': raise ValueError('TRAIN-only metadata required')
        if r['page'] not in split[r['folio_group']]['pages'] or r['fold']!=folds[r['folio_group']]: raise ValueError('original page/group/fold mismatch')
        identity=(r['source'],r['locus_id'],r['transcriber'])
        if identity in identities: raise ValueError('duplicate source/locus/transcriber row')
        identities.add(identity)
        if r['states']['I']=='known' and r['codes']['I']=='Z': out.append(r)
    return out

def source_support(rows, sources):
    out={}
    for source in sources:
        rs=[r for r in rows if r['source']==source]
        groups=sorted({r['folio_group'] for r in rs})
        out[source]=dict(loci=len(rs),pages=sorted({r['page'] for r in rs}),physical_groups=groups,locus_types=dict(sorted(Counter(r['locus_type'] for r in rs).items())),L_type_candidate_groups=sorted({r['folio_group'] for r in rs if r['locus_type'].startswith('L')}),fold_groups={str(f):sorted({r['folio_group'] for r in rs if r['fold']==f}) for f in range(5)})
    return out

def shared_support(rows, eligible):
    lookup={source:{} for source in ('ZL','IT')}
    for r in rows:
        if r['source'] in lookup:
            key=(r['page'],r['locus_id'],r['locus_type'])
            lookup[r['source']].setdefault(key,[]).append(r)
    keys=sorted(lookup['ZL'].keys()&lookup['IT'].keys()); records=[]
    for key in keys:
        rs=lookup['ZL'][key]+lookup['IT'][key]; groups={r['folio_group'] for r in rs}; folds={r['fold'] for r in rs}
        if len(groups)!=1 or len(folds)!=1: raise ValueError('shared locus group/fold mismatch')
        group=next(iter(groups))
        records.append(dict(page=key[0],locus_id=key[1],locus_type=key[2],physical_group=group,fold=next(iter(folds)),L_type_candidate=key[2].startswith('L'),E329_eligible=group in eligible,source_transcribers={s:sorted(r['transcriber'] or '' for r in lookup[s][key]) for s in ('ZL','IT')}))
    original=sorted({r['physical_group'] for r in records if r['L_type_candidate']})
    retained=sorted(set(original)&set(eligible))
    return records,dict(original_TRAIN_shared_L_groups=original,E329_eligible_shared_L_groups=retained,G2=len(original)>=2,G3=len(retained)>=2,all_shared_zodiac_loci=len(records))
