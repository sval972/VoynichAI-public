"""Literal manual scanners and posthoc run construction, no producer import."""
from collections import Counter
def header(content):
    if not content.startswith('##'):return None
    j=2
    if j==len(content) or content[j] not in ' \t':return None
    while j<len(content) and content[j] in ' \t':j+=1
    if content[j:j+4]!='PAGE':return None
    j+=4
    if j==len(content) or content[j] not in ' \t':return None
    while j<len(content) and content[j] in ' \t':j+=1
    a=j
    while j<len(content) and '0'<=content[j]<='9':j+=1
    digits=content[a:j]
    return digits if digits and all(c in ' \t' for c in content[j:]) else None
def independent_index(data,role):
    assert role in ['CIPHER_INPUT_DEVELOPMENT','TRUTH_ONLY_DEVELOPMENT'];rows=[];pages=[];pos=0
    while pos<len(data):
        lf=data.find(b'\n',pos);end=len(data) if lf<0 else lf+1;raw=data[pos:end].decode('utf8');i=len(rows)
        if raw[-2:]=='\r\n':newline='CRLF';payload=raw[:-2]
        elif raw[-1:]=='\n':newline='LF';payload=raw[:-1]
        else:newline='NONE';payload=raw
        leading=0
        while leading<len(payload) and payload[leading] in ' \t':leading+=1
        content=payload[leading:];pid=header(content)
        kind='PAGE_HEADER' if pid is not None else 'COMMENT' if content[:2]=='##' else 'CATCHWORD' if content[:1]=='#' else 'BLANK' if len(content)==0 else 'BODY'
        if pid is not None:pages.append(dict(header_occurrence=len(pages),page_id=pid,page_numeric=int(pid),header_line_index=i,body_line_indices=[],catchword_line_indices=[],body_field_count=0,catchword_field_count=0))
        current=pages[-1] if pages else None;prefix=[0]
        for c in raw:prefix.append(prefix[-1]+len(c.encode('utf8')))
        pieces=[];j=0
        while j<len(raw):
            a=j;space=raw[j].isspace();j+=1
            while j<len(raw) and raw[j].isspace()==space:j+=1
            pieces.append(dict(piece_index=len(pieces),codepoint_start=a,codepoint_end=j,start_byte=pos+prefix[a],end_byte=pos+prefix[j],text=raw[a:j],kind='LAYOUT_WHITESPACE' if space else 'NONWHITESPACE'))
        fields=[]
        if kind in ['BODY','CATCHWORD']:
            j=leading+(kind=='CATCHWORD')
            while j<len(payload):
                if payload[j].isspace():j+=1;continue
                a=j;j+=1
                while j<len(payload) and not payload[j].isspace():j+=1
                value=payload[a:j];fields.append(dict(field_index=len(fields),codepoint_start=a,codepoint_end=j,start_byte=pos+prefix[a],end_byte=pos+prefix[j],text=value,role='CIPHER_CODE_CANDIDATE' if role=='CIPHER_INPUT_DEVELOPMENT' else 'ANSWER_FIELD_CANDIDATE',literal_question_mark=any(c=='?' for c in value),literal_brace=any(c=='{' or c=='}' for c in value),literal_asterisk=any(c=='*' for c in value),ASCII_uppercase=any('A'<=c<='Z' for c in value)))
        page_like=kind=='COMMENT' and content[2:].lstrip(' \t').startswith('PAGE')
        row=dict(line_index=i,physical_line_number=i+1,source_role=role,start_byte=pos,end_byte=end,raw_utf8_text=raw,newline_kind=newline,line_kind=kind,leading_layout=payload[:leading],page_id=None if current is None else current['page_id'],page_header_occurrence=None if current is None else current['header_occurrence'],unparsed_PAGE_like_comment=page_like,raw_pieces=pieces,candidate_fields=fields);rows.append(row);pos=end
    # Page membership and maximal adjacent BODY runs are reconstructed after scanning.
    runs=[]
    for r in rows:
        if r['page_header_occurrence'] is not None and r['line_kind'] in ['BODY','CATCHWORD']:
            p=pages[r['page_header_occurrence']];key='body' if r['line_kind']=='BODY' else 'catchword';p[key+'_line_indices'].append(r['line_index']);p[key+'_field_count']+=len(r['candidate_fields'])
        if r['line_kind']=='BODY':
            if not runs or runs[-1]['line_indices'][-1]!=r['line_index']-1:runs.append(dict(run_index=len(runs),kind='BLANK_DELIMITED_BODY_RUN_CANDIDATE',page_id=r['page_id'],page_header_occurrence=r['page_header_occurrence'],line_indices=[],field_references=[]))
            runs[-1]['line_indices'].append(r['line_index']);runs[-1]['field_references'] += [[r['line_index'],j] for j in range(len(r['candidate_fields']))]
    ids=Counter(p['page_id'] for p in pages);flags=Counter(k for r in rows for f in r['candidate_fields'] for k in ['literal_question_mark','literal_brace','literal_asterisk','ASCII_uppercase'] if f[k])
    summary=dict(physical_lines=len(rows),line_kind_counts=dict(sorted(Counter(r['line_kind'] for r in rows).items())),page_headers=len(pages),duplicate_page_ids=sorted(k for k,v in ids.items() if v>1),nonincreasing_page_header_occurrences=[b['header_occurrence'] for a,b in zip(pages,pages[1:]) if b['page_numeric']<=a['page_numeric']],unassigned_body_line_indices=[r['line_index'] for r in rows if r['line_kind']=='BODY' and r['page_id'] is None],unparsed_PAGE_like_lines=[r['line_index'] for r in rows if r['unparsed_PAGE_like_comment']],candidate_fields=sum(len(r['candidate_fields']) for r in rows),field_marker_counts=dict(sorted(flags.items())),body_runs=len(runs))
    assert ''.join(r['raw_utf8_text'] for r in rows).encode('utf8')==data
    return dict(status='COMPLETE',source_role=role,source_bytes=len(data),indexed_bytes=len(data),coordinate_unit='UTF8byte offsets in original source; codepoint bounds inside raw physical line',lines=rows,pages=pages,body_runs=runs,summary=summary,no_word_glyph_or_decoder_assertion=True)
