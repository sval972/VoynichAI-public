"""Exact all-locus triple uniqueness, no fuzzy alignment or source merging."""
from collections import defaultdict
META=('page','folio_group','locus_type','locator')
def compare_neighborhoods(source,other):
    if source['split']!='train' or other is not None and other['split']!='train':raise ValueError('Protected source')
    if len(source['segments'])!=len(source['eligible']):raise ValueError('Malformed eligibility')
    if other is not None and len(other['segments'])!=len(other['eligible']):raise ValueError('Malformed other eligibility')
    def index(r):
        d=defaultdict(list)
        if r is not None:
            for i in range(1,len(r['segments'])-1):d[tuple(r['segments'][i-1:i+2])].append(i)
        return d
    own=index(source);counter=index(other);mismatch=[] if other is None else [k for k in META if source[k]!=other[k]]
    rows=[]
    for i in range(1,len(source['segments'])-1):
        if not all(source['eligible'][i-1:i+2]):continue
        triple=tuple(source['segments'][i-1:i+2]);a=own[triple];b=counter.get(triple,[]);be=[j for j in b if all(other['eligible'][j-1:j+2])]
        if other is None:status='OTHER_LOCUS_MISSING'
        elif mismatch:status='METADATA_MISMATCH'
        elif len(a)>1 and len(b)>1:status='BOTH_AMBIGUOUS'
        elif len(a)>1:status='SELF_AMBIGUOUS'
        elif len(b)>1:status='OTHER_AMBIGUOUS'
        elif not b:status='KEY_NOT_FOUND'
        elif not be:status='OTHER_WINDOW_INELIGIBLE'
        else:status='RECIPROCAL_UNIQUE_NEIGHBORHOOD_MATCH'
        rows.append(dict(center_index=i,word=triple[1],triple=list(triple),self_all_positions=a,other_all_positions=b,other_eligible_positions=be,metadata_mismatch_fields=mismatch,status=status,other_center_index=b[0] if status=='RECIPROCAL_UNIQUE_NEIGHBORHOOD_MATCH' else None))
    return rows
