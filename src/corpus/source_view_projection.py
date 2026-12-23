"""Explicit provenance adapter around the unchanged E055 token transformation."""
import unicodedata
from src.corpus.control_views import normalize

def project_ar_letters(surface,start_byte=0):
    if type(surface) is not str or type(start_byte) is not int or start_byte<0:raise ValueError('Literal source string/byte offset required')
    surface.encode('utf8',errors='strict');cursor=start_byte;kept=[];removed=[];unsupported=[]
    for c in surface:
        end=cursor+len(c.encode('utf8'));row=dict(character=c,start_byte=cursor,end_byte=end);category=unicodedata.category(c);name=unicodedata.name(c,'')
        if c=='\u0640':removed.append(dict(**row,reason='TATWEEL'))
        elif category.startswith('M') and 'ARABIC' in name:removed.append(dict(**row,reason='ARABIC_COMBINING_MARK'))
        elif category.startswith('L') and 'ARABIC' in name:kept.append(row)
        else:unsupported.append(row)
        cursor=end
    try:word=normalize(surface,'Arabic')['AR_LETTERS'];error=None
    except ValueError as e:word=None;error=str(e)
    if unsupported:
        assert word is None and error is not None;status='UNSUPPORTED_SOURCE_WORD'
    else:
        assert word==''.join(r['character'] for r in kept) and error is None;status='ACCEPTED' if word else 'EMPTY_PROJECTED_FORM'
    return dict(view='AR_LETTERS',raw_text=surface,source_start_byte=start_byte,source_end_byte=cursor,
                status=status,projected_word=word,kept_source_characters=kept,
                removed_source_characters=removed,unsupported_source_characters=unsupported,
                transformation_error=error,original_source_unchanged=True,
                no_extra_unicode_or_spelling_normalization=True)
