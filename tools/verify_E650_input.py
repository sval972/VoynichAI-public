"""Original-row identity and teacher inclusion; no filter/compiler/search import."""
from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','preparation_code_freeze','input_freeze']:verify_bindings(load('data/metadata/E650_'+n+'.json')['bindings'])
check_guard('E650_WORD_CONTROL_INPUT_PREPARATION');start=time.monotonic();base=Path('results/E650/v1');out=base/'INPUT_AUDIT';out.mkdir(exist_ok=False)
models={x['case_id']:x['spec'] for x in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')};truth={x['case_id']:x for x in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};arms={x['case_id']:x['arms'] for x in read(base/'INPUT/arms_without_answers.jsonl.gz')};roles={x['case_id']:x for x in load(base/'TRUTH_ONLY/arm_construction.json')};summary=load(base/'INPUT/summary.json');counts=collections.Counter();teacher_compatible_wrong=0;N=Q=0
def pattern(w):return tuple(list(dict.fromkeys(w)).index(u) for u in w)
for source,path in zip(load('results/E644/v1/BLIND/summary.json')['case_paths'],summary['case_paths'],strict=True):
    old,=read(source);c,=read(path);cid=c['case_id'];assert set(c)=={'case_id','spec','tables'} and cid==old['case_id'] and c['spec']==models[cid]
    spec=c['spec'];words=spec['plaintext_words'];t=truth[cid];teacher=dict(t['actual_key']);tables=c['tables'];assert len(tables)==42
    for actual,original in zip(tables,old['compilation']['tables'],strict=True):
        assert set(actual)=={'status','rows'} and actual['status']=='COMPLETE' and actual['rows']==original['rows']
        assert all(set(row)=={'bindings','supports'} for row in actual['rows'])
    intended=[words.index(w) for w in t['intended_words'][:4]];expected=[dict(arm_id='A0',anchors=[])]
    for aid,n in [('A1',1),('A2',2),('A3',4)]:expected.append(dict(arm_id=aid,anchors=[[i,intended[i]] for i in range(n)]))
    choices=[i for i,w in enumerate(words) if i!=intended[0] and pattern(w)==pattern(words[intended[0]])];reason='SAME_REPETITION_PATTERN'
    if not choices:choices=[i for i,w in enumerate(words) if i!=intended[0] and len(w)==len(words[intended[0]])];reason='SAME_UNIT_LENGTH_FALLBACK'
    wrong=choices[0] if choices else None
    if wrong is None:reason='NOT_READY_NO_MATCHED_DISTINCT_WORD'
    else:
        expected.append(dict(arm_id='A4',anchors=[[0,wrong]]));teacher_compatible_wrong+=''.join(teacher[u] for u in words[wrong]) in spec['observed_option_groups'][0]
    assert arms[cid]==expected and roles[cid]==dict(case_id=cid,true_prefix_word_indices=intended,incorrect_word_index=wrong,incorrect_selection=reason);counts[reason]+=1
    for arm in expected:
        if arm['arm_id']=='A4':continue
        for gi,wi in arm['anchors']:
            word=words[wi];binding=[[u,teacher[u]] for u in sorted(set(word))]
            assert ''.join(teacher[u] for u in word)==t['true_raws'][gi]
            assert any(row['bindings']==binding and [0,wi] in row['supports'] for row in tables[gi]['rows'])
    N+=1;Q+=len(expected);assert time.monotonic()-start<1200
assert summary['status']=='COMPLETE_EXECUTION' and N==summary['cases']==32 and Q==summary['queries'] and set(arms)==set(models)==set(roles)
dump(out/'independent_input_audit.json',dict(status='pass_original_factors_and_fixed_word_identity_selection',all_complete=True,cases=N,queries=Q,selection_counts=dict(counts),incorrect_hint_teacher_compatible_cases=teacher_compatible_wrong,true_arms_all_teacher_rows_retained=True,no_new_exhaustive_large_compilation_claim=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_INPUT',cases=N,queries=Q))
