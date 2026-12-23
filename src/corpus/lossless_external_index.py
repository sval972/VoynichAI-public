"""Provisional Unicode span view; preserves all original source bytes."""
import re,unicodedata

JOINERS={'\u200c','\u200d'}
PAGE=re.compile(r'PageV[0-9]+P[0-9]+')
MILESTONE=re.compile(r'ms[0-9]+')
def family(c):return unicodedata.category(c)[0]
def blocked(c):return c=='_' or family(c) in 'LMN'
def structural(text,i):
    if text.startswith('~~',i):return 'STRUCTURAL_CONTINUATION',i+2
    if i and blocked(text[i-1]):return None
    for pattern,kind in [(PAGE,'STRUCTURAL_PAGE'),(MILESTONE,'STRUCTURAL_MILESTONE')]:
        m=pattern.match(text,i)
        if m and (m.end()==len(text) or not blocked(text[m.end()])):return kind,m.end()
    return None
def flags(raw):
    return sorted((['COMBINING_MARK'] if any(family(c)=='M' for c in raw) else [])+
                  (['INTERNAL_JOINER'] if any(c in JOINERS for c in raw) else [])+
                  (['U+0640_TATWEEL'] if '\u0640' in raw else []))

def index_source(blob,body_start=0):
    if not isinstance(blob,bytes) or b'\0' in blob:raise ValueError('Original non-NUL bytes required')
    if type(body_start) is not int or not 0<=body_start<=len(blob):raise ValueError('Explicit byte header boundary required')
    prefix=blob[:body_start].decode('utf8',errors='strict');text=blob[body_start:].decode('utf8',errors='strict');index=0;offset=body_start
    if body_start:
        yield dict(index=index,kind='SOURCE_HEADER',start_byte=0,end_byte=body_start,text=prefix,flags=[]);index+=1
    i=0
    while i<len(text):
        special=structural(text,i);f=family(text[i]);j=i+1
        if special:kind,j=special
        elif f=='L':
            kind='WORD'
            while j<len(text):
                if family(text[j]) in 'LM':j+=1
                elif text[j] in JOINERS and j+1<len(text) and family(text[j+1]) in 'LM':j+=1
                else:break
        elif f in 'MN':
            kind='ORPHAN_MARK' if f=='M' else 'NUMBER'
            while j<len(text) and family(text[j])==f:j+=1
        else:
            kind='OTHER'
            while j<len(text) and family(text[j]) not in 'LMN' and structural(text,j) is None:j+=1
        raw=text[i:j];end=offset+len(raw.encode('utf8'))
        yield dict(index=index,kind=kind,start_byte=offset,end_byte=end,text=raw,flags=flags(raw) if kind=='WORD' else [])
        offset=end;index+=1;i=j
    assert offset==len(blob)
