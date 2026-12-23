from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E660_independent_powers import edge,verify_feature_matching,verify_feature_coverage
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze','output_freeze']:verify_bindings(load('data/metadata/E660_'+n+'.json')['bindings'])
check_guard('E660_TRAIN_WORD_POWER_MATRIX')
out=Path('results/E660/v1/ANALYSIS');s=load(out/'summary.json');assert s['status']=='COMPLETE' and s['questions']==216
old={x['question']['question_id']:x for x in [load(p) for p in load('results/E659/v1/ANALYSIS/summary.json')['question_paths']]};native=read('results/E660/v1/INPUT/native_type_powers.jsonl.gz');counts=collections.Counter();cells={};new_exclusions=[];newly_unsupported=[]
for path,q in zip(s['question_paths'],load('results/E660/v1/INPUT/questions.json'),strict=True):
    c=load(path);assert c['question']==q;r=c['result'];th={tuple(x['feature']):x['types'] for x in q['target_feature_counts']};sh={tuple(x['feature']):x['types'] for x in q['source_feature_counts']};prior=old[q['question_id']]['result']
    if q['family']=='NATIVE_TO_PLAIN_ALLOW_COLLISIONS':
        verify_feature_coverage(th,sh,q['L'],r);assert r['unsupported_target_types']>=prior['unsupported_target_types'];before=prior['status']=='LENGTH_COVERAGE_PASSED';after=r['status']=='FEATURE_COVERAGE_PASSED'
    else:
        verify_feature_matching(th,sh,q['L'],q['family'],r);assert r['maximum_matched_types']<=prior['maximum_matched_types'];before=prior['status']=='LENGTH_RELAXATION_FEASIBLE';after=r['status']=='FEATURE_RELAXATION_FEASIBLE'
    assert before or not after
    if before and not after:new_exclusions.append(q['question_id'])
    unsupported=[t for t in sorted(th) if not any(edge(t,u,q['L'],q['family']) for u in sh)]
    members=[dict(word=x['word'],feature=[x['power']['length'],x['power']['maximal_exponent']],occurrences=x['occurrences'],prior_type_ledger_index=x['prior_type_ledger_index']) for x in native if x['view']==q['witness_view'] and x['representation']==q['native_representation'] and (x['power']['length'],x['power']['maximal_exponent']) in unsupported]
    assert c['no_edge_native_word_types']==members and c['word_membership_is_no_eligible_feature_not_error_label']
    if q['family']=='NATIVE_TO_PLAIN_ALLOW_COLLISIONS':
        old_no=set(prior['unsupported_target_lengths']);new=[x for x in members if x['feature'][0] not in old_no]
        if new:newly_unsupported.append(dict(question_id=q['question_id'],word_types=new))
    key=(q['witness_view'],q['native_representation'],q['vocabulary_view'],q['L'],q['family']);assert key not in cells;cells[key]=r;counts[r['status']]+=1
for v,rep,name,L,fam in cells:
    if fam=='NATIVE_TO_PLAIN_WITH_UD' and cells[v,rep,name,L,fam]['status']=='FEATURE_RELAXATION_FEASIBLE':assert cells[v,rep,name,L,'NATIVE_TO_PLAIN_ALLOW_COLLISIONS']['status']=='FEATURE_COVERAGE_PASSED'
    if L==4:
        if fam=='NATIVE_TO_PLAIN_ALLOW_COLLISIONS':
            ds=[cells[v,rep,name,n,fam]['unsupported_target_types'] for n in [1,2,4]];assert ds==sorted(ds,reverse=True)
        else:
            fs=[cells[v,rep,name,n,fam]['maximum_matched_types'] for n in [1,2,4]];assert fs==sorted(fs)
assert counts==s['counts']
dump(out/'new_exclusions_and_support_members.json',dict(new_exclusion_question_ids=new_exclusions,newly_unsupported_collision_cases=newly_unsupported,not_transcription_error_or_token_removal=True))
dump(out/'independent_matrix_audit.json',dict(all_complete=True,status='pass_all_feature_certificates_and_length_refinement',questions=216,counts=dict(counts),new_exclusion_question_ids=new_exclusions,new_exclusions=len(new_exclusions),P1='PASS',P2='PASS',P3='PASS',P4='NOT_ASSUMED_DIRECTIONAL_DIVISIBILITY_DIFFERS',no_flow_producer_import=True));print(dict(questions=216,new_exclusions=len(new_exclusions),counts=dict(counts)))

