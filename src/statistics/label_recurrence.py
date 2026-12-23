"""Exact literal occurrence census over explicitly supplied TRAIN projections."""
from collections import defaultdict

REGIONS=('OWN_PAGE','OTHER_FACE','OTHER_TRAIN')
def region(label,target):
    if label['page']==target['page']:return 'OWN_PAGE'
    if label['folio_group']==target['folio_group']:return 'OTHER_FACE'
    return 'OTHER_TRAIN'

def count_recurrence(labels,targets):
    if len({l['locus_id'] for l in labels})!=len(labels):raise ValueError('Duplicate label identity')
    for label in labels:
        if label['split']!='train' or label['role'] not in ('Lf','Lp') or not label['word']:raise ValueError('Unselected/protected label')
    indices=defaultdict(lambda:defaultdict(list));views=sorted(targets)
    for view,rows in targets.items():
        if len({r['locus_id'] for r in rows})!=len(rows):raise ValueError('Duplicate target locus')
        for i,row in enumerate(rows):
            if row['split']!='train' or row['role'] not in ('P0','P1') or not row['tokens']:raise ValueError('Unselected/protected target')
            for j,word in enumerate(row['tokens']):
                if not isinstance(word,str) or not word:raise ValueError('Empty target token')
                indices[view][word].append((i,j))
    records=[];hits=[]
    for label in labels:
        for view in views:
            opportunities={k:dict(loci=0,tokens=0,pages=set(),groups=set()) for k in REGIONS}
            for t in targets[view]:
                a=opportunities[region(label,t)];a['loci']+=1;a['tokens']+=len(t['tokens']);a['pages'].add(t['page']);a['groups'].add(t['folio_group'])
            buckets={k:[] for k in REGIONS}
            for i,j in indices[view].get(label['word'],[]):
                target=targets[view][i];area=region(label,target);buckets[area].append(len(hits))
                hits.append(dict(label_locus=label['locus_id'],word=label['word'],view=view,region=area,target_index=i,target_locus=target['locus_id'],target_page=target['page'],target_group=target['folio_group'],token_index=j,source_indices=target['source_indices']))
            data={k:dict(hits=len(buckets[k]),hit_indices=buckets[k],opportunities=dict(loci=opportunities[k]['loci'],tokens=opportunities[k]['tokens'],pages=sorted(opportunities[k]['pages']),groups=sorted(opportunities[k]['groups']))) for k in REGIONS}
            records.append(dict(label_locus=label['locus_id'],label_page=label['page'],label_group=label['folio_group'],word=label['word'],view=view,regions=data,total_hits=sum(len(v) for v in buckets.values())))
    summaries={}
    for view in views:
        rr=[r for r in records if r['view']==view]
        areas={k:dict(label_rows_with_hit=sum(r['regions'][k]['hits']>0 for r in rr),distinct_label_spellings_with_hit=len({r['word'] for r in rr if r['regions'][k]['hits']}),label_weighted_matching_occurrences=sum(r['regions'][k]['hits'] for r in rr),unique_matching_target_occurrences=len({(h['target_index'],h['token_index']) for h in hits if h['view']==view and h['region']==k})) for k in REGIONS}
        summaries[view]=dict(target_loci=len(targets[view]),target_tokens=sum(len(t['tokens']) for t in targets[view]),target_pages=len({t['page'] for t in targets[view]}),target_groups=len({t['folio_group'] for t in targets[view]}),label_rows_with_any_hit=sum(r['total_hits']>0 for r in rr),distinct_label_spellings_with_any_hit=len({r['word'] for r in rr if r['total_hits']}),regions=areas)
    return dict(records=records,hits=hits,summary=dict(label_rows=len(labels),distinct_label_spellings=len({l['word'] for l in labels}),views=summaries,
        R1_all_own_page_paired=all(r['regions']['OWN_PAGE']['hits']>0 for r in records if r['view']=='PAIRED_EQUAL'),
        R2_all_anywhere_each_witness=all(r['total_hits']>0 for r in records if r['view'] in ('ZL_PLAIN','IT_PLAIN')),
        uncertainty='Literal source occurrences only; no independent samples, semantic or physical-name claim.'))
