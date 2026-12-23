"""Fixed recorded context slots, preserving missing/ineligible uncertainty."""
from copy import deepcopy

META=('page','folio_group','locus_type','locator')
def context_slot(target,index,view,record,eligibility,source):
    word=target['tokens'][index]
    d=dict(view=view,eligibility=deepcopy(eligibility),processed_source_row=deepcopy(source),
           record=deepcopy(record),token_at_original_index=None,target_positions=None,
           same_full_tokens=None,metadata_mismatch_fields=None)
    if source is None:
        if eligibility is not None or record is not None:raise ValueError('Context without source')
        d['status']='SOURCE_LOCUS_MISSING';return d
    if source['split']!='train':raise ValueError('Protected source')
    if eligibility is None:raise ValueError('Missing eligibility for recorded source')
    if not eligibility['eligible']:
        if record is not None:raise ValueError('Ineligible policy with retained record')
        d['status']='POLICY_INELIGIBLE';return d
    if record is None:raise ValueError('Eligible source missing derived record')
    if record['split']!='train' or record['view']!=view or record['locus_id']!=target['locus_id']:
        raise ValueError('Context membership mismatch')
    for k in ['page','folio_group','source_sha256','source_line_start','source_line_end']:
        if record[k]!=source[k]:raise ValueError('Derived/source metadata mismatch')
    ts=record['tokens'];d['target_positions']=[i for i,w in enumerate(ts) if w==word]
    d['same_full_tokens']=ts==target['tokens']
    d['metadata_mismatch_fields']=[k for k in META if record[k]!=target[k]]
    if index<len(ts):d['token_at_original_index']=ts[index]
    d['status']='FULL_LOCUS_MATCH' if d['same_full_tokens'] and not d['metadata_mismatch_fields'] else 'POSITION_MISSING' if index>=len(ts) else 'TOKEN_AGREEMENT_DIFFERENT_CONTEXT' if ts[index]==word else 'DIFFERENT_TOKEN'
    return d

def target_occurrences(records,types_by_view,split):
    result=[]
    for r in records:
        if r.get('view') not in types_by_view or r.get('split')!='train':continue
        if split[r['folio_group']]['split']!='train' or r['page'] not in split[r['folio_group']]['pages']:raise ValueError('TRAIN membership')
        for i,w in enumerate(r['tokens']):
            if w in types_by_view[r['view']]:result.append((r,i))
    keys=[(r['view'],r['locus_id'],i) for r,i in result]
    if len(keys)!=len(set(keys)):raise ValueError('Duplicate target occurrence')
    return sorted(result,key=lambda x:(x[0]['view'],x[0]['locus_id'],x[1]))

