"""Operational label readiness; never modifies a witness or chooses a reading."""
ALLOWED_PAGES=('f71r','f71v','f72r1','f72r2','f72r3','f72v1','f72v2','f72v3')
def clear_single(row):
    if row['split']!='train' or row['page'] not in ALLOWED_PAGES or row['folio_group'] not in ('f71','f72'):
        raise ValueError('Unselected/protected input')
    reasons=[]
    if row['invalid_locus']: reasons.append('invalid_locus')
    if row['locator'] in ('=','~','&','/'): reasons.append('linked_locator')
    if row['locus_type']!='Lz': reasons.append('not_Lz')
    if row['flags']: reasons.append('parser_flags')
    if row['inline_annotations']: reasons.append('inline_annotation')
    if row['strict_tokens'] is None or len(row['strict_tokens'])!=1: reasons.append('not_one_strict_token')
    if row['boundaries']: reasons.append('has_boundary')
    return dict(clear_single=not reasons,reasons=reasons)

def paired_inventory(rows,expected):
    by={}
    for row in rows:
        clear_single(row)  # Selection is checked even for unscored circular records.
        key=(row['source_id'],row['locus_id'])
        if row['source_id'] not in ('ZL','IT') or row['transcriber'] not in ('',None) or key in by: raise ValueError('Source/transcriber duplicate or ambiguity')
        by[key]=row
    pairs=[]
    for meta in expected:
        key=meta['locus_id']; z=by[('ZL',key)]; i=by[('IT',key)]
        if any(r['page']!=meta['page'] or r['folio_group']!=meta['physical_group'] or r['locus_type']!=meta['locus_type'] for r in (z,i)):
            raise ValueError('Metadata role or ownership mismatch')
        if meta['locus_type']!='Lz': continue
        zr=clear_single(z); ir=clear_single(i); both=zr['clear_single'] and ir['clear_single']
        equal=z['text_without_comments']==i['text_without_comments']
        category='clear_equal' if both and equal else ('clear_disagree' if both else 'not_both_clear_single')
        pairs.append(dict(locus_id=key,page=meta['page'],physical_group=meta['physical_group'],ZL_raw_text=z['raw_text'],IT_raw_text=i['raw_text'],ZL_literal=z['text_without_comments'],IT_literal=i['text_without_comments'],ZL_readiness=zr,IT_readiness=ir,both_clear_single=both,literal_equal=equal,clear_equal=both and equal,category=category))
    if set(by)!={(s,m['locus_id']) for m in expected for s in ('ZL','IT')}: raise ValueError('Unexpected or missing selected locus')
    return pairs
