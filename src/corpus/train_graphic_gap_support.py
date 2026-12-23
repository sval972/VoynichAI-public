"""Marker-preserving support cohort; no token-length or endpoint effect estimates."""
import re
from collections import Counter,defaultdict
LETTERS=frozenset('abcdefghijklmnopqrstuvxyz')
TAG=re.compile(r'<([^<>]*)>')

def project_row(row,index,split):
    # This gate precedes every body-derived field access, including old flags.
    if row['split']!='train' or split[row['folio_group']]['split']!='train':raise ValueError('Protected input')
    if row['page'] not in split[row['folio_group']]['pages']:raise ValueError('Misowned source page')
    base=dict(source_row_index=index,source_id=row['source_id'],locus_id=row['locus_id'],page=row['page'],folio_group=row['folio_group'],role=row['locus_type'],locator=row['locator'])
    if row['source_id'] not in ('ZL','IT') or row['transcriber'] not in ('',None):raise ValueError('Unexpected witness')
    if row['locus_type'] not in ('P0','P1'):return dict(**base,status='NOT_PROSE')
    other=sorted(set(row['line_analysis_exclusions'])-{'drawing_interruption'})
    if other:return dict(**base,status='OLD_EXCLUSIONS',reasons=other)
    if row['alphabet'] not in ('Eva-','EvaT') or row['invalid_locus']:raise ValueError('Inconsistent old eligibility')
    text=row['raw_text'];tags=list(TAG.finditer(text))
    if any(m[1] not in ('%','$','-') and not re.fullmatch(r'@[A-Z]=.',m[1]) for m in tags):return dict(**base,status='UNAPPROVED_INLINE_ANNOTATION')
    corridors=[];markers=[];words=[];wordindices=[];buffer=[];i=0
    def flush_word():
        nonlocal buffer
        if not buffer:raise ValueError('Empty token in admitted row')
        words.append(''.join(c for c,j in buffer));wordindices.append([j for c,j in buffer]);buffer=[]
    def flush_corridor():
        nonlocal words,wordindices
        if buffer:flush_word()
        if not words:raise ValueError('Empty corridor in admitted row')
        corridors.append(dict(corridor_index=len(corridors),tokens=words,token_source_indices=wordindices,raw_envelope=[wordindices[0][0],wordindices[-1][-1]+1]));words=[];wordindices=[]
    while i<len(text):
        c=text[i]
        if c=='<':
            m=TAG.match(text,i)
            if not m:raise ValueError('Malformed inline annotation')
            if m[1]=='-':
                flush_corridor();markers.append(dict(start=m.start(),end=m.end(),before_corridor=len(corridors)-1,literal=m[0]))
            i=m.end();continue
        if c.isspace():i+=1;continue
        if c=='.':flush_word()
        elif c in LETTERS:buffer.append((c,i))
        else:raise ValueError('Unexpected character in admitted source row')
        i+=1
    flush_corridor();flattened=[word for s in corridors for word in s['tokens']]
    assert flattened==row['strict_tokens'] and len(flattened)>=3
    assert bool(markers)==('drawing_interruption' in row['flags'])
    events=[j for j in range(len(markers)) if len(corridors[j]['tokens'])>=3 and len(corridors[j+1]['tokens'])>=3]
    return dict(**base,status='ADMITTED',paragraph_start=row['paragraph_start'],paragraph_end=row['paragraph_end'],corridors=corridors,markers=markers,eligible_gap_indices=events,ordinary_candidate=not markers and len(flattened)>=6)

def pair_rows(projected):
    index={};by_locus=defaultdict(dict)
    for r in projected:
        key=r['source_id'],r['locus_id']
        if key in index:raise ValueError('Duplicate source/locus')
        index[key]=r;by_locus[r['locus_id']][r['source_id']]=r
    pairs=[]
    for locus,by in sorted(by_locus.items()):
        rows=list(by.values());assert len({(r['page'],r['folio_group']) for r in rows})==1
        base=dict(locus_id=locus,page=rows[0]['page'],folio_group=rows[0]['folio_group'],source_row_indices={s:by[s]['source_row_index'] if s in by else None for s in ('ZL','IT')})
        if len(by)!=2:status='MISSING_WITNESS'
        elif (by['ZL']['role'],by['ZL']['locator'])!=(by['IT']['role'],by['IT']['locator']):status='ROLE_OR_LOCATOR_DISAGREE'
        elif any(r['status']!='ADMITTED' for r in rows):status='WITNESS_UNREADY'
        elif any(by['ZL'][k]!=by['IT'][k] for k in ('paragraph_start','paragraph_end')):status='PARAGRAPH_DISAGREE'
        elif [w for s in by['ZL']['corridors'] for w in s['tokens']]!=[w for s in by['IT']['corridors'] for w in s['tokens']]:status='WORDS_DISAGREE'
        elif [s['tokens'] for s in by['ZL']['corridors']]!=[s['tokens'] for s in by['IT']['corridors']]:status='MARKER_LAYOUT_DISAGREE'
        else:status='PAIRED_EXACT'
        p=dict(**base,status=status)
        if status=='PAIRED_EXACT':
            z=by['ZL'];assert z['eligible_gap_indices']==by['IT']['eligible_gap_indices'] and z['ordinary_candidate']==by['IT']['ordinary_candidate']
            p.update(gap_indices=z['eligible_gap_indices'],ordinary_candidate=z['ordinary_candidate'],corridor_token_counts=[len(s['tokens']) for s in z['corridors']])
        pairs.append(p)
    return pairs

def support_inventory(projected,pairs):
    controls=defaultdict(list)
    for p in pairs:
        if p['status']=='PAIRED_EXACT' and p['ordinary_candidate']:controls[p['page']].append(p['locus_id'])
    events=[]
    for p in pairs:
        if p['status']!='PAIRED_EXACT':continue
        for gap in p['gap_indices']:
            events.append(dict(locus_id=p['locus_id'],page=p['page'],folio_group=p['folio_group'],gap_index=gap,adjacent_corridor_token_counts=p['corridor_token_counts'][gap:gap+2],source_row_indices=p['source_row_indices'],same_page_ordinary_loci=controls[p['page']],same_page_control_available=bool(controls[p['page']])))
    supported=[e for e in events if e['same_page_control_available']];groups={e['folio_group'] for e in events};sgroups={e['folio_group'] for e in supported}
    r1=len(events)>=30 and len(groups)>=5;r2=len(supported)>=30 and len(sgroups)>=5
    counts=lambda rr:dict(sorted(Counter(r['status'] for r in rr).items()))
    summary=dict(row_count=len(projected),row_dispositions_by_witness={s:counts([r for r in projected if r['source_id']==s]) for s in ('ZL','IT')},pair_statuses=counts(pairs),paired_gap_events=len(events),paired_gap_physical_groups=len(groups),same_page_control_supported_events=len(supported),same_page_supported_physical_groups=len(sgroups),paired_ordinary_loci=sum(len(v) for v in controls.values()),R1='PASS' if r1 else 'FAIL',R2='PASS' if r2 else 'FAIL',future_effect_test='READY_FOR_SEPARATE_PREREGISTRATION' if r1 and r2 else 'NOT_READY_NOT_RUN',no_effect_metrics_computed=True,no_physical_or_semantic_truth=True)
    return dict(summary=summary,gap_events=events,ordinary_loci_by_page=dict(sorted(controls.items())))
