from pathlib import Path
import sys,time,collections,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E652_independent_readings import verify_readings
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','trace_code_freeze','trace_output_freeze']:verify_bindings(load('data/metadata/E652_'+n+'.json')['bindings'])
check_guard('E652_SAVED_KEY_INFORMATION_DIAGNOSIS');out=Path('results/E652/v1/TRACES');s=load(out/'summary.json');models={c['case_id']:c['spec'] for c in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')};truth={t['case_id']:t for t in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};arms={c['case_id']:{a['arm_id']:a['anchors'] for a in c['arms']} for c in read('results/E650/v1/INPUT/arms_without_answers.jsonl.gz')};old=load('results/E650/v1/CONTROLS/audited_answers.json');oldpaths={Path(p).name.split('.')[0]:p for p in load('results/E650/v1/CONTROLS/summary.json')['query_paths']};seen=set();counts=collections.Counter();dual_counts=collections.Counter();duals={};ambiguity=collections.Counter();start=time.monotonic();evaluations=0
for path in s['query_paths']:
    c,=read(path);qid=c['query_id'];assert qid not in seen and old[qid]['status']=='POSSIBLE';seen.add(qid);original,=read(oldpaths[qid]);cid=c['case_id'];aid=c['arm_id'];assert (cid,aid)==(original['case_id'],original['arm_id']);spec=models[cid];t=truth[cid];units=spec['unit_inventory'];teacher=dict(t['actual_key']);partial=dict(original['result']['witness']['bindings']);first=dict(partial);missing=[u for u in units if u not in first];pool=[a for a in spec['atom_alphabet'] if a not in first.values()];first.update(zip(missing,pool));obs=sorted({u for w in t['intended_words'] for u in w});different=[u for u in obs if teacher[u]!=first[u]]
    assert c['original_partial_first_key']==original['result']['witness']['bindings'] and c['full_first_key']==[[u,first[u]] for u in units] and c['full_teacher_key']==[[u,teacher[u]] for u in units]
    assert c['observed_units']==obs and c['observed_different_units']==different and c['already_assigned_different_units']==[u for u in different if u in partial] and c['padded_different_observed_units']==[u for u in different if u not in partial]
    assert c['original_partial_teacher_equations']==old[qid]['teacher_equations_reproduced'] and c['extended_key_teacher_equations']==sum(''.join(first[u] for u in w)==r for w,r in zip(t['intended_words'],t['true_raws']))
    pair_id=hashlib.sha256(json.dumps(dict(case_id=cid,teacher=[[u,teacher[u]] for u in obs],first=[[u,first[u]] for u in obs]),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf8')).hexdigest();assert c['observed_pair_digest']==pair_id
    ids=[[gi,spec['plaintext_words'].index(w)] for gi,w in enumerate(t['intended_words'])];true_spec=dict(spec,observed_option_groups=[[r] for r in t['true_raws']]);expected_conditions=[('EXISTING',spec,arms[cid][aid]),('ALL_WORD_IDENTITIES',spec,ids),('TRUE_RAWS_ONLY',true_spec,arms[cid][aid]),('BOTH',true_spec,ids)]
    assert len(c['conditions'])==4
    for saved,(name,sp,hints) in zip(c['conditions'],expected_conditions,strict=True):
        assert saved['condition']==name;tr=verify_readings(sp,c['full_teacher_key'],hints,saved['teacher']);fr=verify_readings(sp,c['full_first_key'],hints,saved['first']);assert all(tr)
        if name=='EXISTING':assert all(fr)
        two=bool(different) and all(fr);assert saved['two_observed_keys_certified']==two;counts[name+'|'+saved['first']['status']]+=1
        if two:dual_counts[name]+=1;duals.setdefault(name,{})[pair_id]=cid
        if name=='EXISTING':
            for role,r in [('TEACHER',saved['teacher']),('FIRST',saved['first'])]:ambiguity[role+'_queries_with_multiple_word_ids']+=any(n>1 for n in r['candidate_word_ids_by_group'])
        evaluations+=2
    assert c['no_new_key_search'] and c['padding_not_recovered_letters'] and time.monotonic()-start<600
assert s['status']=='COMPLETE_EXECUTION' and seen=={qid for qid,d in old.items() if d['status']=='POSSIBLE'} and len(seen)==67 and evaluations==536
assert s['first_key_condition_counts']==dict(counts) and s['two_observed_key_query_counts']==dict(dual_counts) and s['distinct_observed_pairs_by_condition']=={k:len(v) for k,v in duals.items()} and s['distinct_control_ids_by_condition']=={k:sorted(set(v.values())) for k,v in duals.items()} and s['existing_word_ambiguity_query_counts']==dict(ambiguity)
dump(out/'independent_saved_key_audit.json',dict(status='pass_literal_supplied_keys_word_equations_and_two_key_certificates',all_complete=True,queries=67,fixed_key_condition_evaluations=evaluations,condition_counts=dict(counts),distinct_observed_pairs_by_condition=s['distinct_observed_pairs_by_condition'],fixtures=10,qualification_questions=15360,no_key_search_or_reading_producer_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_SAVED_KEYS',queries=67))
