"""Literal source words joined only across explicitly recorded ASCII horizontal gaps."""
def word_runs(spans):
    words=[];gaps=[];between=[];index=0
    def result():
        text='';outwords=[]
        for w in words:
            a=len(text);text+=w['text'];outwords.append(dict(source_span_index=w['index'],start_byte=w['start_byte'],end_byte=w['end_byte'],text=w['text'],joined_start=a,joined_end=len(text)))
        outgaps=[]
        for i,group in enumerate(gaps):
            outgaps.append(dict(source_span_indices=[s['index'] for s in group],start_byte=group[0]['start_byte'],end_byte=group[-1]['end_byte'],raw_text=''.join(s['text'] for s in group),joined_boundary=outwords[i]['joined_end']))
        return dict(run_index=index,joined_text=text,words=outwords,gaps=outgaps)
    for span in spans:
        if span['kind']=='WORD':
            if not span['text']:raise ValueError('Empty source word')
            join=bool(words and between and all(s['kind']=='OTHER' and s['text'] and all(c in ' \t' for c in s['text']) for s in between))
            if words and not join:
                yield result();index+=1;words=[];gaps=[]
            if join:gaps.append(between)
            words.append(span);between=[]
        elif words:between.append(span)
    if words:yield result()

def source_window_origin(run,start,end):
    if not 0<=start<end<=len(run['joined_text']):raise ValueError('Invalid joined interval')
    pieces=[];ids=[]
    for w in run['words']:
        a=max(start,w['joined_start']);z=min(end,w['joined_end'])
        if a>=z:continue
        x=a-w['joined_start'];y=z-w['joined_start'];b=w['start_byte']+len(w['text'][:x].encode('utf8'));e=w['start_byte']+len(w['text'][:y].encode('utf8'));pieces.append(dict(source_span_index=w['source_span_index'],joined_interval=[a,z],source_byte_interval=[b,e],literal_text=w['text'][x:y]));ids.append(w['source_span_index'])
    crossed=[g for g in run['gaps'] if start<g['joined_boundary']<end]
    if crossed:stratum='WHITESPACE_CROSSING'
    else:
        assert len(pieces)==1
        w=next(w for w in run['words'] if w['source_span_index']==ids[0]);stratum='WHOLE_WORD' if start==w['joined_start'] and end==w['joined_end'] else 'INTRA_WORD_FRAGMENT'
    return dict(stratum=stratum,pieces=pieces,word_span_indices=ids,crossed_gap_span_indices=[i for g in crossed for i in g['source_span_indices']],crossed_gaps=[dict(start_byte=g['start_byte'],end_byte=g['end_byte'],raw_text=g['raw_text']) for g in crossed])
