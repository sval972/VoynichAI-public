"""Direct span-grouping and character-label oracle, independent of producer modules."""
def runs(spans):
    groups=[];current=[];gaps=[];pending=[]
    for span in spans:
        if span['kind']!='WORD':pending.append(span);continue
        allowed=bool(current and pending) and all(s['kind']=='OTHER' and set(s['text'])<=set(' \t') and s['text']!='' for s in pending)
        if current and not allowed:groups.append((current,gaps));current=[];gaps=[]
        if allowed:gaps.append(list(pending))
        current.append(span);pending=[]
    if current:groups.append((current,gaps))
    result=[]
    for i,(words,gapgroups) in enumerate(groups):
        offsets=[sum(len(w['text']) for w in words[:j]) for j in range(len(words)+1)];ww=[dict(source_span_index=w['index'],start_byte=w['start_byte'],end_byte=w['end_byte'],text=w['text'],joined_start=offsets[j],joined_end=offsets[j+1]) for j,w in enumerate(words)];gg=[dict(source_span_indices=[s['index'] for s in g],start_byte=g[0]['start_byte'],end_byte=g[-1]['end_byte'],raw_text=''.join(s['text'] for s in g),joined_boundary=offsets[j+1]) for j,g in enumerate(gapgroups)];result.append(dict(run_index=i,joined_text=''.join(w['text'] for w in words),words=ww,gaps=gg))
    return result

def feature(text,key):
    mode,e,d,r=key
    if len(text)!=e*d or not text:return False
    if mode=='HOMOGENEOUS':return all(c==text[0] for c in text)
    blocks=[text[j*d:(j+1)*d] for j in range(e)]
    if mode=='POWER':return all(block==blocks[0] for block in blocks[1:])
    if mode!='CARRY':raise ValueError(mode)
    tail=blocks[0][r:]
    return bool(tail) and (not r or len(set(blocks[0][:r]))==1) and all(block[r:]==tail and all(c==tail[-1] for c in block[:r]) for block in blocks[1:])

def enumerate_questions(run,features):
    text=run['joined_text'];labels=[w['source_span_index'] for w in run['words'] for c in w['text']];lengths=sorted({k[1]*k[2] for k in features});denoms={};matches=[]
    bylength={length:[(i,k) for i,k in enumerate(features) if k[1]*k[2]==length] for length in lengths}
    for length in lengths:
        counts=dict(WHOLE_WORD=0,INTRA_WORD_FRAGMENT=0,WHITESPACE_CROSSING=0)
        for a in range(len(text)-length+1):
            end=a+length;ids=labels[a:end]
            if len(set(ids))>1:stratum='WHITESPACE_CROSSING'
            else:
                w=next(w for w in run['words'] if w['source_span_index']==ids[0]);stratum='WHOLE_WORD' if a==w['joined_start'] and end==w['joined_end'] else 'INTRA_WORD_FRAGMENT'
            counts[stratum]+=1;window=text[a:end];matched=[i for i,k in bylength[length] if feature(window,k)]
            if matched:matches.append(dict(run_index=run['run_index'],joined_interval=[a,end],literal_text=window,feature_ids=matched,stratum=stratum))
        denoms[str(length)]=counts
    return denoms,matches
