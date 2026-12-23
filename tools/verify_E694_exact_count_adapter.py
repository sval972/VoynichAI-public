from pathlib import Path
from math import comb
import sys,ast,copy
sys.path.insert(0,str(Path.cwd()))
from tools.E692_exhaustive_stream_oracle import check_result,boundary_masks
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in Path('data/metadata').glob('E694*.json'):
    d=load(p)
    if 'bindings' in d:verify_bindings(d['bindings'])
check_guard('E694_EXACT_SEGMENT_COUNT_PARITY_QUALIFICATION');old=ast.parse(Path('src/statistics/joint_stream_key.py').read_text(encoding='utf8'));new=ast.parse(Path('src/statistics/joint_stream_key_fast_counts.py').read_text(encoding='utf8'));a=copy.deepcopy(next(n for n in old.body if isinstance(n,ast.FunctionDef) and n.name=='infer_stream_keys'));b=copy.deepcopy(next(n for n in new.body if isinstance(n,ast.FunctionDef) and n.name=='infer_stream_keys_fast_counts'));b.name=a.name
for n in ast.walk(b):
    if isinstance(n,ast.Name) and n.id=='segmentation_counts_by_lengths':n.id='segmentations'
assert ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False)
prior=read('results/E692/v1/QUALIFICATION/all_questions.jsonl.gz');current=read('results/E694/v1/QUALIFICATION/all_parity_questions.jsonl.gz');assert len(prior)==len(current)==1024
for p,q in zip(prior,current,strict=True):
    assert q['case']==p['question']['case'] and q['base_result']==p['result'] and q['alternate_result']==p['alternate_result'];check_result(p['question'],q['base_result']);check_result(dict(p['question'],gap_positions=p['alternate_gap_positions']),q['alternate_result'])
prior=load('results/E692/v1/EXAMPLES/all_fixed_examples.json');current=load('results/E694/v1/QUALIFICATION/fixed_example_parity.json');assert len(prior)==len(current)==11
for p,q in zip(prior,current,strict=True):assert q['name']==p['name'] and q['result']==p['result'];check_result(p['question'],q['result'])
def compositions(n,M):
    # Inclusion-exclusion over positive bounded parts, not the producer recurrence.
    return sum((-1)**j*comb(k,j)*comb(n-j*M-1,k-1) for k in range(1,n+1) for j in range(min(k,(n-k)//M)+1))
for n,M,expected in [(1,1,1),(2,1,1),(2,2,2),(3,2,3),(4,2,5),(3,3,4),(4,4,8),(5,1,1)]:assert compositions(n,M)==expected
stress=read('results/E694/v1/QUALIFICATION/all_stress_questions.jsonl.gz');assert len(stress)==2
for row,(M,text) in zip(stress,[(8,'ABC'*12),(9,'CBACAB'*10)],strict=True):
    assert row['max_word_length']==M and row['text']==text;words=row['words'];assert len(words)==sum(3**i for i in range(1,M+1)) and len(set(words))==len(words) and all(set(w)<=set('ABC') and 1<=len(w)<=M for w in words);assert row['old_result']==row['new_result'] and row['new_result']['count']==row['independent_composition_count']==compositions(len(text),M)
    for cuts in row['new_result']['boundary_witnesses']:
        assert cuts[-1]==len(text) and len(set(cuts))==len(cuts);start=0
        for end in cuts:assert start<end and text[start:end] in set(words);start=end
audit=dict(all_complete=True,fixtures=10,base_questions=1024,alternate_questions=1024,fixed_examples=11,stress_cases=2,entire_result_objects_equal=True,search_AST_identical_except_name_and_count_callee=True,independent_full_map_boundary_replay=True,stress_counts_verified_by_binomial_inclusion_exclusion=True,large_counts_exact=True,E692_code_and_outputs_unchanged=True,E693_not_yet_prepared=True,no_actual_source_or_native_use=True);assert not Path('results/E693/v1').exists();dump(Path('results/E694/v1/independent_audit.json'),audit);print(audit)
