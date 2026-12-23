"""Direct source-value lookup audit, without producer extension/classifier."""
from copy import deepcopy
def gid(g):return tuple(g['font_object']),g['encoded_hex']
def verify(base,rows,aliases,units,result,error=None):
    by={gid(u):u for u in units};valid=True
    for proof in aliases:
        a=by.get(gid(proof['a']));b=by.get(gid(proof['b']))
        if a is None or b is None:valid=False;break
        x=a['canonical'];y=b['canonical']
        if proof['status']!='QUALIFIED_IDENTICAL_PROGRAM_OUTLINE_METRICS' or a['font_object']==b['font_object'] or a['mapping']['status']!='QUALIFIED' or b['mapping']['status']!='QUALIFIED' or x is None or y is None or not x['nonempty'] or not y['nonempty'] or any(x[k]!=y[k] for k in ['commands','advance','left_side_bearing','pdf_width']):valid=False;break
    if not valid:assert result is None and error is not None;return 'REJECTED_UNQUALIFIED_PROOF'
    assert result is not None and error is None;changed=[];matched=set()
    assert len(base['entries'])==len(result['entries'])
    for old,new in zip(base['entries'],result['entries'],strict=True):
        assert old['source_pair']==new['source_pair']
        if old['status']!='UNMAPPED_PUBLISHED_KEY_GLYPH':assert old==new;continue
        gs=old['source_pair']['glyph_candidates'];values=[]
        if len(gs)==1 and not old['source_pair']['uncertified_label_or_glyph']:
            source=gid(gs[0])
            for pi,proof in enumerate(aliases):
                endpoints=[gid(proof['a']),gid(proof['b'])]
                if source not in endpoints:continue
                other=endpoints[1-endpoints.index(source)]
                for row in rows:
                    if not row['label_verified']:continue
                    for glyph in row['glyph_candidates']:
                        if gid(glyph)!=other:continue
                        for v in row['value']['alternatives']:
                            record=dict(kind=row['value']['kind'],value=v,key_row=row['row'],glyph_reference=glyph['source_reference'],documentary_alias_indices=[pi])
                            if record not in values:values.append(record);matched.add(other)
        expected=deepcopy(old)
        if values:expected['status']='RECONSTRUCTED_SUPPLIED_VALUES';expected['supplied_values']=values;changed.append(old['source_pair']['pair_id'])
        assert new==expected
    assert result['changed_source_pair_ids']==changed and result['unqualified_key_rows']==base['unqualified_key_rows'];assert result['documentary_alias_proofs']==aliases;assert result['unmatched_key_glyphs']==[g for g in base['unmatched_key_glyphs'] if gid(g) not in matched]
    return 'EXTENDED' if changed else 'UNCHANGED'
