"""Partial literal script correspondence, never a language/phonetics detector."""
from indic_transliteration import sanscript

GROUPS=('vowels','vowel_marks','consonants','extra_consonants','yogavaahas','virama','accents')
DIRECTIONS={'IAST_TO_DEVA':(sanscript.IAST,sanscript.DEVANAGARI),'DEVA_TO_IAST':(sanscript.DEVANAGARI,sanscript.IAST)}


def inventory(scheme_name):
    scheme=sanscript.SCHEMES[scheme_name];tokens=set()
    for group in GROUPS:tokens.update(v for v in scheme.get(group,{}).values() if v)
    # Explicit word-like symbols only; numerals, danda, spaces/control syntax
    # are outside this partial scalar codec, not silently copied or rewritten.
    for key in ('ॐ','ऽ'):
        value=scheme.get('symbols',{}).get(key)
        if value:tokens.add(value)
    primary=set(tokens)
    for canonical,aliases in scheme.get('alternates',{}).items():
        if canonical in primary:tokens.update(v for v in aliases if v)
    return sorted(tokens,key=lambda t:(len(t),t))


def tokenizable(text,tokens):
    reach={0}
    for i in range(len(text)):
        if i not in reach:continue
        for token in tokens:
            if text.startswith(token,i):reach.add(i+len(token))
    return len(text) in reach


def convert_literal(text,direction,max_codepoints=256):
    if type(text) is not str or direction not in DIRECTIONS or type(max_codepoints) is not int or max_codepoints<1:raise ValueError('Literal input, explicit direction and positive bound required')
    result=dict(input=text,direction=direction,classification='REFUSED',output=None,reverse=None,not_language_or_phonetic_truth=True)
    if not text:result['reason']='EMPTY_INPUT';return result
    if len(text)>max_codepoints:result['reason']='INPUT_BOUND';return result
    source,target=DIRECTIONS[direction]
    if not tokenizable(text,inventory(source)):result['reason']='SOURCE_REPERTOIRE';return result
    output=sanscript.transliterate(text,source,target)
    if not output or not tokenizable(output,inventory(target)):result.update(reason='TARGET_REPERTOIRE',attempted_output=output);return result
    reverse=sanscript.transliterate(output,target,source)
    if reverse!=text:result.update(reason='NONEXACT_ROUNDTRIP',attempted_output=output,attempted_reverse=reverse);return result
    result.update(classification='ACCEPTED_LITERAL_ROUNDTRIP',output=output,reverse=reverse,reason=None)
    return result
