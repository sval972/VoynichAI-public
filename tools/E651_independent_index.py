"""Independent span-property/coverage checker; no source-index producer import."""
import unicodedata,re,collections,hashlib

def verify_index(blob,spans,body_start=0):
    text=blob.decode('utf8');body_char_start=len(blob[:body_start].decode('utf8'));byte_cursor=0;char_cursor=0;counts=collections.Counter();words={};body_chars=collections.Counter();word_chars=collections.Counter();flag_counts=collections.Counter();n=0
    regexes=[(re.compile(r'PageV[0-9]+P[0-9]+'),'STRUCTURAL_PAGE'),(re.compile(r'ms[0-9]+'),'STRUCTURAL_MILESTONE')]
    def cat(c):return unicodedata.category(c)[0]
    def boundary(c):return c=='_' or unicodedata.category(c)[0] in ('L','M','N')
    def expected_special(pos):
        if text.startswith('~~',pos):return 'STRUCTURAL_CONTINUATION'
        if pos>body_char_start and boundary(text[pos-1]):return None
        for regex,kind in regexes:
            m=regex.match(text,pos)
            if m and (m.end()==len(text) or not boundary(text[m.end()])):return kind
        return None
    for s in spans:
        assert set(s)=={'index','kind','start_byte','end_byte','text','flags'} and s['index']==n
        a,z=s['start_byte'],s['end_byte'];raw=s['text'];kind=s['kind'];assert a==byte_cursor and type(z) is int and a<z<=len(blob) and blob[a:z].decode('utf8')==raw
        assert text[char_cursor:char_cursor+len(raw)]==raw;end_char=char_cursor+len(raw);next_char=text[end_char] if end_char<len(text) else None
        if a<body_start:
            assert n==0 and kind=='SOURCE_HEADER' and a==0 and z==body_start and not s['flags']
        else:
            assert kind!='SOURCE_HEADER';special=expected_special(char_cursor)
            if special:assert kind==special
            if kind.startswith('STRUCTURAL_'):
                assert kind==special and not s['flags']
                if kind=='STRUCTURAL_CONTINUATION':assert raw=='~~'
                else:assert re.fullmatch(r'PageV[0-9]+P[0-9]+' if kind=='STRUCTURAL_PAGE' else r'ms[0-9]+',raw)
            elif kind=='WORD':
                assert cat(raw[0])=='L'
                for i,c in enumerate(raw):
                    assert cat(c) in ('L','M') or (c in ('\u200c','\u200d') and 0<i<len(raw)-1 and cat(raw[i+1]) in ('L','M'))
                if next_char is not None:
                    assert cat(next_char) not in ('L','M')
                    assert not(next_char in ('\u200c','\u200d') and end_char+1<len(text) and cat(text[end_char+1]) in ('L','M'))
                want=sorted((['COMBINING_MARK'] if any(cat(c)=='M' for c in raw) else [])+(['INTERNAL_JOINER'] if '\u200c' in raw or '\u200d' in raw else [])+(['U+0640_TATWEEL'] if '\u0640' in raw else []));assert s['flags']==want
                if raw not in words:words[raw]=dict(count=0,first_byte=a,flags=want)
                words[raw]['count']+=1;word_chars.update(raw);flag_counts.update(want)
            elif kind in ('ORPHAN_MARK','NUMBER'):
                f='M' if kind=='ORPHAN_MARK' else 'N';assert all(cat(c)==f for c in raw) and not s['flags'] and (next_char is None or cat(next_char)!=f)
            else:
                assert kind=='OTHER' and all(cat(c) not in ('L','M','N') for c in raw) and '~~' not in raw and not s['flags']
                assert next_char is None or cat(next_char) in ('L','M','N') or expected_special(end_char) is not None
            body_chars.update(raw)
        counts[kind]+=1;byte_cursor=z;char_cursor=end_char;n+=1
    assert byte_cursor==len(blob) and char_cursor==len(text) and body_chars==collections.Counter(blob[body_start:].decode('utf8'))
    return dict(spans=n,counts=dict(counts),word_types=[dict(text=w,**words[w]) for w in sorted(words)],body_codepoints={str(ord(c)):v for c,v in body_chars.items()},word_codepoints={str(ord(c)):v for c,v in word_chars.items()},word_flag_counts=dict(flag_counts),source_sha256=hashlib.sha256(blob).hexdigest())
