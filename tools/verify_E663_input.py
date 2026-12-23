from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze']:verify_bindings(load('data/metadata/E663_'+n+'.json')['bindings'])
check_guard('E663_FIXED_QUERY_PREPARATION')
out=Path('results/E663/v1/INPUT');source=read('results/E662/v1/CONTROLS/SOURCE_WINDOWS/source_words.jsonl.gz');design=source[:20000];alphabet=sorted(set(''.join(r['word'] for r in design)));expected=[];recipes=[]
def pattern(w):
    seen=[];out=[]
    for ch in w:
        if ch not in seen:seen.append(ch)
        out.append(seen.index(ch))
    return out
for cid in ['C1','C2','C4']:
    anchor=load('results/E662/v1/CONTROLS/WORKER_INPUT/'+cid+'_anchors.json');pairs=anchor['anchors'];labels={r['plaintext'] for r in pairs}
    for K in [0,1,2,4,8,16]:expected.append(dict(query_id=f'{cid}_K{K:02}',control_id=cid,kind='CORRECT',clues=K,ready=True,not_ready_reason=None,unit_inventory=anchor['unit_inventory'],alphabet=alphabet,max_expansion=anchor['max_expansion'],pairs=pairs[:K],teacher_and_probe_answers_omitted=True))
    target=pairs[0]['plaintext'];candidates=[r for r in design if r['word'] not in labels and len(r['word'])==len(target) and pattern(r['word'])==pattern(target)];replacement=candidates[0] if candidates else None;wrong=[dict(r) for r in pairs[:4]]
    if replacement:wrong[0]['plaintext']=replacement['word']
    expected.append(dict(query_id=cid+'_K04_WRONG_FIRST',control_id=cid,kind='WRONG_FIRST',clues=4,ready=replacement is not None,not_ready_reason=None if replacement else 'NO_FIXED_RULE_REPLACEMENT_IN_DESIGN',unit_inventory=anchor['unit_inventory'],alphabet=alphabet,max_expansion=anchor['max_expansion'],pairs=wrong if replacement else [],teacher_and_probe_answers_omitted=True))
    recipes.append(dict(control_id=cid,first_word_original=target,replacement_source_sequence_index=None if replacement is None else replacement['sequence_index'],replacement_word=None if replacement is None else replacement['word'],same_length_and_pattern=True,not_in_original_anchor_pool=True))
assert load(out/'queries_without_answers.json')==expected and load(out/'wrong_label_construction.json')==recipes and len(expected)==21
dump(out/'independent_input_audit.json',dict(all_complete=True,status='pass_all_selected_clues_and_wrong_label_rules',planned=21,ready=sum(c['ready'] for c in expected),no_teacher_or_probe_truth_read=True,no_producer_import=True));print(dict(ready=sum(c['ready'] for c in expected)))

