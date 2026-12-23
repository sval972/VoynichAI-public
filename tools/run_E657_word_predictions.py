from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.partial_map_prediction import predict_word
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E657_'+n+'.json')['bindings'])
check_guard('E657_INDEPENDENT_PREDICTION_QUALIFICATION_AUDIT')
assert load('results/E657/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete']
p=load('data/metadata/E657_preregistration.json');out=Path('results/E657/v1/PREDICTIONS');out.mkdir(exist_ok=False);(out/'queries').mkdir()
lex=load('results/E590/v1/lexica.json');truth={t['case_id']:t for t in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};models={c['case_id']:c['spec'] for c in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')};classes={read(x)[0]['query_id']:read(x)[0]['classification'] for x in load('results/E654/v1/TRACES/summary.json')['query_paths']}
med=read('results/E653/v1/SOURCE/full_development_vocabulary.jsonl.gz')
for view,l in lex.items():
    assert len(l['words'])==len(l['plaintext_words'])==len(set(l['words']))
    lookup=dict(zip(l['unit_symbols'],l['unit_inventory']))
    assert [[lookup[c] for c in w] for w in l['words']]==l['plaintext_words']
paths=[];summaries=[];start=time.monotonic()
for source in load('results/E652/v1/TRACES/summary.json')['query_paths']:
    if Path(p['stop_marker']).exists() or time.monotonic()-start>p['phase_seconds']:break
    old,=read(source);cid=old['case_id'];qid=old['query_id'];t=truth[cid];view=t['view'];l=lex[view];s=models[cid]
    assert s['unit_inventory']==l['unit_inventory'] and s['plaintext_words']==l['plaintext_words']
    fitting=set(t['original_word_strings']);assert len(t['original_word_strings'])==42
    symbolmap=dict(zip(l['unit_symbols'],l['unit_inventory']))
    assert [[symbolmap[c] for c in w] for w in t['original_word_strings']]==t['intended_words']
    teacher=dict(t['actual_key']);assert [''.join(teacher[u] for u in us) for us in t['intended_words']]==t['true_raws']
    banks={'UNUSED_OLD_DICTIONARY':[dict(word=w,word_id=i,source_count=None,source_first_byte=None,source_first_span_index=None) for i,w in enumerate(l['words']) if w not in fitting]}
    if view=='AR_LETTERS':
        oldwords=set(l['words']);banks['MEDICAL_OUTSIDE_OLD_DICTIONARY']=[dict(word=r['word'],word_id=i,source_count=r['count'],source_first_byte=r['first_byte'],source_first_span_index=r['first_span_index']) for i,r in enumerate(med) if r['word'] not in oldwords and r['word'] not in fitting]
    for bank,words in banks.items():
        rows=[];counts=collections.Counter();weighted=collections.Counter();hidden_wrong=0;correct_units=0
        for w in words:
            r=predict_word(w['word'],l['unit_symbols'],l['unit_inventory'],old['original_partial_first_key'],t['actual_key'])
            rows.append(dict(**w,result=r));counts[r['status']]+=1
            if w['source_count'] is not None:weighted[r['status']]+=w['source_count']
            hidden_wrong+=r['status']=='EXACT' and bool(r['wrong_assigned_units'])
            correct_units+=r['status']=='EXACT' and not r['wrong_assigned_units']
            if r['status']!='TEACHER_UNDEFINED' and not r['missing_units'] and not r['wrong_assigned_units']:assert r['status']=='EXACT'
        target=out/'queries'/(qid+'_'+bank+'.jsonl.gz');savegz(target,rows);paths.append(target.as_posix())
        N=len(rows);defined=N-counts['TEACHER_UNDEFINED'];preds=counts['EXACT']+counts['WRONG']
        summaries.append(dict(query_id=qid,case_id=cid,arm_id=old['arm_id'],view=view,style=t['style'],k=t['k'],original_classification=classes[qid],bank=bank,path=target.as_posix(),word_types=N,status_counts=dict(counts),teacher_defined_types=defined,predictions=preds,exact_rate_among_predictions=None if not preds else counts['EXACT']/preds,exact_rate_among_defined=None if not defined else counts['EXACT']/defined,medical_source_token_weighted_counts=dict(weighted),exact_with_wrong_assigned_units=hidden_wrong,exact_all_word_units_correct=correct_units))
    assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE' if len({x['query_id'] for x in summaries})==67 else 'CENSORED',queries=len({x['query_id'] for x in summaries}),bank_questions=len(summaries),query_bank_summaries=summaries,prediction_paths=paths,seconds=time.monotonic()-start,no_key_padding_search_or_native_change=True,not_independent_holdout=True))
print(dict(queries=len({x['query_id'] for x in summaries}),bank_questions=len(summaries),seconds=time.monotonic()-start))

