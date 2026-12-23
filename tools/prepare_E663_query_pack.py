from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.observed_crib_recovery import canonical_pattern
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E663_'+n+'.json')['bindings'])
check_guard('E663_INDEPENDENT_OBSERVED_QUALIFICATION_AUDIT');assert load('results/E663/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete']
out=Path('results/E663/v1/INPUT');out.mkdir(exist_ok=False);source=read('results/E662/v1/CONTROLS/SOURCE_WINDOWS/source_words.jsonl.gz');design=source[:20000];alphabet=sorted({ch for r in design for ch in r['word']});queries=[];recipes=[]
for cid in ['C1','C2','C4']:
    original=load('results/E662/v1/CONTROLS/WORKER_INPUT/'+cid+'_anchors.json');pairs=original['anchors'];anchorwords={r['plaintext'] for r in pairs}
    for K in [0,1,2,4,8,16]:
        qs=dict(query_id=f'{cid}_K{K:02}',control_id=cid,kind='CORRECT',clues=K,ready=True,not_ready_reason=None,unit_inventory=original['unit_inventory'],alphabet=alphabet,max_expansion=original['max_expansion'],pairs=pairs[:K],teacher_and_probe_answers_omitted=True);queries.append(qs)
    target=pairs[0]['plaintext'];replacement=next((r for r in design if r['word'] not in anchorwords and len(r['word'])==len(target) and canonical_pattern(r['word'])==canonical_pattern(target)),None)
    wrong=[dict(r) for r in pairs[:4]]
    if replacement is not None:wrong[0]['plaintext']=replacement['word']
    queries.append(dict(query_id=cid+'_K04_WRONG_FIRST',control_id=cid,kind='WRONG_FIRST',clues=4,ready=replacement is not None,not_ready_reason=None if replacement is not None else 'NO_FIXED_RULE_REPLACEMENT_IN_DESIGN',unit_inventory=original['unit_inventory'],alphabet=alphabet,max_expansion=original['max_expansion'],pairs=wrong if replacement is not None else [],teacher_and_probe_answers_omitted=True))
    recipes.append(dict(control_id=cid,first_word_original=target,replacement_source_sequence_index=None if replacement is None else replacement['sequence_index'],replacement_word=None if replacement is None else replacement['word'],same_length_and_pattern=True,not_in_original_anchor_pool=True))
assert len(queries)==21;dump(out/'queries_without_answers.json',queries);dump(out/'wrong_label_construction.json',recipes);dump(out/'summary.json',dict(all_complete=True,planned=21,ready=sum(q['ready'] for q in queries),teacher_codebooks_not_read=True,only_public_design_alphabet_and_selected_pairs_supplied=True));print(dict(planned=21,ready=sum(q['ready'] for q in queries)))

