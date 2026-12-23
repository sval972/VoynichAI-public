"""Provider-compatible structural parser with explicit, separate text layers.

Default-spaced FORM reconstruction is a derived representation, not raw truth.
All raw lines, analysis rows, empty fields and refused blocks remain retained.
"""
import re


def _block(lines,ordinal):
    result=dict(block_ordinal=ordinal,raw_lines=[v for _,v in lines],source_line_ordinals=[n for n,_ in lines],comments=[],records=[],status='REFUSED_SCHEMA',errors=[],surface_tokens=[],reconstructed_FORM_text=None,comment_text=None,provided_sentence_id=None)
    errors=result['errors'];texts=[];sentids=[];rows=result['records']
    for n,raw in lines:
        text=raw.rstrip('\r\n')
        if text.startswith('#'):
            result['comments'].append(dict(line_ordinal=n,text=text))
            if text.startswith('# text = '):texts.append(text[9:])
            if text.startswith('# sent_id = '):sentids.append(text[12:])
            continue
        fields=text.split('\t')
        if len(fields)!=10:errors.append(dict(line_ordinal=n,code='NOT_TEN_FIELDS',count=len(fields)));continue
        idtext=fields[0];kind=None;ids=None
        if re.fullmatch('[1-9][0-9]*',idtext):kind='TOKEN';ids=[int(idtext)]
        elif re.fullmatch('[1-9][0-9]*-[1-9][0-9]*',idtext):kind='MWT';ids=list(map(int,idtext.split('-')))
        elif re.fullmatch('[1-9][0-9]*[.][1-9][0-9]*',idtext):kind='EMPTY';ids=list(map(int,idtext.split('.')))
        else:errors.append(dict(line_ordinal=n,code='UNSUPPORTED_ID'));continue
        row=dict(line_ordinal=n,raw_line=raw,fields=fields,kind=kind,ids=ids);rows.append(row)
        if kind in ['TOKEN','MWT'] and fields[1] in ['', '_']:errors.append(dict(line_ordinal=n,code='NO_LITERAL_SURFACE_FORM'))
    if len(texts)>1:errors.append(dict(code='MULTIPLE_TEXT_COMMENTS'))
    if len(sentids)>1:errors.append(dict(code='MULTIPLE_SENTENCE_IDS'))
    result['comment_text']=texts[0] if len(texts)==1 else None
    result['provided_sentence_id']=sentids[0] if len(sentids)==1 else None
    tokens=[r for r in rows if r['kind']=='TOKEN'];multi=[r for r in rows if r['kind']=='MWT'];empty=[r for r in rows if r['kind']=='EMPTY']
    ids=[r['ids'][0] for r in tokens]
    if ids!=list(range(1,len(tokens)+1)):errors.append(dict(code='TOKEN_IDS_NOT_CONTIGUOUS_SOURCE_ORDER'))
    byid={r['ids'][0]:r for r in tokens};starts={};covered=set()
    for r in multi:
        a,b=r['ids'];span=set(range(a,b+1)) if a<=b else set()
        if a>=b or not span<=set(byid) or span & covered or a in starts:errors.append(dict(line_ordinal=r['line_ordinal'],code='INVALID_OVERLAPPING_OR_MISSING_MWT'))
        elif r['line_ordinal']>=byid[a]['line_ordinal']:errors.append(dict(line_ordinal=r['line_ordinal'],code='MWT_NOT_BEFORE_FIRST_CHILD'))
        else:starts[a]=r;covered.update(span)
    seen_empty=set();indices={}
    for r in empty:
        base,index=r['ids'];signature=(base,index)
        if signature in seen_empty or base not in byid or r['line_ordinal']<=byid[base]['line_ordinal'] or base+1 in byid and r['line_ordinal']>=byid[base+1]['line_ordinal']:errors.append(dict(line_ordinal=r['line_ordinal'],code='INVALID_EMPTY_NODE_POSITION'))
        seen_empty.add(signature);indices.setdefault(base,[]).append(index)
    if any(values!=list(range(1,len(values)+1)) for values in indices.values()):errors.append(dict(code='EMPTY_INDICES_NOT_CONTIGUOUS_SOURCE_ORDER'))
    if errors:return result
    if not tokens:
        if multi or empty:errors.append(dict(code='ANALYSIS_WITHOUT_WORD_ROWS'));return result
        result['status']='DOCUMENTARY_ONLY';return result
    surface=[];index=1
    while index<=len(tokens):
        row=starts[index] if index in starts else byid[index]
        a,b=row['ids'] if row['kind']=='MWT' else [index,index]
        flags=[item[11:] for item in row['fields'][9].split('|') if item.startswith('SpaceAfter=')]
        if len(flags)>1 or flags and flags!=['No']:errors.append(dict(line_ordinal=row['line_ordinal'],code='UNSUPPORTED_SPACEAFTER'));return result
        surface.append(dict(source_line_ordinal=row['line_ordinal'],kind=row['kind'],token_ids=list(range(a,b+1)),FORM=row['fields'][1],SpaceAfterNo=flags==['No']))
        index=b+1
    reconstructed=''.join(s['FORM']+('' if s['SpaceAfterNo'] or i==len(surface)-1 else ' ') for i,s in enumerate(surface))
    result.update(status='ACCEPTED_STRUCTURAL_FORM',surface_tokens=surface,reconstructed_FORM_text=reconstructed,comment_vs_reconstruction='NO_TEXT_COMMENT' if result['comment_text'] is None else 'EXACT_SOURCE_LAYER_AGREEMENT' if result['comment_text']==reconstructed else 'SOURCE_LAYER_DIFFERENCE',reconstruction_not_original_orthography=True)
    return result


def parse_document(text):
    if type(text) is not str:raise ValueError('Literal decoded source required')
    # Only literal LF splits physical records; Unicode line-separator values
    # inside a FORM are preserved rather than interpreted as file framing.
    pieces=text.split('\n');physical=[v+'\n' for v in pieces[:-1]]+([pieces[-1]] if pieces[-1] else []);blocks=[];pending=[]
    for i,line in enumerate(physical,1):
        if line.rstrip('\r\n')=='':
            if pending:blocks.append(_block(pending,len(blocks)));pending=[]
            blocks.append(dict(block_ordinal=len(blocks),status='SEPARATOR',raw_lines=[line],source_line_ordinals=[i]))
        else:pending.append((i,line))
    if pending:blocks.append(_block(pending,len(blocks)))
    assert ''.join(raw for b in blocks for raw in b['raw_lines'])==text
    refused=sum(b['status']=='REFUSED_SCHEMA' for b in blocks);accepted=sum(b['status']=='ACCEPTED_STRUCTURAL_FORM' for b in blocks)
    return dict(status='PARTIAL_SCHEMA_REFUSAL' if refused else 'STRUCTURAL_FORM_COMPLETE' if accepted else 'NO_USABLE_TEXT',blocks=blocks,accepted_blocks=accepted,refused_blocks=refused,raw_source_roundtrip_exact=True,no_normalization_or_semantic_certification=True)
