"""Nonmutating raw-field codepoint origins for the unchanged legacy IVTFFview."""
import re

ANNOTATION=re.compile(r'<([^<>]*)>')
EVA=set('abcdefghijklmnopqrstuvxyz')

def origin_ledger(raw):
    if not isinstance(raw,str):raise ValueError('Literal raw_text field required')
    pieces=[];origins=[];out=[]
    def piece(start,end,emission,kind,annotation_value=None,annotation_class=None):
        pi=len(pieces);a=len(out);p=dict(piece_index=pi,raw_start=start,raw_end=end,raw_text=raw[start:end],kind=kind,annotation_value=annotation_value,annotation_class=annotation_class,output_start=a,output_end=a+len(emission),emitted=emission);pieces.append(p)
        for c in emission:
            ci=len(out);out.append(c);origins.append(dict(clean_index=ci,character=c,piece_index=pi,raw_start=start,raw_end=end,origin_kind=kind))
    def literals(a,b):
        for i in range(a,b):
            c=raw[i];piece(i,i+1,'' if c.isspace() else c,'LAYOUT_WHITESPACE_REMOVED' if c.isspace() else 'LITERAL')
    cursor=0
    for m in ANNOTATION.finditer(raw):
        literals(cursor,m.start());value=m.group(1)
        if value in ['-','~']:piece(m.start(),m.end(),'.','SYNTHETIC_DRAWING_PERIOD',value,'DRAWING')
        elif value in ['%','$']:piece(m.start(),m.end(),'','INLINE_METADATA_REMOVED',value,'PARAGRAPH')
        elif value.startswith('!'):piece(m.start(),m.end(),'','INLINE_METADATA_REMOVED',value,'NOTE')
        elif re.fullmatch(r'@[A-Z]=.',value):piece(m.start(),m.end(),'','INLINE_METADATA_REMOVED',value,'POSITION')
        else:raise ValueError('Unsupported inline annotation')
        cursor=m.end()
    literals(cursor,len(raw));clean=''.join(out)
    if '<' in clean or '>' in clean:raise ValueError('Malformed inline annotation')
    ranges=[];boundaries=[];start=0;square=curly=0
    for i,c in enumerate(clean):
        if c=='[':square+=1
        if c==']':square-=1
        if c=='{':curly+=1
        if c=='}':curly-=1
        if square<0 or curly<0:raise ValueError('Unbalanced annotation')
        if c in '.,' and not square and not curly:
            ranges.append((start,i));o=origins[i];p=pieces[o['piece_index']]
            kind='SOURCE_PERIOD' if p['kind']=='LITERAL' and c=='.' else 'SOURCE_COMMA' if p['kind']=='LITERAL' and c==',' else 'DRAWING_SEPARATOR'
            boundaries.append(dict(boundary_index=len(boundaries),clean_index=i,character=c,legacy_boundary_type='certain' if c=='.' else 'uncertain',source_kind=kind,piece_index=p['piece_index'],raw_start=p['raw_start'],raw_end=p['raw_end'],raw_text=p['raw_text']))
            start=i+1
    if square or curly:raise ValueError('Unclosed annotation')
    ranges.append((start,len(clean)));segments=[]
    for si,(a,b) in enumerate(ranges):
        text=clean[a:b];chars=origins[a:b];left=boundaries[si-1] if si else None;right=boundaries[si] if si<len(boundaries) else None
        leftkind=left['source_kind'] if left else 'LOCUS_EDGE';rightkind=right['source_kind'] if right else 'LOCUS_EDGE'
        ra=left['raw_end'] if left else 0;rb=right['raw_start'] if right else len(raw)
        envelope=None if not chars else dict(raw_start=chars[0]['raw_start'],raw_end=chars[-1]['raw_end'],raw_text=raw[chars[0]['raw_start']:chars[-1]['raw_end']])
        contiguous=bool(chars) and all(c['origin_kind']=='LITERAL' for c in chars) and envelope['raw_text']==text and envelope['raw_end']-envelope['raw_start']==len(text)
        segments.append(dict(segment_index=si,clean_start=a,clean_end=b,text=text,origin_indices=list(range(a,b)),raw_envelope=envelope,between_raw_start=ra,between_raw_end=rb,raw_between_boundaries=raw[ra:rb],is_plain_EVA=bool(text) and all(c in EVA for c in text),raw_literal_contiguous=contiguous,verbatim_between_boundaries=raw[ra:rb]==text,left_origin_kind=leftkind,right_origin_kind=rightkind,explicit_source_period_bounded=leftkind==rightkind=='SOURCE_PERIOD',source_period_or_edge_bounded=leftkind in ['SOURCE_PERIOD','LOCUS_EDGE'] and rightkind in ['SOURCE_PERIOD','LOCUS_EDGE']))
    return dict(raw_text=raw,coordinate_unit='Unicode codepoints inside raw_text field; not UTF8bytes/glyphs',cleaned_text=clean,raw_pieces=pieces,clean_character_origins=origins,segments=segments,boundaries=boundaries,old_tokenization_not_modified=True,no_physical_word_or_letter_assertion=True)

