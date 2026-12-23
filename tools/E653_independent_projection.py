"""Literal character-disposition audit; no adapter or old normalizer import."""
import unicodedata
def verify_projection(surface,start,result):
    kept=[];removed=[];unsupported=[];offset=start
    for c in surface:
        row=dict(character=c,start_byte=offset,end_byte=offset+len(c.encode('utf8')));offset=row['end_byte'];category=unicodedata.category(c);name=unicodedata.name(c,'')
        if ord(c)==1600:removed.append(dict(**row,reason='TATWEEL'))
        elif category[0]=='M' and name.find('ARABIC')>=0:removed.append(dict(**row,reason='ARABIC_COMBINING_MARK'))
        elif category[0]=='L' and name.find('ARABIC')>=0:kept.append(row)
        else:unsupported.append(row)
    expected=None if unsupported else ''.join(r['character'] for r in kept)
    status='UNSUPPORTED_SOURCE_WORD' if unsupported else ('ACCEPTED' if expected else 'EMPTY_PROJECTED_FORM')
    error='Unsupported character: '+repr(unsupported[0]['character']) if unsupported else None
    assert result==dict(view='AR_LETTERS',raw_text=surface,source_start_byte=start,source_end_byte=offset,
                       status=status,projected_word=expected,kept_source_characters=kept,
                       removed_source_characters=removed,unsupported_source_characters=unsupported,
                       transformation_error=error,original_source_unchanged=True,
                       no_extra_unicode_or_spelling_normalization=True)
    dispositions=sorted(kept+[dict(character=r['character'],start_byte=r['start_byte'],end_byte=r['end_byte']) for r in removed]+unsupported,key=lambda r:r['start_byte'])
    assert ''.join(r['character'] for r in dispositions)==surface
    return status,expected
