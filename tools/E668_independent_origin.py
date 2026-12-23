"""Literal certificate checker: no origin-ledger producer import."""
import re
from src.corpus.ivtff import text_view

def verify_origin(raw, d):
    old=text_view(raw)
    assert d['raw_text']==raw and d['old_tokenization_not_modified'] and d['no_physical_word_or_letter_assertion']
    assert d['coordinate_unit']=='Unicode codepoints inside raw_text field; not UTF8bytes/glyphs'
    tags={m.start():m for m in re.finditer(r'<([^<>]*)>',raw)}
    cursor=outpos=0;origins=[];emissions=[]
    for i,p in enumerate(d['raw_pieces']):
        assert p['piece_index']==i and p['raw_start']==cursor
        if cursor in tags:
            m=tags[cursor];end=m.end();value=m.group(1)
            if value in ('-','~'):kind,emitted,cls='SYNTHETIC_DRAWING_PERIOD','.','DRAWING'
            else:
                assert value in ('%','$') or value.startswith('!') or re.fullmatch('@[A-Z]=.',value)
                kind,emitted='INLINE_METADATA_REMOVED',''
                cls='PARAGRAPH' if value in ('%','$') else 'NOTE' if value.startswith('!') else 'POSITION'
        else:
            end=cursor+1;value=cls=None
            kind,emitted=('LAYOUT_WHITESPACE_REMOVED','') if re.fullmatch(r'\s',raw[cursor]) else ('LITERAL',raw[cursor])
        assert p==dict(piece_index=i,raw_start=cursor,raw_end=end,raw_text=raw[cursor:end],kind=kind,annotation_value=value,annotation_class=cls,output_start=outpos,output_end=outpos+len(emitted),emitted=emitted)
        for c in emitted:
            origins.append(dict(clean_index=outpos,character=c,piece_index=i,raw_start=cursor,raw_end=end,origin_kind=kind));outpos+=1
        emissions.append(emitted);cursor=end
    assert cursor==len(raw) and ''.join(emissions)==old['text_without_comments']==d['cleaned_text']
    assert d['clean_character_origins']==origins
    assert [s['text'] for s in d['segments']]==old['segments']
    assert [b['legacy_boundary_type'] for b in d['boundaries']]==old['boundaries']
    pos=0
    for j,text in enumerate(old['segments']):
        pos+=len(text)
        if j<len(old['boundaries']):
            o=origins[pos];p=d['raw_pieces'][o['piece_index']];c=old['text_without_comments'][pos]
            sk='DRAWING_SEPARATOR' if p['kind']=='SYNTHETIC_DRAWING_PERIOD' else 'SOURCE_PERIOD' if c=='.' else 'SOURCE_COMMA'
            assert d['boundaries'][j]==dict(boundary_index=j,clean_index=pos,character=c,legacy_boundary_type=old['boundaries'][j],source_kind=sk,piece_index=p['piece_index'],raw_start=p['raw_start'],raw_end=p['raw_end'],raw_text=p['raw_text'])
            pos+=1
    assert pos==len(d['cleaned_text'])
    pos=0
    for j,s in enumerate(d['segments']):
        text=old['segments'][j];end=pos+len(text);cs=origins[pos:end]
        left=d['boundaries'][j-1] if j else None;right=d['boundaries'][j] if j<len(d['boundaries']) else None
        a=left['raw_end'] if left else 0;b=right['raw_start'] if right else len(raw)
        lk=left['source_kind'] if left else 'LOCUS_EDGE';rk=right['source_kind'] if right else 'LOCUS_EDGE'
        env=None if not cs else dict(raw_start=cs[0]['raw_start'],raw_end=cs[-1]['raw_end'],raw_text=raw[cs[0]['raw_start']:cs[-1]['raw_end']])
        contiguous=bool(cs) and all(o['origin_kind']=='LITERAL' for o in cs) and [o['raw_start'] for o in cs]==list(range(cs[0]['raw_start'],cs[0]['raw_start']+len(text)))
        assert s==dict(segment_index=j,clean_start=pos,clean_end=end,text=text,origin_indices=list(range(pos,end)),raw_envelope=env,between_raw_start=a,between_raw_end=b,raw_between_boundaries=raw[a:b],is_plain_EVA=bool(re.fullmatch('[abcdefghijklmnopqrstuvxyz]+',text)),raw_literal_contiguous=contiguous,verbatim_between_boundaries=raw[a:b]==text,left_origin_kind=lk,right_origin_kind=rk,explicit_source_period_bounded=lk==rk=='SOURCE_PERIOD',source_period_or_edge_bounded={lk,rk}<={'SOURCE_PERIOD','LOCUS_EDGE'})
        pos=end+1
    return old
