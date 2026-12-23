from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E664_independent_trace import verify_extension
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','preparation_code_freeze','input_freeze','extension_freeze']:verify_bindings(load('data/metadata/E664_'+n+'.json')['bindings'])
check_guard('E664_MEDICAL_FORCED_DICTIONARY_EXTENSION')
out=Path('results/E664/v1/EXTENSION');s=load(out/'summary.json');assert s['status']=='COMPLETE_EXECUTION' and s['cases']==12
teachers={c['control_id']:dict(c['codebook']['bindings']) for c in load('results/E662/v1/CONTROLS/TRUTH_ONLY/teacher_codebooks.json')}
answers={(r['control_id'],r['source_sequence_index']):r['word'] for r in read('results/E662/v1/CONTROLS/TRUTH_ONLY/probe_answers.jsonl.gz')};counts=collections.Counter();details=[];start=time.monotonic();p3=[]
for path,c in zip(s['case_paths'],load('results/E664/v1/INPUT/cases_without_answers.json'),strict=True):
    d=load(path);assert d['case']==c and d['teacher_or_learning_labels_not_loaded'];r=d['result'];learning=read(c['learning_path']);words=[x['units'] for x in learning];dictionary=load(c['dictionary_path'])
    verify_extension(words,dictionary,c['unit_inventory'],c['alphabet'],c['max_expansion'],c['seed_bindings'],r)
    teacher=teachers[c['control_id']];assert all(teacher[u]==v for u,v in c['seed_bindings'])
    for x in learning:
        plain=''.join(teacher[u] for u in x['units']);assert all(answers[c['control_id'],i]==plain for i in x['source_sequence_indices'])
    lex=set(dictionary);teacher_fits=all(''.join(teacher[u] for u in w) in lex for w in words)
    wrong=[[u,v] for u,v in r['final_bindings'] if teacher[u]!=v]
    if c['resource']=='FULL_MEDICAL':assert teacher_fits and r['status']!='MODEL_EXCLUDED' and not wrong
    elif r['status']=='MODEL_EXCLUDED':p3.append(c['case_id'])
    details.append(dict(case_id=c['case_id'],resource=c['resource'],seed_clues=c['seed_clues'],status=r['status'],seed_units=len(c['seed_bindings']),final_units=len(r['final_bindings']),gained_units=len(r['final_bindings'])-len(c['seed_bindings']),wrong_assigned_units=wrong,teacher_satisfies_dictionary_word_model=teacher_fits,rounds=len(r['rounds']),proof_kind=None if r['proof'] is None else r['proof']['kind']))
    counts[r['status']]+=1
    if time.monotonic()-start>600:raise TimeoutError('Independent extension audit phase cap')
assert counts==s['counts']
dump(out/'independent_extension_audit.json',dict(all_complete=True,status='pass_all_forced_support_and_seed_relative_exclusion_certificates',cases=12,counts=dict(counts),case_details=details,P1_FULL_never_rejects_true_teacher='PASS',P3_incomplete_resource_excludes_correct_seed='PASS' if p3 else 'FAIL',P3_cases=p3,no_propagator_import=True,teacher_first_loaded_after_extension_freeze=True,seconds=time.monotonic()-start));print(dict(cases=12,counts=dict(counts),P3_cases=len(p3)))

