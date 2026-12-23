from pathlib import Path
from itertools import product
import sys,unittest,time,ast
sys.path.insert(0,str(Path.cwd()))
from src.statistics.joint_stream_key_fast_counts import infer_stream_keys_fast_counts,segmentation_counts_by_lengths
from src.statistics.joint_stream_key import segmentations
from tools.E692_exhaustive_stream_oracle import check_result
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E694_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_fast_segmentation_counts.py');assert suite.countTestCases()==10 and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful();rows=[]
for c in read('results/E692/v1/QUALIFICATION/all_questions.jsonl.gz'):
    q=c['question'];result=infer_stream_keys_fast_counts(q['units'],q['domains'],q['words'],q['eligible'],q['literal_values_distinct'],1000000,q['gap_positions']);assert result==c['result'];check_result(q,result);other=infer_stream_keys_fast_counts(q['units'],q['domains'],q['words'],q['eligible'],q['literal_values_distinct'],1000000,c['alternate_gap_positions']);assert other==c['alternate_result'];check_result(dict(q,gap_positions=c['alternate_gap_positions']),other);rows.append(dict(case=q['case'],base_result=result,alternate_result=other,entire_result_equal_to_frozen_E692=True))
examples=[]
for c in load('results/E692/v1/EXAMPLES/all_fixed_examples.json'):
    q=c['question'];r=infer_stream_keys_fast_counts(q['units'],q['domains'],q['words'],q['eligible'],q['literal_values_distinct'],c['node_cap'],q['gap_positions']);assert r==c['result'];check_result(q,r);examples.append(dict(name=c['name'],result=r,entire_result_equal_to_frozen_E692=True))
stress=[]
for maxword,text in [(8,'ABC'*12),(9,'CBACAB'*10)]:
    words=[''.join(x) for n in range(1,maxword+1) for x in product('ABC',repeat=n)];a=time.perf_counter();old=segmentations(text,words);oldsec=time.perf_counter()-a;a=time.perf_counter();new=segmentation_counts_by_lengths(text,words);newsec=time.perf_counter()-a;counts=[1]
    for n in range(1,len(text)+1):counts.append(sum(counts[max(0,n-maxword):n]))
    assert old==new and new['count']==counts[-1];stress.append(dict(max_word_length=maxword,text=text,words=words,old_result=old,new_result=new,independent_composition_count=counts[-1],old_seconds=oldsec,new_seconds=newsec,timings_descriptive_only=True))
out=Path('results/E694/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);savegz(out/'all_parity_questions.jsonl.gz',rows);dump(out/'fixed_example_parity.json',examples);savegz(out/'all_stress_questions.jsonl.gz',stress);dump(out/'summary.json',dict(all_complete=True,fixtures=10,base_questions=1024,alternate_questions=1024,fixed_examples=11,stress_cases=2,all_entire_outputs_equal=True,no_search_or_model_changes=True,stress_timings=[dict(max_word_length=s['max_word_length'],words=len(s['words']),text_characters=len(s['text']),old_seconds=s['old_seconds'],new_seconds=s['new_seconds']) for s in stress]));print(load(out/'summary.json'))
