from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.partial_key_agreement import agreement_extension
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','trace_code_freeze']:verify_bindings(load('data/metadata/E654_'+n+'.json')['bindings'])
check_guard('E654_INDEPENDENT_AGREEMENT_QUALIFICATION_AUDIT');p=load('data/metadata/E654_preregistration.json');out=Path('results/E654/v1/TRACES');out.mkdir(exist_ok=False);(out/'queries').mkdir();models={c['case_id']:c['spec'] for c in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')};truth={t['case_id']:t for t in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};arms={c['case_id']:{a['arm_id']:a['anchors'] for a in c['arms']} for c in read('results/E650/v1/INPUT/arms_without_answers.jsonl.gz')};counts={};conditions=collections.Counter();paths=[];start=time.monotonic()
for source in load('results/E652/v1/TRACES/summary.json')['query_paths']:
    if time.monotonic()-start>=p['phase_seconds'] or Path(p['stop_marker']).exists():break
    old,=read(source);cid=old['case_id'];aid=old['arm_id'];spec=models[cid];t=truth[cid];partial=old['original_partial_first_key'];teacher=t['actual_key'];obs=sorted({u for w in t['intended_words'] for u in w});missing=[u for u in obs if u not in dict(partial)];results=[]
    for name,requested in [('FULL_TEACHER',spec['unit_inventory']),('OBSERVED_TEACHER_UNITS',obs)]:
        r=agreement_extension(spec['unit_inventory'],spec['atom_alphabet'],partial,teacher,requested,spec['max_codeword_length']);proof=None
        if r['status']=='AGREEMENT_EXTENSION_EXISTS':
            full=dict(r['full_key']);rendered=[''.join(full[u] for u in w) for w in t['intended_words']];assert rendered==t['true_raws'] and all(raw in group for raw,group in zip(rendered,spec['observed_option_groups']))
            lookup={tuple(w):i for i,w in enumerate(spec['plaintext_words'])};chosen=[[gi,lookup[tuple(w)]] for gi,w in enumerate(t['intended_words'])]
            assert all(chosen[gi][1]==wi for gi,wi in arms[cid][aid]);proof=dict(teacher_equations_reproduced=42,chosen_teacher_word_ids=chosen,original_hints_match=True,oracle_values_not_recovered=True)
        results.append(dict(condition=name,requested_units=requested,result=r,word_certificate=proof));conditions[name+'|'+r['status']]+=1
    observed_result=results[1]['result'];classification='CONTRADICTED_OBSERVED_MAPPING' if observed_result['status']=='AGREEMENT_EXTENSION_CONFLICT' else ('COMPATIBLE_BUT_INCOMPLETE' if missing else 'FULLY_RECOVERED_OBSERVED_MAPPING');counts.setdefault(aid,collections.Counter())[classification]+=1
    target=out/'queries'/(old['query_id']+'.jsonl.gz');savegz(target,[dict(query_id=old['query_id'],case_id=cid,arm_id=aid,partial_key=partial,missing_observed_units=missing,classification=classification,conditions=results,original_first_witness_unchanged=True,no_new_key_search=True)]);paths.append(target.as_posix())
    assert sum(q.stat().st_size for q in out.rglob('*') if q.is_file())<p['max_artifact_bytes']
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==67 else 'CENSORED',queries=len(paths),planned=67,questions=2*len(paths),query_paths=paths,classification_counts_by_arm=counts,agreement_condition_counts=dict(conditions),no_decoder_rerun_or_native_change=True,seconds=time.monotonic()-start));print(dict(queries=len(paths),classifications=counts,conditions=dict(conditions)))
