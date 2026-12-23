from hashlib import sha256
from fractions import Fraction as F

VARIANTS=('FULL','MODE','FULL_POSITION')

def fold(page):return int.from_bytes(sha256(('E267-page-events-v1\0'+page).encode('utf-8')).digest(),'big')%5

def decision(r):
    reason='ORIGINAL_'+r['status'] if r['status']!='accepted' else ('EMPTY_FORM' if not r['facs'] or not r['dipl'] else ('NO_PAGE_EVENT' if r['page_event_path'] is None else None))
    return dict(record_id=r['record_id'],source_path=r['source_path'],byte_start=r['byte_start'],byte_end=r['byte_end'],page_event_path=r['page_event_path'],original_status=r['status'],eligible=reason is None,excluded_reason=reason,fold=fold(r['page_event_path']) if reason is None else None)

def toy_record(chunks,pairs):
    raw=chunks[0];expanded=chunks[0];spans=[]
    for i,(sign,text) in enumerate(pairs):
        raw+=sign+chunks[i+1];expanded+=text+chunks[i+1];spans.append(dict(facs=dict(text=sign),dipl=dict(text=text)))
    return dict(outside_chunks=chunks,spans=spans,facs=raw,dipl=expanded)

def toy_training():
    return [toy_record(['','b',''],[('x','a'),('y','a')]),toy_record(['',''],[('x','b')]),toy_record(['a',''],[('z','bb')]),toy_record(['',''],[('zz','ab')]),toy_record(['','',''],[('x','a'),('y','b')]),toy_record(['aa'],[]),toy_record(['',''],[('x','a')])]

def metric(rows,variant):
    groups={}
    for r in rows:groups.setdefault(r['original_reference']['page_event_path'],[]).append(r['models'][variant]['nll_bits'])
    return dict(records=len(rows),pages=len(groups),total_bits=sum(r['models'][variant]['nll_bits'] for r in rows),bits_per_word=sum(r['models'][variant]['nll_bits'] for r in rows)/len(rows) if rows else None,equal_page_bits_per_word=sum(sum(v)/len(v) for v in groups.values())/len(groups) if groups else None,page_metrics={g:dict(records=len(v),total_bits=sum(v),bits_per_word=sum(v)/len(v)) for g,v in sorted(groups.items())})

def summarize(rows,decisions):
    eligible=len(rows);changed=[r for r in rows if r['changed']];coverage={};comparisons={}
    for label in VARIANTS:
        supported=[r for r in rows if r['models'][label]['supported']];cs=[r for r in changed if r['models'][label]['supported']]
        coverage[label]=dict(eligible_records=eligible,changed_records=len(changed),supported_records=len(supported),unsupported_records=eligible-len(supported),supported_changed_records=len(cs),unsupported_changed_records=len(changed)-len(cs),changed_coverage=len(cs)/len(changed) if changed else None,full_set_mean_bits=metric(supported,label)['bits_per_word'] if len(supported)==eligible else None,full_set_loss_infinite=len(supported)!=eligible,supported_only_metrics=metric(supported,label))
    for other in ('MODE','FULL_POSITION'):
        common=[r for r in rows if r['models']['FULL']['supported'] and r['models'][other]['supported']]
        comparisons['FULL_vs_'+other]={scope:{label:metric([r for r in common if scope=='ALL' or r['changed']],label) for label in ('FULL',other)} for scope in ('ALL','CHANGED')}
    pos=comparisons['FULL_vs_FULL_POSITION']
    predictions=dict(FULL_changed_coverage_at_least_95pct=coverage['FULL']['changed_coverage'] is not None and coverage['FULL']['changed_coverage']>=.95,MODE_unsupported_changed_at_least_10pct=bool(changed) and coverage['MODE']['unsupported_changed_records']/len(changed)>=.10,FULL_POSITION_beats_FULL_token_and_equal_page_all_and_changed=all(pos[scope]['FULL_POSITION']['records'] and pos[scope]['FULL_POSITION']['bits_per_word']<pos[scope]['FULL']['bits_per_word'] and pos[scope]['FULL_POSITION']['equal_page_bits_per_word']<pos[scope]['FULL']['equal_page_bits_per_word'] for scope in ('ALL','CHANGED')))
    return dict(original_records=len(decisions),eligible_records=eligible,changed_records=len(changed),original_pages=len({r['original_reference']['page_event_path'] for r in rows}),excluded_records=len(decisions)-eligible,coverage=coverage,common_support_comparisons=comparisons,predictions=predictions,joint_descriptive_pass=all(predictions.values()),conditional_on_supplied_editorial_expansion=True,globally_exposed_developmental_source=True,no_native_or_unknown_plaintext_decoding=True)
