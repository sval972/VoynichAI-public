from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','preparation_code_freeze']:verify_bindings(load('data/metadata/E664_'+n+'.json')['bindings'])
check_guard('E664_INDEPENDENT_EXTENSION_QUALIFICATION_AUDIT')
out=Path('results/E664/v1/INPUT');out.mkdir(exist_ok=False);(out/'resources').mkdir();(out/'learning').mkdir()
source=read('results/E662/v1/CONTROLS/SOURCE_WINDOWS/source_words.jsonl.gz');design=sorted({r['word'] for r in source if r['sequence_index']<20000})
full=[r['word'] for r in read('results/E653/v1/SOURCE/full_development_vocabulary.jsonl.gz')]
assert len(full)==36948==len(set(full)) and len(design)==6104
resources={'FULL_MEDICAL':full,'DESIGN_ONLY':design}
for name,words in resources.items():dump(out/'resources'/(name+'.json'),words)
probes=read('results/E662/v1/CONTROLS/WORKER_INPUT/probes.jsonl.gz');cases=[]
for cid in ['C1','C2','C4']:
    occ=[r for r in probes if r['control_id']==cid and 20000<=r['source_sequence_index']<=29999];assert len(occ)==10000 and all(r['status']=='DEFINED' for r in occ)
    words=sorted({tuple(r['canonical_units']) for r in occ});indices={w:i for i,w in enumerate(words)};refs=collections.defaultdict(list)
    for r in occ:refs[indices[tuple(r['canonical_units'])]].append(r['source_sequence_index'])
    learning=[dict(word_id=i,units=list(w),source_sequence_indices=refs[i]) for i,w in enumerate(words)];lp=out/'learning'/(cid+'.jsonl.gz');savegz(lp,learning)
    for K in [4,16]:
        r=load(f'results/E663/v1/RECOVERY/queries/{cid}_K{K:02}.json');q=r['query'];seed=r['result']['common_observed_bindings'];assert r['result']['status']=='COMPLETE' and seed is not None
        for name in resources:
            cases.append(dict(case_id=f'{cid}_K{K:02}_{name}',control_id=cid,seed_clues=K,resource=name,seed_bindings=seed,unit_inventory=q['unit_inventory'],alphabet=q['alphabet'],max_expansion=q['max_expansion'],dictionary_path=(out/'resources'/(name+'.json')).as_posix(),learning_path=lp.as_posix(),learning_occurrences=10000,learning_word_types=len(learning),teacher_and_learning_word_labels_omitted=True))
assert len(cases)==12;dump(out/'cases_without_answers.json',cases);dump(out/'exposure_and_summary.json',dict(all_complete=True,cases=12,adaptation_indices=[20000,29999],prediction_indices=[30000,39999],resources={k:len(v) for k,v in resources.items()},no_new_native_or_hidden_holdout=True,no_teacher_binding_or_adaptation_labels_read=True));print(dict(cases=12))

