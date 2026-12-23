from pathlib import Path
import sys,collections,json,gzip
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','output_freeze']:verify_bindings(load('data/metadata/E657_'+n+'.json')['bindings'])
check_guard('E657_SAVED_MAP_NEW_WORD_PREDICTIONS')
def read(p):
    with gzip.open(p,'rt',encoding='utf8') as f:return [json.loads(l) for l in f]
out=Path('results/E657/v1/PREDICTIONS');s=load(out/'summary.json');assert s['status']=='COMPLETE' and s['queries']==67
lex=load('results/E590/v1/lexica.json');truth={r['case_id']:r for r in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')}
old={read(p)[0]['query_id']:read(p)[0] for p in load('results/E652/v1/TRACES/summary.json')['query_paths']}
classes={read(p)[0]['query_id']:read(p)[0]['classification'] for p in load('results/E654/v1/TRACES/summary.json')['query_paths']}
med=read('results/E653/v1/SOURCE/full_development_vocabulary.jsonl.gz')
seen=set();total=0;p2queries=[];allcounts=collections.Counter();proofexact=0;unknown=0;not_fitted=True
for c in s['query_bank_summaries']:
    qid=c['query_id'];bank=c['bank'];assert (qid,bank) not in seen;seen.add((qid,bank))
    prior=old[qid];t=truth[prior['case_id']];view=t['view'];l=lex[view];mapping=dict(zip(l['unit_symbols'],l['unit_inventory']))
    assert c['case_id']==prior['case_id'] and c['arm_id']==prior['arm_id'] and c['view']==view and c['style']==t['style'] and c['k']==t['k'] and c['original_classification']==classes[qid]
    fit=set(t['original_word_strings']);assert len(t['original_word_strings'])==42
    assert [[mapping[ch] for ch in w] for w in t['original_word_strings']]==t['intended_words']
    assert [[mapping[ch] for ch in w] for w in l['words']]==l['plaintext_words']
    if bank=='UNUSED_OLD_DICTIONARY':
        expected=[dict(word=w,word_id=i,source_count=None,source_first_byte=None,source_first_span_index=None) for i,w in enumerate(l['words']) if w not in fit]
    else:
        assert bank=='MEDICAL_OUTSIDE_OLD_DICTIONARY' and view=='AR_LETTERS';oldset=set(l['words'])
        expected=[dict(word=x['word'],word_id=i,source_count=x['count'],source_first_byte=x['first_byte'],source_first_span_index=x['first_span_index']) for i,x in enumerate(med) if x['word'] not in oldset and x['word'] not in fit]
    rows=read(c['path']);assert len(rows)==len(expected)==len({r['word'] for r in rows})
    counts=collections.Counter();weighted=collections.Counter();coincidental=0;clean=0
    partial=dict(prior['original_partial_first_key']);teacher=dict(t['actual_key'])
    assert set(teacher)==set(l['unit_inventory']) and set(partial)<=set(teacher)
    assert [''.join(teacher[u] for u in us) for us in t['intended_words']]==t['true_raws']
    for r,w in zip(rows,expected,strict=True):
        assert {k:r[k] for k in w}==w and w['word'] not in fit
        outside=sorted({ch for ch in w['word'] if ch not in mapping})
        if outside:
            e=dict(status='TEACHER_UNDEFINED',unknown_characters=outside,word_units=None,missing_units=None,wrong_assigned_units=None,prediction=None,truth=None);unknown+=1
        else:
            seq=[mapping[ch] for ch in w['word']];unbound=sorted({u for u in seq if u not in partial});diff=sorted({u for u in seq if u in partial and partial[u]!=teacher[u]})
            truthraw=''.join(teacher[u] for u in seq);pred=None if unbound else ''.join(partial[u] for u in seq)
            status='ABSTAIN_UNASSIGNED' if unbound else 'EXACT' if pred==truthraw else 'WRONG'
            e=dict(status=status,unknown_characters=[],word_units=seq,missing_units=unbound,wrong_assigned_units=diff,prediction=pred,truth=truthraw)
            if not unbound and not diff:assert status=='EXACT';proofexact+=1
        assert r['result']==e
        counts[e['status']]+=1;allcounts[e['status']]+=1;total+=1
        if w['source_count'] is not None:weighted[e['status']]+=w['source_count']
        coincidental+=e['status']=='EXACT' and bool(e['wrong_assigned_units']);clean+=e['status']=='EXACT' and not e['wrong_assigned_units']
    assert c['word_types']==len(rows) and c['status_counts']==dict(counts) and c['medical_source_token_weighted_counts']==dict(weighted) and c['exact_with_wrong_assigned_units']==coincidental and c['exact_all_word_units_correct']==clean
    defined=len(rows)-counts['TEACHER_UNDEFINED'];predictions=counts['EXACT']+counts['WRONG']
    assert c['teacher_defined_types']==defined and c['predictions']==predictions and c['exact_rate_among_predictions']==(None if not predictions else counts['EXACT']/predictions) and c['exact_rate_among_defined']==(None if not defined else counts['EXACT']/defined)
    if bank=='UNUSED_OLD_DICTIONARY' and classes[qid]=='FULLY_RECOVERED_OBSERVED_MAPPING' and (counts['ABSTAIN_UNASSIGNED'] or counts['WRONG']):p2queries.append(qid)
expectedseen={(qid,'UNUSED_OLD_DICTIONARY') for qid in old}|{(qid,'MEDICAL_OUTSIDE_OLD_DICTIONARY') for qid,p in old.items() if truth[p['case_id']]['view']=='AR_LETTERS'}
assert seen==expectedseen and s['bank_questions']==len(seen) and s['prediction_paths']==[c['path'] for c in s['query_bank_summaries']]
dump(out/'independent_prediction_audit.json',dict(status='pass_all_fixed_map_new_word_predictions',all_complete=True,queries=67,bank_questions=len(seen),word_equations_verified=total,descriptive_repeated_query_word_counts=dict(allcounts),correct_assigned_unit_guarantees_verified=proofexact,teacher_undefined_questions=unknown,P1_correctness='PASS',P2_observed_recovery_does_not_ensure_new_word_prediction='PASS' if p2queries else 'FAIL',P2_queries=sorted(p2queries),all_source_bank_exclusions_verified=True,no_producer_import=True,no_native_or_hidden_holdout_claim=True))
print(dict(queries=67,bank_questions=len(seen),word_equations=total,P2_queries=len(p2queries)))

