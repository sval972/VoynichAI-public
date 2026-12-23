"""Direct documentary-alias extension of previously unmapped source cells only."""
from copy import deepcopy
from src.corpus.font_outline_identity import classify
def unit_key(g):return tuple(g['font_object']),g['encoded_hex']
def extend_unmapped(base,key_rows,aliases,units):
    by={unit_key(u):u for u in units};edges=[]
    for i,proof in enumerate(aliases):
        a=unit_key(proof['a']);b=unit_key(proof['b'])
        if proof['status']!='QUALIFIED_IDENTICAL_PROGRAM_OUTLINE_METRICS' or a not in by or b not in by or a[0]==b[0] or classify(by[a],by[b])!='QUALIFIED_IDENTICAL_PROGRAM_OUTLINE_METRICS':raise ValueError('Unqualified nonempty cross-font documentary alias')
        edges.append((a,b,i))
    targets={}
    for row in key_rows:
        if not row['label_verified']:continue
        for glyph in row['glyph_candidates']:
            for value in row['value']['alternatives']:targets.setdefault(unit_key(glyph),[]).append(dict(kind=row['value']['kind'],value=value,key_row=row['row'],glyph_reference=glyph['source_reference']))
    result=deepcopy(base);changed=[];used=set()
    for entry in result['entries']:
        if entry['status']!='UNMAPPED_PUBLISHED_KEY_GLYPH':continue
        pair=entry['source_pair']
        if len(pair['glyph_candidates'])!=1 or pair['uncertified_label_or_glyph']:continue
        source=unit_key(pair['glyph_candidates'][0]);values=[]
        for a,b,pi in edges:
            other=b if source==a else a if source==b else None
            if other is None:continue
            for value in targets.get(other,[]):
                item=dict(value,documentary_alias_indices=[pi])
                if item not in values:values.append(item);used.add(other)
        if values:entry['status']='RECONSTRUCTED_SUPPLIED_VALUES';entry['supplied_values']=values;changed.append(pair['pair_id'])
    result['unmatched_key_glyphs']=[g for g in result['unmatched_key_glyphs'] if unit_key(g) not in used];result['documentary_alias_proofs']=deepcopy(aliases);result['changed_source_pair_ids']=changed;result['extension_policy']='DIRECT_QUALIFIED_ALIAS_PREVIOUSLY_UNMAPPED_ONLY';result['no_transitive_or_global_font_merge']=True
    return result
