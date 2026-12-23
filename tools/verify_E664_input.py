from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','preparation_code_freeze','input_freeze']:verify_bindings(load('data/metadata/E664_'+n+'.json')['bindings'])
check_guard('E664_MEDICAL_EXTENSION_CASE_PREPARATION');out=Path('results/E664/v1/INPUT')
source=read('results/E662/v1/CONTROLS/SOURCE_WINDOWS/source_words.jsonl.gz')
resources={'FULL_MEDICAL':[r['word'] for r in read('results/E653/v1/SOURCE/full_development_vocabulary.jsonl.gz')],'DESIGN_ONLY':sorted({r['word'] for r in source if r['sequence_index']<20000})}
for name,ws in resources.items():assert load(out/'resources'/(name+'.json'))==ws and len(ws)==len(set(ws))
probes=read('results/E662/v1/CONTROLS/WORKER_INPUT/probes.jsonl.gz');expected=[]
for cid in ['C1','C2','C4']:
    occ=[r for r in probes if r['control_id']==cid and 20000<=r['source_sequence_index']<30000];assert len(occ)==10000 and all(r['status']=='DEFINED' for r in occ)
    distinct=sorted(set(tuple(r['canonical_units']) for r in occ));groups=collections.defaultdict(list)
    for r in occ:groups[tuple(r['canonical_units'])].append(r['source_sequence_index'])
    ledger=[dict(word_id=i,units=list(w),source_sequence_indices=groups[w]) for i,w in enumerate(distinct)];lp=out/'learning'/(cid+'.jsonl.gz');assert read(lp)==ledger
    for K in [4,16]:
        r=load(f'results/E663/v1/RECOVERY/queries/{cid}_K{K:02}.json');q=r['query']
        for name in resources:expected.append(dict(case_id=f'{cid}_K{K:02}_{name}',control_id=cid,seed_clues=K,resource=name,seed_bindings=r['result']['common_observed_bindings'],unit_inventory=q['unit_inventory'],alphabet=q['alphabet'],max_expansion=q['max_expansion'],dictionary_path=(out/'resources'/(name+'.json')).as_posix(),learning_path=lp.as_posix(),learning_occurrences=10000,learning_word_types=len(ledger),teacher_and_learning_word_labels_omitted=True))
assert load(out/'cases_without_answers.json')==expected and len(expected)==12
dump(out/'independent_input_audit.json',dict(all_complete=True,status='pass_all_unlabeled_learning_members_and_seed_resources',cases=12,learning_occurrences_each=10000,resource_types={k:len(v) for k,v in resources.items()},no_teacher_or_adaptation_label_read=True,no_producer_import=True));print(dict(cases=12))

