"""Lossless development format index, not a physical glyph/word decoder."""
import re
from collections import Counter
ROLES=('CIPHER_INPUT_DEVELOPMENT','TRUTH_ONLY_DEVELOPMENT')
PAGE=re.compile(r'##[ \t]+PAGE[ \t]+([0-9]+)[ \t]*')
def format_index(data,role,should_stop=None):
    if role not in ROLES or not isinstance(data,bytes):raise ValueError('Registered development role and original UTF8bytes required')
    text=data.decode('utf8');rows=[];pages=[];runs=[];pending=[];offset=0;complete=True
    def flush():
        if pending:
            runs.append(dict(run_index=len(runs),kind='BLANK_DELIMITED_BODY_RUN_CANDIDATE',page_id=rows[pending[0]]['page_id'],page_header_occurrence=rows[pending[0]]['page_header_occurrence'],line_indices=list(pending),field_references=[[j,k] for j in pending for k in range(len(rows[j]['candidate_fields']))]));pending.clear()
    physical=text.split('\n')
    for i,part in enumerate(physical):
        if i==len(physical)-1 and not part:break
        if should_stop is not None and should_stop():complete=False;break
        raw=part+('\n' if i<len(physical)-1 else '');newline='CRLF' if raw.endswith('\r\n') else 'LF' if raw.endswith('\n') else 'NONE';payload=raw[:-2] if newline=='CRLF' else raw[:-1] if newline=='LF' else raw
        content=payload.lstrip(' \t');leading=len(payload)-len(content);m=PAGE.fullmatch(content)
        kind='PAGE_HEADER' if m else 'COMMENT' if content.startswith('##') else 'CATCHWORD' if content.startswith('#') else 'BLANK' if not content else 'BODY'
        if kind!='BODY':flush()
        if kind=='PAGE_HEADER':pages.append(dict(header_occurrence=len(pages),page_id=m.group(1),page_numeric=int(m.group(1)),header_line_index=i,body_line_indices=[],catchword_line_indices=[],body_field_count=0,catchword_field_count=0))
        page=pages[-1] if pages else None;pieces=[]
        for j,match in enumerate(re.finditer(r'\s+|\S+',raw)):
            a,b=match.span();pieces.append(dict(piece_index=j,codepoint_start=a,codepoint_end=b,start_byte=offset+len(raw[:a].encode('utf8')),end_byte=offset+len(raw[:b].encode('utf8')),text=match.group(),kind='LAYOUT_WHITESPACE' if match.group().isspace() else 'NONWHITESPACE'))
        fields=[];a=leading+(1 if kind=='CATCHWORD' else 0)
        if kind in ['BODY','CATCHWORD']:
            for j,match in enumerate(re.finditer(r'\S+',payload[a:])):
                left,right=a+match.start(),a+match.end();value=match.group()
                fields.append(dict(field_index=j,codepoint_start=left,codepoint_end=right,start_byte=offset+len(raw[:left].encode('utf8')),end_byte=offset+len(raw[:right].encode('utf8')),text=value,role='CIPHER_CODE_CANDIDATE' if role==ROLES[0] else 'ANSWER_FIELD_CANDIDATE',literal_question_mark='?' in value,literal_brace=any(c in value for c in '{}'),literal_asterisk='*' in value,ASCII_uppercase=bool(re.search('[A-Z]',value))))
        row=dict(line_index=i,physical_line_number=i+1,source_role=role,start_byte=offset,end_byte=offset+len(raw.encode('utf8')),raw_utf8_text=raw,newline_kind=newline,line_kind=kind,leading_layout=payload[:leading],page_id=None if page is None else page['page_id'],page_header_occurrence=None if page is None else page['header_occurrence'],unparsed_PAGE_like_comment=kind=='COMMENT' and bool(re.match(r'##[ \t]*PAGE',content)),raw_pieces=pieces,candidate_fields=fields)
        rows.append(row);offset=row['end_byte']
        if kind=='BODY':
            pending.append(i)
            if page is not None:page['body_line_indices'].append(i);page['body_field_count']+=len(fields)
        if kind=='CATCHWORD' and page is not None:page['catchword_line_indices'].append(i);page['catchword_field_count']+=len(fields)
    flush();ids=Counter(p['page_id'] for p in pages);flags=Counter(k for r in rows for f in r['candidate_fields'] for k in ['literal_question_mark','literal_brace','literal_asterisk','ASCII_uppercase'] if f[k])
    summary=dict(physical_lines=len(rows),line_kind_counts=dict(sorted(Counter(r['line_kind'] for r in rows).items())),page_headers=len(pages),duplicate_page_ids=sorted(k for k,v in ids.items() if v>1),nonincreasing_page_header_occurrences=[b['header_occurrence'] for a,b in zip(pages,pages[1:]) if b['page_numeric']<=a['page_numeric']],unassigned_body_line_indices=[r['line_index'] for r in rows if r['line_kind']=='BODY' and r['page_id'] is None],unparsed_PAGE_like_lines=[r['line_index'] for r in rows if r['unparsed_PAGE_like_comment']],candidate_fields=sum(len(r['candidate_fields']) for r in rows),field_marker_counts=dict(sorted(flags.items())),body_runs=len(runs))
    return dict(status='COMPLETE' if complete else 'CENSORED',source_role=role,source_bytes=len(data),indexed_bytes=offset,coordinate_unit='UTF8byte offsets in original source; codepoint bounds inside raw physical line',lines=rows,pages=pages,body_runs=runs,summary=summary,no_word_glyph_or_decoder_assertion=True)

def pair_inventory(cipher,answer):
    groups=[]
    for d in [cipher,answer]:
        byid={}
        for p in d['pages']:byid.setdefault(p['page_id'],[]).append(p)
        groups.append(byid)
    rows=[]
    for pid in sorted(set(groups[0])|set(groups[1])):
        a=groups[0].get(pid,[]);b=groups[1].get(pid,[])
        status='DUPLICATE_EITHER' if len(a)>1 or len(b)>1 else 'MISSING_CIPHER' if not a else 'MISSING_ANSWER' if not b else 'UNIQUE_BOTH'
        rows.append(dict(page_id=pid,status=status,cipher_header_occurrences=[p['header_occurrence'] for p in a],answer_header_occurrences=[p['header_occurrence'] for p in b],cipher_body_physical_lines=sum(len(p['body_line_indices']) for p in a),answer_body_physical_lines=sum(len(p['body_line_indices']) for p in b),cipher_candidate_body_fields=sum(p['body_field_count'] for p in a),answer_candidate_body_fields=sum(p['body_field_count'] for p in b)))
    ready=bool(rows) and all(r['status']=='UNIQUE_BOTH' for r in rows) and all(d['status']=='COMPLETE' and not d['summary']['unassigned_body_line_indices'] and not d['summary']['duplicate_page_ids'] for d in [cipher,answer])
    return dict(rows=rows,ready_for_page_scoped_correspondence=bool(ready),not_exact_line_word_or_decoder_alignment=True)
