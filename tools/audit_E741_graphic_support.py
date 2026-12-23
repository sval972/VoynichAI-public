"""Independent raw-index projection/joins; no producer parser imports."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
import re,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E741_'+name+'.json')['bindings'])
check_guard('E741_TRAIN_GRAPHIC_SUPPORT');split=load('data/metadata/folio_split.json');raw=readgz('results/E719/v1/TRAIN_source_rows.jsonl.gz');observed=readgz('results/E741/v1/row_support.jsonl.gz');assert len(raw)==len(observed)==5464
expected=[];token_indices_checked=0;raw_marker_spans=0
for i,(r,seen) in enumerate(zip(raw,observed)):
    assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
    base=dict(source_row_index=i,source_id=r['source_id'],locus_id=r['locus_id'],page=r['page'],folio_group=r['folio_group'],role=r['locus_type'],locator=r['locator']);assert r['source_id'] in ('ZL','IT') and r['transcriber'] in (None,'')
    other=sorted(e for e in set(r['line_analysis_exclusions']) if e!='drawing_interruption')
    if r['locus_type'] not in ('P0','P1'):e=dict(**base,status='NOT_PROSE')
    elif other:e=dict(**base,status='OLD_EXCLUSIONS',reasons=other)
    else:
        body=r['raw_text'];tags=list(re.finditer(r'<([^<>]*)>',body))
        if any(m[1] not in ('%','$','-') and re.fullmatch(r'@[A-Z]=.',m[1]) is None for m in tags):e=dict(**base,status='UNAPPROVED_INLINE_ANNOTATION')
        else:
            gaps=[m for m in tags if m[1]=='-'];excluded={j for m in tags for j in range(m.start(),m.end())};bounds=list(zip([0]+[m.end() for m in gaps],[m.start() for m in gaps]+[len(body)]));segments=[]
            for si,(start,end) in enumerate(bounds):
                indices=[j for j in range(start,end) if j not in excluded and not body[j].isspace()];clean=''.join(body[j] for j in indices);assert re.fullmatch(r'[abcdefghijklmnopqrstuvxyz]+(?:\.[abcdefghijklmnopqrstuvxyz]+)*',clean)
                tokens=[];positions=[]
                for m in re.finditer(r'[^.]+',clean):tokens.append(m[0]);positions.append(indices[m.start():m.end()]);token_indices_checked+=len(positions[-1])
                segments.append(dict(corridor_index=si,tokens=tokens,token_source_indices=positions,raw_envelope=[positions[0][0],positions[-1][-1]+1]))
            markers=[dict(start=m.start(),end=m.end(),before_corridor=j,literal=body[m.start():m.end()]) for j,m in enumerate(gaps)];raw_marker_spans+=len(markers)
            assert [w for s in segments for w in s['tokens']]==r['strict_tokens'] and bool(markers)==('drawing_interruption' in r['flags'])
            events=[j for j in range(len(markers)) if len(segments[j]['tokens'])>=3 and len(segments[j+1]['tokens'])>=3]
            e=dict(**base,status='ADMITTED',paragraph_start=r['paragraph_start'],paragraph_end=r['paragraph_end'],corridors=segments,markers=markers,eligible_gap_indices=events,ordinary_candidate=not markers and len(r['strict_tokens'])>=6)
    assert e==seen,(i,r['locus_id']);expected.append(e)
bylocus=defaultdict(dict)
for r in expected:assert r['source_id'] not in bylocus[r['locus_id']];bylocus[r['locus_id']][r['source_id']]=r
pairs=[]
for locus,by in sorted(bylocus.items()):
    rr=list(by.values());assert len({(r['page'],r['folio_group']) for r in rr})==1
    p=dict(locus_id=locus,page=rr[0]['page'],folio_group=rr[0]['folio_group'],source_row_indices={s:by[s]['source_row_index'] if s in by else None for s in ('ZL','IT')})
    if set(by)!={'ZL','IT'}:status='MISSING_WITNESS'
    elif (by['ZL']['role'],by['ZL']['locator'])!=(by['IT']['role'],by['IT']['locator']):status='ROLE_OR_LOCATOR_DISAGREE'
    elif any(r['status']!='ADMITTED' for r in rr):status='WITNESS_UNREADY'
    elif (by['ZL']['paragraph_start'],by['ZL']['paragraph_end'])!=(by['IT']['paragraph_start'],by['IT']['paragraph_end']):status='PARAGRAPH_DISAGREE'
    else:
        z=[s['tokens'] for s in by['ZL']['corridors']];it=[s['tokens'] for s in by['IT']['corridors']]
        if sum(z,[])!=sum(it,[]):status='WORDS_DISAGREE'
        elif z!=it:status='MARKER_LAYOUT_DISAGREE'
        else:status='PAIRED_EXACT';p.update(gap_indices=by['ZL']['eligible_gap_indices'],ordinary_candidate=by['ZL']['ordinary_candidate'],corridor_token_counts=[len(s) for s in z])
    p['status']=status;pairs.append(p)
assert pairs==readgz('results/E741/v1/locus_pairs.jsonl.gz');controls=defaultdict(list)
for p in pairs:
    if p['status']=='PAIRED_EXACT' and p['ordinary_candidate']:controls[p['page']].append(p['locus_id'])
events=[]
for p in pairs:
    if p['status']!='PAIRED_EXACT':continue
    for j in p['gap_indices']:events.append(dict(locus_id=p['locus_id'],page=p['page'],folio_group=p['folio_group'],gap_index=j,adjacent_corridor_token_counts=p['corridor_token_counts'][j:j+2],source_row_indices=p['source_row_indices'],same_page_ordinary_loci=controls[p['page']],same_page_control_available=bool(controls[p['page']])))
assert events==readgz('results/E741/v1/gap_events.jsonl.gz') and dict(sorted(controls.items()))==load('results/E741/v1/ordinary_loci_by_page.json')
supported=[e for e in events if e['same_page_control_available']];s=load('results/E741/v1/summary.json');assert s['row_count']==len(expected)
for source in ('ZL','IT'):assert s['row_dispositions_by_witness'][source]==dict(sorted(Counter(r['status'] for r in expected if r['source_id']==source).items()))
assert s['pair_statuses']==dict(sorted(Counter(p['status'] for p in pairs).items()))
assert s['paired_gap_events']==len(events)==20 and s['paired_gap_physical_groups']==len({e['folio_group'] for e in events})==11 and s['same_page_control_supported_events']==len(supported)==1 and s['same_page_supported_physical_groups']==len({e['folio_group'] for e in supported})==1 and s['paired_ordinary_loci']==sum(map(len,controls.values()))==312
assert s['R1']==s['R2']=='FAIL' and s['future_effect_test']=='NOT_READY_NOT_RUN'
assert load('results/E741/v1/scientific_tests.json')['all_complete'] and load('results/E741/v1/scientific_tests.json')['tests']==17
assert load('data/metadata/E741_exposure_log.json')['validation_or_test_body_reads']==0
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',R1='FAIL',R2='FAIL',future_effect_test='NOT_READY_NOT_RUN',TRAIN_rows_checked=len(raw),locus_pairs_checked=len(pairs),raw_marker_spans_checked=raw_marker_spans,source_character_indices_checked=token_indices_checked,paired_gap_events=20,paired_gap_groups=11,same_page_supported_events=1,same_page_supported_groups=1,paired_ordinary_loci=312,producer_parser_helpers_imported=False,method='Independent raw-tag mask/index projection and literal token/corridor joins, full source/candidate/control/gate replay',no_effect_or_physical_truth_claim=True)
p=Path('results/E741/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)
