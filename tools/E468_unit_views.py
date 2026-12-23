import unicodedata
MODES=('CODEPOINT','BASE_MARK','DEVANAGARI_VIRAMA')
def groups(word,mode):
    if type(word) is not str or mode not in MODES:raise ValueError('Literal string and fixed mode required')
    if mode=='CODEPOINT':return list(word)
    out=[]
    for c in word:
        if unicodedata.category(c).startswith('M') and out and not unicodedata.category(out[-1][0]).startswith('M'):out[-1]+=c
        else:out.append(c)
    if mode=='BASE_MARK':return out
    consonant=lambda s:bool(s) and 0x0915<=ord(s[0])<=0x0939 and unicodedata.category(s[0]).startswith('L')
    joined=[]
    for group in out:
        if joined and joined[-1].endswith('\u094d') and consonant(joined[-1]) and consonant(group):joined[-1]+=group
        else:joined.append(group)
    return joined
def encode(words,mode):
    if type(words) not in (list,tuple) or any(type(w) is not str for w in words):raise ValueError('Literal wordlist required')
    segmented=[groups(w,mode) for w in words];key=sorted({v for row in segmented for v in row});ids={v:i for i,v in enumerate(key)};encoded=[[ids[v] for v in row] for row in segmented]
    return dict(key=key,encoded=encoded,multi_codepoint_unit_types=sum(len(v)>1 for v in key),multi_codepoint_unit_occurrences=sum(len(v)>1 for row in segmented for v in row),words_with_multi_codepoint_units=sum(any(len(v)>1 for v in row) for row in segmented),total_units=sum(map(len,segmented)),literal_codepoints=sum(map(len,words)),single_codepoint_length_constraints_hold=all(len(row)==len(word) for row,word in zip(segmented,words)))
def decode(pack):return [''.join(pack['key'][v] for v in row) for row in pack['encoded']]
