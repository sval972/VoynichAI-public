from pathlib import Path
import sys,collections,itertools,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E654_independent_agreement import verify_agreement
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','trace_code_freeze','trace_output_freeze']:verify_bindings(load('data/metadata/E654_'+n+'.json')['bindings'])
check_guard('E654_SAVED_PARTIAL_AGREEMENT');out=Path('results/E654/v1/TRACES');s=load(out/'summary.json');models={c['case_id']:c['spec'] for c in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')};truth={t['case_id']:t for t in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};arms={c['case_id']:{a['arm_id']:a['anchors'] for a in c['arms']} for c in read('results/E650/v1/INPUT/arms_without_answers.jsonl.gz')};old={read(p)[0]['query_id']:read(p)[0] for p in load('results/E652/v1/TRACES/summary.json')['query_paths']};seen=set();counts={};conditions=collections.Counter();start=time.monotonic();positives=negatives=0
for path in s['query_paths']:
    c,=read(path);qid=c['query_id'];assert qid not in seen;seen.add(qid);prior=old[qid];cid=c['case_id'];aid=c['arm_id'];assert (cid,aid)==(prior['case_id'],prior['arm_id']);spec=models[cid];t=truth[cid];partial=prior['original_partial_first_key'];p=dict(partial);theta=dict(t['actual_key']);obs=sorted({u for w in t['intended_words'] for u in w});missing=[u for u in obs if u not in p];assert c['partial_key']==partial and c['missing_observed_units']==missing and len(c['conditions'])==2
    compatible_observed=None
    for saved,(name,us) in zip(c['conditions'],[('FULL_TEACHER',spec['unit_inventory']),('OBSERVED_TEACHER_UNITS',obs)],strict=True):
        assert saved['condition']==name and saved['requested_units']==us;r=saved['result'];ok=verify_agreement(spec['unit_inventory'],spec['atom_alphabet'],partial,t['actual_key'],us,r,spec['max_codeword_length']);conditions[name+'|'+r['status']]+=1
        if name=='OBSERVED_TEACHER_UNITS':compatible_observed=ok
        if ok:
            merged=dict(p);merged.update((u,theta[u]) for u in us);used=set(merged.values());codes=(''.join(x) for ell in range(1,spec['max_codeword_length']+1) for x in itertools.product(spec['atom_alphabet'],repeat=ell))
            for u in spec['unit_inventory']:
                if u not in merged:v=next(v for v in codes if v not in used);merged[u]=v;used.add(v)
            assert r['full_key']==[[u,merged[u]] for u in spec['unit_inventory']];w=saved['word_certificate'];chosen=[[gi,spec['plaintext_words'].index(word)] for gi,word in enumerate(t['intended_words'])];assert w==dict(teacher_equations_reproduced=42,chosen_teacher_word_ids=chosen,original_hints_match=True,oracle_values_not_recovered=True)
            for gi,wi in chosen:assert ''.join(merged[u] for u in spec['plaintext_words'][wi])==t['true_raws'][gi] and t['true_raws'][gi] in spec['observed_option_groups'][gi]
            assert all(chosen[gi][1]==wi for gi,wi in arms[cid][aid]);positives+=1
        else:assert saved['word_certificate'] is None;negatives+=1
    classification='CONTRADICTED_OBSERVED_MAPPING' if not compatible_observed else ('COMPATIBLE_BUT_INCOMPLETE' if missing else 'FULLY_RECOVERED_OBSERVED_MAPPING');assert c['classification']==classification and c['original_first_witness_unchanged'] and c['no_new_key_search'];counts.setdefault(aid,collections.Counter())[classification]+=1;assert time.monotonic()-start<600
assert s['status']=='COMPLETE_EXECUTION' and seen==set(old) and len(seen)==s['queries']==67 and positives+negatives==134 and s['classification_counts_by_arm']=={k:dict(v) for k,v in counts.items()} and s['agreement_condition_counts']==dict(conditions)
dump(out/'independent_saved_partial_audit.json',dict(status='pass_literal_partial_agreement_and_oracle_completion_scope',all_complete=True,queries=67,agreement_questions=134,positive_completions=positives,conflict_certificates=negatives,classification_counts_by_arm=counts,fixtures=10,qualification_questions=5160,no_extension_producer_or_key_search_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_PARTIALS',classifications=counts))
