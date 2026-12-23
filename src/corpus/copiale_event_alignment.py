"""Metadata-only extension and strict ordered format hypothesis, not translation."""
import re
from collections import Counter
def header_sidecar(doc):
    if doc['status']!='COMPLETE' or doc['source_role'] not in ['CIPHER_INPUT_DEVELOPMENT','TRUTH_ONLY_DEVELOPMENT']:raise ValueError('Complete exposed development index required')
    rows=[];headers=[];events=[];current=None;unparsed=[];preheader=[]
    for old in doc['lines']:
        text=old['raw_utf8_text'];payload=text[:-2] if old['newline_kind']=='CRLF' else text[:-1] if old['newline_kind']=='LF' else text;content=payload.lstrip(' \t');m=re.fullmatch(r'##[ \t]*PAGE[ \t]+([0-9]+)[ \t]*',content)
        kind='PAGE_HEADER' if m else old['line_kind']
        if m:
            if old['line_kind'] not in ['PAGE_HEADER','COMMENT']:raise ValueError('Header changes source content class')
            current=dict(header_occurrence=len(headers),page_id=m.group(1),page_numeric=int(m.group(1)),v1_line_index=old['line_index']);headers.append(current)
        if kind=='COMMENT' and re.match(r'##[ \t]*PAGE',content):unparsed.append(old['line_index'])
        if kind=='BODY' and current is None:preheader.append(old['line_index'])
        sig=None if kind=='BLANK' else dict(kind=kind,**({'page_id':m.group(1)} if kind=='PAGE_HEADER' else {'comment_payload':payload.strip(' \t')} if kind=='COMMENT' else {}))
        row=dict(v1_line_index=old['line_index'],new_line_kind=kind,original_line_kind=old['line_kind'],original_page_id=old['page_id'],original_page_header_occurrence=old['page_header_occurrence'],new_page_id=None if current is None else current['page_id'],new_page_header_occurrence=None if current is None else current['header_occurrence'],header_grammar_extension_applied=kind!=old['line_kind'],signature=sig)
        rows.append(row)
        if sig is not None:events.append(dict(event_index=len(events),v1_line_index=old['line_index'],signature=sig,page_id=row['new_page_id']))
    ids=Counter(h['page_id'] for h in headers);order=[b['header_occurrence'] for a,b in zip(headers,headers[1:]) if b['page_numeric']<=a['page_numeric']]
    return dict(source_role=doc['source_role'],lines=rows,headers=headers,nonblank_events=events,duplicate_page_ids=sorted(k for k,v in ids.items() if v>1),nonincreasing_header_occurrences=order,preheader_body_line_indices=preheader,unparsed_page_like_lines=unparsed,raw_lines_and_fields_not_modified=True)
def align_events(cipher_doc,answer_doc):
    if cipher_doc['source_role']!='CIPHER_INPUT_DEVELOPMENT' or answer_doc['source_role']!='TRUTH_ONLY_DEVELOPMENT':raise ValueError('Cipher then answer roles required')
    a=header_sidecar(cipher_doc);b=header_sidecar(answer_doc);comparisons=[]
    for i in range(max(len(a['nonblank_events']),len(b['nonblank_events']))):
        ca=a['nonblank_events'][i] if i<len(a['nonblank_events']) else None;cb=b['nonblank_events'][i] if i<len(b['nonblank_events']) else None
        status='MISSING_CIPHER' if ca is None else 'MISSING_ANSWER' if cb is None else 'SIGNATURE_MATCH' if ca['signature']==cb['signature'] else 'SIGNATURE_MISMATCH'
        comparisons.append(dict(event_index=i,cipher_event=ca,answer_event=cb,status=status))
    exact=bool(comparisons) and all(x['status']=='SIGNATURE_MATCH' for x in comparisons)
    ready=exact and bool(a['headers']) and {h['page_id'] for h in a['headers']}=={h['page_id'] for h in b['headers']} and all(not x[k] for x in [a,b] for k in ['duplicate_page_ids','nonincreasing_header_occurrences','preheader_body_line_indices','unparsed_page_like_lines'])
    pairs=[]
    if ready:
        for x in comparisons:
            ea,eb=x['cipher_event'],x['answer_event'];kind=ea['signature']['kind']
            if kind not in ['BODY','CATCHWORD']:continue
            assert ea['page_id']==eb['page_id'];la=cipher_doc['lines'][ea['v1_line_index']];lb=answer_doc['lines'][eb['v1_line_index']]
            pairs.append(dict(pair_index=len(pairs),event_index=x['event_index'],pair_role=kind+'_FORMAT_CORRESPONDENCE_CANDIDATE',page_id=ea['page_id'],cipher_v1_line_index=la['line_index'],answer_v1_line_index=lb['line_index'],cipher_raw_byte_interval=[la['start_byte'],la['end_byte']],answer_raw_byte_interval=[lb['start_byte'],lb['end_byte']],cipher_field_indices=list(range(len(la['candidate_fields']))),answer_field_indices=list(range(len(lb['candidate_fields'])))))
    return dict(cipher_sidecar=a,answer_sidecar=b,event_comparisons=comparisons,exact_full_signature_agreement=exact,candidate_pairing_ready=bool(ready),candidate_pairs=pairs,no_translation_word_join_or_decoded_key_assertion=True)
