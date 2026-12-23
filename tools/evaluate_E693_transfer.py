from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
import sys,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.E693_word_position_oracle import segmentation_count
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','exact_count_adapter_binding','qualification_code_freeze','qualification_output_freeze','transfer_code_freeze','design_freeze','input_freeze','prediction_freeze','evaluation_code_freeze']:verify_bindings(load('data/metadata/E693_'+n+'.json')['bindings'])
queries=read('results/E693/v1/INPUT/requests.jsonl.gz');truth={q['query_id']:q for q in read('results/E693/v1/INPUT/truth_only.jsonl.gz')};vocab=load('results/E693/v1/INPUT/vocabularies.json');sets={k:set(v) for k,v in vocab.items()};lengths={k:sorted({len(w) for w in v}) for k,v in vocab.items()};phase=load('results/E693/v1/PREDICTIONS/phase_receipt.json');rows=[];classes=[]
for q in queries:
    qid=q['query_id'];t=truth[qid];meta={k:q[k] for k in ['query_id','window_start','mechanism','withheld_K','lexicon']}
    if qid in phase['unprocessed_query_ids']:rows.append(dict(**meta,status='UNPROCESSED_PHASE'));continue
    if q['status']!='READY':rows.append(dict(**meta,status=q['status']));continue
    with gzip.open(Path('results/E693/v1/PREDICTIONS')/(qid+'.json.gz'),'rt',encoding='utf8') as f:p=json.load(f)['result']
    ws=sets[q['lexicon']];words=t['original_words'];covered=[w in ws for w in words];teacher_count=segmentation_count(t['projected_stream'],ws,lengths[q['lexicon']]);original_cuts_admitted=all(covered);teacher_indices=[];true_text_indices=[]
    for i,k in enumerate(p['compatible_keys']):
        key_equal=k['observed_key']==t['teacher_observed_key'];text_equal=k['projected_text']==t['projected_stream']
        if key_equal:teacher_indices.append(i)
        if text_equal:true_text_indices.append(i)
        classes.append(dict(query_id=qid,key_index=i,teacher_observed_map=key_equal,teacher_letterstream=text_equal,projected_text=k['projected_text'],observed_key=k['observed_key'],segmentation_count=k['segmentation']['count'],aligned_gap_comparator=k['aligned_gap_comparator']))
    assert len(teacher_indices)<=1
    if q['lexicon']=='FULL_ORACLE':assert teacher_count>0 and original_cuts_admitted
    if p['status']=='COMPLETE':assert bool(teacher_indices)==bool(teacher_count),'Complete search contradicts teacher feasibility'
    row=dict(**meta,status=p['status'],nodes=p['nodes_visited'],frontier_count=p['unexplored_frontier_count'],compatible_observed_maps=p['compatible_observed_maps'],distinct_projected_strings=p['distinct_projected_strings'],key_status=p['key_status'],reading_status=p['reading_status'],teacher_stream_compatible=teacher_count>0,teacher_stream_segmentation_count=teacher_count,original_word_occurrences=len(words),covered_original_word_occurrences=sum(covered),OOV_original_words=[dict(position=i,word=w) for i,(w,c) in enumerate(zip(words,covered,strict=True)) if not c],intended_word_cuts_admitted=original_cuts_admitted,teacher_observed_key_indices=teacher_indices,true_letterstream_key_indices=true_text_indices,teacher_found_by_search=bool(teacher_indices),true_letterstream_found_by_search=bool(true_text_indices),unique_teacher_key_recovery=p['status']=='COMPLETE' and p['compatible_observed_maps']==1 and bool(teacher_indices),unique_true_letterstream=p['status']=='COMPLETE' and p['distinct_projected_strings']==1 and bool(true_text_indices),wrong_observed_maps=p['compatible_observed_maps']-len(teacher_indices),wrong_letterstream_maps=p['compatible_observed_maps']-len(true_text_indices),aligned_compatible_maps=p['aligned_compatible_maps'],known_observed_literal_symbols=len(t['known_observed_literal_symbols']),unknown_observed_symbols=len(t['unknown_observed_symbols']),observed_alphabet=t['observed_symbols'],full_design_alphabet=t['full_design_alphabet'],source_characters=t['source_characters'],encoded_units=t['encoded_units'],inserted_nulls=t['inserted_nulls'],copy_occurrences=t['copy_occurrences'],strong_oracle_key_anchors=True,full_vocabulary_oracle=q['lexicon']=='FULL_ORACLE',boundary_truth_identified_by_search=False)
    rows.append(row)
ready=[r for r in rows if 'compatible_observed_maps' in r];summary=dict(utc=datetime.now(timezone.utc).isoformat(),queries=len(rows),processed_ready_queries=len(ready),status_counts=dict(Counter(r['status'] for r in rows)),teacher_stream_feasible=sum(r['teacher_stream_compatible'] for r in ready),teacher_key_found=sum(r['teacher_found_by_search'] for r in ready),true_letterstream_found=sum(r['true_letterstream_found_by_search'] for r in ready),unique_teacher_key_recoveries=sum(r['unique_teacher_key_recovery'] for r in ready),unique_true_letterstreams=sum(r['unique_true_letterstream'] for r in ready),compatible_observed_maps=sum(r['compatible_observed_maps'] for r in ready),wrong_observed_maps=sum(r['wrong_observed_maps'] for r in ready),wrong_letterstream_maps=sum(r['wrong_letterstream_maps'] for r in ready),aligned_maps=sum(r['aligned_compatible_maps'] for r in ready),complete_empty_queries=sum(r['status']=='COMPLETE' and r['compatible_observed_maps']==0 for r in ready),intended_cuts_admitted_queries=sum(r['intended_word_cuts_admitted'] for r in ready),no_native_or_authentic_ciphertext=True,no_score_or_answer_tuning=True)
out=Path('results/E693/v1/EVALUATION');out.mkdir(parents=True,exist_ok=False);dump(out/'all_query_outcomes.json',rows);savegz(out/'all_found_map_classes.jsonl.gz',classes);dump(out/'summary.json',summary);print(summary)
