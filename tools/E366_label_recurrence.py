"""Exact source-preserving fixed-label recurrence; no name or unit inference."""
from collections import Counter

TARGETS=('oteos','arar')

def hits(row):
    if row['split']!='train':raise ValueError('Protected input')
    seg=row['segments'];out=[]
    qualified=row['strict_tokens'] is not None and bool(row['strict_tokens']) and not row['flags'] and not row['invalid_locus'] and all(b=='certain' for b in row['boundaries'])
    reasons=list(row['flags'])
    if row['strict_tokens'] is None or not row['strict_tokens']:reasons.append('no_plain_strict_tokens')
    if row['invalid_locus']:reasons.append('invalid_locus')
    if any(b!='certain' for b in row['boundaries']):reasons.append('uncertain_boundary')
    for i,s in enumerate(seg):
        kinds=([s] if s in TARGETS else [])
        if seg[i:i+2]==list(TARGETS):kinds.append('complete_pair')
        for kind in kinds:
            out.append(dict(source_id=row['source_id'],locus_id=row['locus_id'],page=row['page'],physical_group=row['folio_group'],locus_type=row['locus_type'],locator=row['locator'],segment_index=i,kind=kind,qualified=qualified,reasons=sorted(set(reasons)),literal=row['text_without_comments'],raw_text=row['raw_text'],source_line_start=row['source_line_start'],source_line_end=row['source_line_end'],boundaries=row['boundaries'],inline_annotations=row['inline_annotations']))
    return out

def corroborated(all_hits):
    by={}
    for h in all_hits:
        key=(h['locus_id'],h['segment_index'],h['kind']);d=by.setdefault(key,{})
        if h['source_id'] in d:raise ValueError('Duplicate source hit')
        d[h['source_id']]=h
    out=[]
    for key,d in sorted(by.items()):
        a=d.get('ZL');b=d.get('IT');ok=bool(a and b and a['qualified'] and b['qualified'] and a['literal']==b['literal'] and a['locus_type']==b['locus_type'])
        out.append(dict(locus_id=key[0],segment_index=key[1],kind=key[2],physical_group=(a or b)['physical_group'],corroborated=ok,whole_locus_literal_equal=bool(a and b and a['literal']==b['literal']),ZL=a,IT=b))
    return out

def summarize(all_hits,pairs):
    kinds=('complete_pair','oteos','arar');sources=('ZL','IT')
    individual={s:{k:dict(candidate_hits=sum(h['source_id']==s and h['kind']==k for h in all_hits),qualified_hits=sum(h['source_id']==s and h['kind']==k and h['qualified'] for h in all_hits),qualified_groups=sorted({h['physical_group'] for h in all_hits if h['source_id']==s and h['kind']==k and h['qualified']}),qualified_locus_types=dict(sorted(Counter(h['locus_type'] for h in all_hits if h['source_id']==s and h['kind']==k and h['qualified']).items()))) for k in kinds} for s in sources}
    shared={k:dict(candidate_positions=sum(p['kind']==k for p in pairs),corroborated_positions=sum(p['kind']==k and p['corroborated'] for p in pairs),corroborated_groups=sorted({p['physical_group'] for p in pairs if p['kind']==k and p['corroborated']})) for k in kinds}
    return dict(individual=individual,shared=shared,no_semantic_or_phonetic_assignment=True,whole_locus_rule_is_conservative=True)
