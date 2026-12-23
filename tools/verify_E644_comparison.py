"""Retrospective independent arithmetic/literal check, no search imports."""
from pathlib import Path
import sys,collections,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard

verify_bindings(load('data/metadata/E644_comparison_audit_freeze.json')['bindings'])
check_guard('E644_INDEPENDENT_ASSISTED_CALIBRATION_AUDIT')
start=time.monotonic();base=Path('results/E644/v1')
truth={r['case_id']:r for r in load(base/'INPUT/control_truth_AUDIT_ONLY.json')}
answers={m:load(base/m/'audited_case_answers.json') for m in ['BLIND','ASSISTED']}
grouped={};totals={};metrics={}
for mode in answers:
    counts=collections.Counter();eqcounts=collections.Counter();unitcounts=collections.Counter()
    for cid,t in truth.items():
        a=answers[mode].get(cid);status=a['status'] if a else 'NOT_RUN';counts[status]+=1
        g=grouped.setdefault(t['style']+'|'+str(t['k']),{})
        c=g.setdefault(mode,collections.Counter());c[status]+=1
        if status!='POSSIBLE':continue
        d,=read(base/mode/'cases'/f'{cid}.jsonl.gz');key=dict(d['solver']['witness']['bindings']);teacher=dict(t['actual_key'])
        agreement=[all(u in key for u in w) and ''.join(key[u] for u in w)==raw for w,raw in zip(t['intended_words'],t['true_raws'])]
        observed=set(u for w in t['intended_words'] for u in w)
        uc=dict(equal=sum(key.get(u)==teacher[u] for u in observed),different=sum(u in key and key[u]!=teacher[u] for u in observed),unbound=sum(u not in key for u in observed),total=len(observed))
        assert a['teacher_equations_reproduced']==sum(agreement) and a['observed_teacher_units']==uc
        cert=load(base/mode/'positive_certificates.json')[cid]
        assert cert['teacher_equation_agreement']==agreement and cert['first_witness_only']
        eqcounts[str(sum(agreement))]+=1;unitcounts.update(uc)
    totals[mode]=dict(counts);metrics[mode]=dict(equation_agreement_histogram_among_positives=dict(eqcounts),observed_unit_totals_among_positives=dict(unitcounts))
joint=set(answers['BLIND'])&set(answers['ASSISTED']);ap=sum(answers['BLIND'][c]['status']=='POSSIBLE' for c in joint);bp=sum(answers['ASSISTED'][c]['status']=='POSSIBLE' for c in joint)
s=load(base/'COMPARISON/summary.json');assert s['joint_attempted']==len(joint)==32 and s['blind_verified_positives']==ap and s['assisted_verified_positives']==bp and s['prediction_P3']==('PASS' if bp>ap else 'FAIL')
rows=load(base/'COMPARISON/paired_results.json');assert len(rows)==32 and len({r['case_id'] for r in rows})==32
for r in rows:
    t=truth[r['case_id']];assert all(r[k]==t[k] for k in ['view','style','k'])
    assert r['blind']==answers['BLIND'].get(r['case_id']) and r['assisted']==answers['ASSISTED'].get(r['case_id'])
dump(base/'COMPARISON/independent_comparison_audit.json',dict(status='pass_independent_literal_and_joint_cohort_recomputation',all_complete=True,counts=totals,grouped_counts=grouped,first_witness_teacher_diagnostics=metrics,joint_attempted=len(joint),no_language_rank=True,retrospective_summary_audit_not_new_prediction=True,seconds=time.monotonic()-start))
print(dict(status='AUDITED_COMPARISON',counts=totals,metrics=metrics))
