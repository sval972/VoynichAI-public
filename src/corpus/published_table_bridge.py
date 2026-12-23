"""Conservative source-cell association using exact global font/code identities."""
def glyph_key(g):return (tuple(g['font_object']),g['encoded_hex'])
def join_supplied_tables(transcription_pairs,key_rows):
    index={};unqualified_rows=[]
    for row in key_rows:
        if not row['label_verified']:unqualified_rows.append(row['row']);continue
        for g in row['glyph_candidates']:
            key=glyph_key(g)
            for value in row['value']['alternatives']:
                item=dict(kind=row['value']['kind'],value=value,key_row=row['row'],glyph_reference=g['source_reference'])
                if item not in index.setdefault(key,[]):index[key].append(item)
    names={}
    for pair in transcription_pairs:
        if pair['code_label'] and len(pair['glyph_candidates'])==1:names.setdefault(pair['code_label'],set()).add(glyph_key(pair['glyph_candidates'][0]))
    result=[];matched=set()
    for pair in transcription_pairs:
        gs=pair['glyph_candidates'];code=pair['code_label'];values=[]
        if not code and not gs:status='EMPTY_TABLE_PAIR'
        elif not code or len(gs)!=1 or pair['uncertified_label_or_glyph']:status='INCOMPLETE_OR_UNCERTIFIED_CELL'
        elif len(names[code])>1:status='AMBIGUOUS_CODE_GLYPH'
        elif glyph_key(gs[0]) not in index:status='UNMAPPED_PUBLISHED_KEY_GLYPH'
        else:status='RECONSTRUCTED_SUPPLIED_VALUES';values=index[glyph_key(gs[0])];matched.add(glyph_key(gs[0]))
        result.append(dict(source_pair=pair,status=status,supplied_values=values))
    return dict(entries=result,unmatched_key_glyphs=[dict(font_object=list(k[0]),encoded_hex=k[1],value_records=v) for k,v in sorted(index.items()) if k not in matched],unqualified_key_rows=unqualified_rows,source_font_objects_not_merged=True,no_answer_or_native_text_used=True,not_key_recovery_or_complete_decoder=True)
