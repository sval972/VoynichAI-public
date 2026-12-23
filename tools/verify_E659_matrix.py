from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E659_independent_lengths import verify_matching,verify_coverage
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze','output_freeze']:verify_bindings(load('data/metadata/E659_'+n+'.json')['bindings'])
check_guard('E659_TRAIN_DIRECTION_LENGTH_MATRIX')
out=Path('results/E659/v1/ANALYSIS');summary=load(out/'summary.json');assert summary['status']=='COMPLETE' and summary['questions']==216
questions=load('results/E659/v1/INPUT/questions.json');bycell={};counts=collections.Counter();old={(x['witness_view'],x['vocabulary_view'],x['max_expansion']):x for x in [load(p) for p in load('results/E655/v1/ANALYSIS/summary.json')['question_paths']]};oldrepro=0
for path,q in zip(summary['question_paths'],questions,strict=True):
    d=load(path);assert d['question']==q;r=d['result'];th={int(k):n for k,n in q['target_length_counts'].items()};sh={int(k):n for k,n in q['source_length_counts'].items()}
    if q['family']=='NATIVE_TO_PLAIN_ALLOW_COLLISIONS':verify_coverage(th,sh,q['L'],r)
    else:verify_matching(th,sh,q['L'],q['family'],r)
    key=(q['witness_view'],q['native_representation'],q['vocabulary_view'],q['L'],q['family']);assert key not in bycell;bycell[key]=r;counts[r['status']]+=1
    if q['native_representation']=='EVA_CODEPOINT' and q['family']=='PLAIN_TO_NATIVE':
        prior=old[(q['witness_view'],q['vocabulary_view'],q['L'])];rr=dict(r);rr.pop('direction');assert rr==prior['result'];oldrepro+=1
p=load('data/metadata/E659_preregistration.json')
for v in p['views']:
    for rep in p['representations']:
        for name in p['vocabularies']:
            for L in p['bounds']:
                E=bycell[v,rep,name,L,'PLAIN_TO_NATIVE'];D=bycell[v,rep,name,L,'NATIVE_TO_PLAIN_ALLOW_COLLISIONS'];DU=bycell[v,rep,name,L,'NATIVE_TO_PLAIN_WITH_UD']
                assert DU['status']!='LENGTH_RELAXATION_FEASIBLE' or D['status']=='LENGTH_COVERAGE_PASSED'
                if L==1:assert E['maximum_matched_types']==DU['maximum_matched_types']
            for family in ['PLAIN_TO_NATIVE','NATIVE_TO_PLAIN_WITH_UD']:
                fs=[bycell[v,rep,name,L,family]['maximum_matched_types'] for L in p['bounds']];assert fs==sorted(fs)
            deficits=[bycell[v,rep,name,L,'NATIVE_TO_PLAIN_ALLOW_COLLISIONS']['unsupported_target_types'] for L in p['bounds']];assert deficits==sorted(deficits,reverse=True)
assert oldrepro==36 and counts==summary['counts']
dump(out/'independent_matrix_audit.json',dict(all_complete=True,status='pass_all_direction_specific_necessary_certificates',questions=216,counts=dict(counts),old_E655_exact_reproductions=36,P1='PASS',P2='PASS',P3='PASS',P4='PASS',no_flow_producer_import=True));print(dict(questions=216,counts=dict(counts)))

