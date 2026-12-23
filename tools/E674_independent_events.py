"""Manual optional-header scanning and ordinal comparison, no producer import."""
from itertools import zip_longest
from collections import Counter
def optional_header(text):
    if text[:2]!='##':return None
    i=2
    while i<len(text) and text[i] in ' \t':i+=1
    if text[i:i+4]!='PAGE':return None
    i+=4
    if i==len(text) or text[i] not in ' \t':return None
    while i<len(text) and text[i] in ' \t':i+=1
    a=i
    while i<len(text) and '0'<=text[i]<='9':i+=1
    return text[a:i] if i>a and all(c in ' \t' for c in text[i:]) else None
def sidecar(doc):
    assert doc['status']=='COMPLETE';headers=[];lines=[];events=[];unparsed=[];pre=[]
    for old in doc['lines']:
        content=old['raw_utf8_text'].rstrip('\n')
        if old['newline_kind']=='CRLF':content=content[:-1]
        content=content.lstrip(' \t');pid=optional_header(content);kind='PAGE_HEADER' if pid is not None else old['line_kind']
        if pid is not None:assert old['line_kind'] in ['PAGE_HEADER','COMMENT'];headers.append(dict(header_occurrence=len(headers),page_id=pid,page_numeric=int(pid),v1_line_index=old['line_index']))
        h=headers[-1] if headers else None
        if kind=='COMMENT' and content[:2]=='##' and content[2:].lstrip(' \t').startswith('PAGE'):unparsed.append(old['line_index'])
        if kind=='BODY' and h is None:pre.append(old['line_index'])
        sig=None if kind=='BLANK' else {'kind':kind}
        if kind=='PAGE_HEADER':sig['page_id']=pid
        if kind=='COMMENT':sig['comment_payload']=content.rstrip(' \t')
        record=dict(v1_line_index=old['line_index'],new_line_kind=kind,original_line_kind=old['line_kind'],original_page_id=old['page_id'],original_page_header_occurrence=old['page_header_occurrence'],new_page_id=None if h is None else h['page_id'],new_page_header_occurrence=None if h is None else h['header_occurrence'],header_grammar_extension_applied=old['line_kind']!=kind,signature=sig);lines.append(record)
        if sig is not None:events.append(dict(event_index=len(events),v1_line_index=old['line_index'],signature=sig,page_id=record['new_page_id']))
    counts=Counter(h['page_id'] for h in headers)
    return dict(source_role=doc['source_role'],lines=lines,headers=headers,nonblank_events=events,duplicate_page_ids=sorted(p for p,n in counts.items() if n>1),nonincreasing_header_occurrences=[i for i in range(1,len(headers)) if headers[i]['page_numeric']<=headers[i-1]['page_numeric']],preheader_body_line_indices=pre,unparsed_page_like_lines=unparsed,raw_lines_and_fields_not_modified=True)
def expected_alignment(cipher,answer):
    a=sidecar(cipher);b=sidecar(answer);comp=[]
    for i,(x,y) in enumerate(zip_longest(a['nonblank_events'],b['nonblank_events'])):
        status='SIGNATURE_MATCH' if x is not None and y is not None and x['signature']==y['signature'] else 'MISSING_CIPHER' if x is None else 'MISSING_ANSWER' if y is None else 'SIGNATURE_MISMATCH'
        comp.append(dict(event_index=i,cipher_event=x,answer_event=y,status=status))
    exact=len(comp)>0 and all(r['status']=='SIGNATURE_MATCH' for r in comp)
    valid=exact and len(a['headers'])>0 and {r['page_id'] for r in a['headers']}=={r['page_id'] for r in b['headers']}
    for d in [a,b]:valid=valid and not (d['duplicate_page_ids'] or d['nonincreasing_header_occurrences'] or d['preheader_body_line_indices'] or d['unparsed_page_like_lines'])
    pairs=[]
    if valid:
        for c in comp:
            x=c['cipher_event'];y=c['answer_event'];kind=x['signature']['kind']
            if kind=='BODY' or kind=='CATCHWORD':
                assert x['page_id']==y['page_id'];left=cipher['lines'][x['v1_line_index']];right=answer['lines'][y['v1_line_index']]
                pairs.append(dict(pair_index=len(pairs),event_index=c['event_index'],pair_role=kind+'_FORMAT_CORRESPONDENCE_CANDIDATE',page_id=x['page_id'],cipher_v1_line_index=left['line_index'],answer_v1_line_index=right['line_index'],cipher_raw_byte_interval=[left['start_byte'],left['end_byte']],answer_raw_byte_interval=[right['start_byte'],right['end_byte']],cipher_field_indices=[f['field_index'] for f in left['candidate_fields']],answer_field_indices=[f['field_index'] for f in right['candidate_fields']]))
    return dict(cipher_sidecar=a,answer_sidecar=b,event_comparisons=comp,exact_full_signature_agreement=exact,candidate_pairing_ready=bool(valid),candidate_pairs=pairs,no_translation_word_join_or_decoded_key_assertion=True)
