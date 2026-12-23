from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E655_independent_capacity import verify_capacity
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','preparation_code_freeze','input_freeze','input_audit_freeze','output_freeze']:verify_bindings(load('data/metadata/E655_'+n+'.json')['bindings'])
check_guard('E655_TRAIN_LENGTH_CAPACITY_MATRIX');out=Path('results/E655/v1/ANALYSIS');s=load(out/'summary.json');questions={c['question_id']:c for c in load('results/E655/v1/INPUT/questions.json')};old={(r['witness_view'],r['vocabulary_view']) for r in load('results/E596/v1/capacity_matrix.json') if r['status']=='EXCLUDED_FIXED_FUNCTIONAL_VOCABULARY'};assert len(old)==5;counts=collections.Counter();stronger=[];global_excluded=[];matched={};seen=set()
for path in s['question_paths']:
    d=load(path);qid=d['question_id'];assert qid not in seen;seen.add(qid);c=questions[qid];r=d['result'];assert all(d[k]==c[k] for k in ['witness_view','vocabulary_view','max_expansion','total_type_capacity_excluded']) and d['no_key_search_or_language_claim']
    if c['supported']:
        target={int(k):v for k,v in c['target_length_counts'].items()};source={int(k):v for k,v in c['source_length_counts'].items()};verify_capacity(target,source,c['max_expansion'],r);matched.setdefault(c['witness_view']+'|'+c['vocabulary_view'],{})[c['max_expansion']]=r['maximum_matched_types']
        if (c['witness_view'],c['vocabulary_view']) in old:assert r['status']=='LENGTH_RELAXATION_EXCLUDED'
        if r['status']=='LENGTH_RELAXATION_EXCLUDED':
            (global_excluded if c['total_type_capacity_excluded'] else stronger).append(qid)
    else:assert r==dict(status='NOT_READY',reasons=c['not_ready_reasons'])
    counts[r['status']]+=1
assert s['status']=='COMPLETE_EXECUTION' and seen==set(questions) and len(seen)==36 and dict(counts)==s['counts']
for values in matched.values():
    seq=[values[L] for L in [1,2,4] if L in values];assert seq==sorted(seq)
dump(out/'independent_matrix_audit.json',dict(status='pass_all_literal_matching_and_deficient_subset_certificates',all_complete=True,questions=36,counts=dict(counts),old_total_capacity_pairs_preserved=5,total_capacity_excluded_questions=global_excluded,additional_length_only_exclusions=stronger,matching_monotone_in_L=True,positive_match_not_encoding=True,no_maxflow_or_matching_producer_import=True));print(dict(status='AUDITED_MATRIX',counts=dict(counts),additional_length_only_exclusions=stronger))
