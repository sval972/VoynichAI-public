"""Literal audits of synthetic calibration; no compiler/search import."""
from pathlib import Path
import time,math,collections
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read,certificate

def audit(kind):
    assert kind in ['BLIND','ASSISTED'];start=time.monotonic()
    stages=['preregistration','preparation_code_freeze','input_freeze','blind_code_freeze','blind_output_freeze','blind_audit_method_freeze']
    if kind=='ASSISTED':stages+=['oracle_input_freeze','assisted_output_freeze','final_audit_method_freeze']
    for n in stages:verify_bindings(load('data/metadata/E644_'+n+'.json')['bindings'])
    check_guard('E644_FRESH_BLIND_CALIBRATION' if kind=='BLIND' else 'E644_FRESH_LENGTH_ASSISTED_CALIBRATION')
    out=Path('results/E644/v1')/kind;summary=load(out/'summary.json');assert summary['status'] in ['COMPLETE_EXECUTION','CENSORED']
    models={c['case_id']:c for c in read('results/E644/v1/INPUT/models_without_answers.jsonl.gz')};truth={t['case_id']:t for t in load('results/E644/v1/INPUT/control_truth_AUDIT_ONLY.json')};oracle={}
    if kind=='ASSISTED':
        oracle={c['case_id']:c for c in read('results/E644/v1/ORACLE_INPUT/models_with_lengths_only.jsonl.gz')};assert set(oracle)==set(models)
        for cid,c in oracle.items():
            assert set(c)=={'case_id','spec','unit_lengths'} and c['spec']==models[cid]['spec'];key=dict(truth[cid]['actual_key']);assert c['unit_lengths']==[len(key[u]) for u in c['spec']['unit_inventory']]
    counts=collections.Counter();compcounts=collections.Counter();answers={};certificates={}
    for path in summary['case_paths']:
        d,=read(path);cid=d['case_id'];assert cid not in answers and d['method']==kind and d['no_teacher_key_or_intended_word_seed'];s=models[cid]['spec'];t=truth[cid];comp=d['compilation'];teacher=dict(t['actual_key']);counts[d['status']]+=1;compcounts[comp['status']]+=1
        tables=comp['tables']
        if tables is None:
            assert comp['status']=='CENSORED' and d['status']=='UNKNOWN_CENSORED'
            tables=[dict(rows=[],status='NOT_RUN') for _ in range(42)]
        assert len(tables)==42
        complete=comp['status']=='COMPLETE';coverage=[];index={tuple(word):i for i,word in enumerate(s['plaintext_words'])}
        for gi,(word,table) in enumerate(zip(t['intended_words'],tables)):
            wanted=[[u,teacher[u]] for u in sorted(set(word))];wi=index[tuple(word)];present=any(row['bindings']==wanted and [0,wi] in row['supports'] for row in table['rows']);coverage.append(present)
            if complete:assert table['status']=='COMPLETE' and present,(cid,gi,'MISSING_PLANTED_ALIGNMENT')
        result=dict(status=d['status'],compilation_status=comp['status'],view=t['view'],style=t['style'],k=t['k'],planted_alignment_groups_present=sum(coverage),groups=42,seconds=d['seconds'],teacher_equations_reproduced=None,observed_teacher_units=None)
        if d['status']=='POSSIBLE':
            solver=d['solver'];assert solver['status']=='POSSIBLE';w=solver['witness'];key=dict(w['bindings']);assert len(key)==len(w['bindings']);cert=certificate(key,s);parent_count=w['full_completion_count'] if kind=='BLIND' else w['parent_unrestricted_completion_count'];assert cert['full_completion_count']==parent_count and cert['unassigned_units']==w['unassigned_units'] and len(w['chosen_input_row_indices'])==42
            for gi,i in enumerate(w['chosen_input_row_indices']):
                rows=tables[gi]['rows'];assert type(i) is int and 0<=i<len(rows);row=rows[i];rk=dict(row['bindings']);assert row['supports'] and all(key.get(u)==v for u,v in rk.items())
                for ri,wi in row['supports']:
                    assert type(ri) is int and 0<=ri<len(s['observed_option_groups'][gi]) and type(wi) is int and 0<=wi<len(s['plaintext_words']);word=s['plaintext_words'][wi];assert set(word)==set(rk) and ''.join(rk[u] for u in word)==s['observed_option_groups'][gi][ri]
            if kind=='ASSISTED':
                lengths=oracle[cid]['unit_lengths'];lm=dict(zip(s['unit_inventory'],lengths));assert d['unit_lengths']==lengths and all(len(v)==lm[u] for u,v in key.items());n=[lengths.count(1),lengths.count(2)];b=[sum(len(v)==ell for v in key.values()) for ell in [1,2]];cap=[len(s['atom_alphabet']),len(s['atom_alphabet'])**2];assert w['profile_completion_count']==math.prod(math.perm(c-x,y-x) for c,y,x in zip(cap,n,b));full=dict(w['full_key']);assert all(len(full[u])==lm[u] for u in s['unit_inventory'])
            else:
                full=dict(key);missing=[u for u in s['unit_inventory'] if u not in full];free=[a for a in s['atom_alphabet'] if a not in set(full.values())];assert len(free)>=len(missing);full.update(zip(missing,free))
            assert set(full)==set(s['unit_inventory']) and certificate(full,s)['full_completion_count']==1 and all(full[u]==v for u,v in key.items())
            agreement=[set(word)<=set(key) and ''.join(key[u] for u in word)==raw for word,raw in zip(t['intended_words'],t['true_raws'])];observed=set(u for word in t['intended_words'] for u in word);eq=sum(key.get(u)==teacher[u] for u in observed);unbound=sum(u not in key for u in observed);result['teacher_equations_reproduced']=sum(agreement);result['observed_teacher_units']=dict(equal=eq,different=len(observed)-eq-unbound,unbound=unbound,total=len(observed));certificates[cid]=dict(ordinary_certificate=cert,full_key=[[u,full[u]] for u in s['unit_inventory']],profile_completion_count=w.get('profile_completion_count'),teacher_equation_agreement=agreement,first_witness_only=True)
        else:
            assert d['status']=='UNKNOWN_CENSORED' and d['reason']
            if d['solver'] is not None and d['solver']['status']=='IMPOSSIBLE':assert not complete
        answers[cid]=result;assert time.monotonic()-start<1200
    assert len(answers)==summary['processed'] and dict(counts)==summary['counts'] and dict(compcounts)==summary['compilation_counts'];assert set(summary['not_run_case_ids'])==set(models)-set(answers)
    dump(out/'audited_case_answers.json',answers);dump(out/'positive_certificates.json',certificates);name='independent_blind_audit.json' if kind=='BLIND' else 'independent_assisted_audit.json';dump(out/name,dict(status='pass_literal_calibration_and_censor_scopes',P1=True,P2=True,P3=True,P4=True,P5=True,all_complete=True,method=kind,cases_attempted=len(answers),planned=32,counts=dict(counts),compilation_counts=dict(compcounts),no_false_known_negative=True,no_teacher_key_or_word_seed_in_fresh_worker=True,not_a_new_exhaustive_large_table_coverage_audit=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_CALIBRATION',method=kind,cases=len(answers),counts=dict(counts)))

def compare():
    base=Path('results/E644/v1');a=load(base/'BLIND/audited_case_answers.json');b=load(base/'ASSISTED/audited_case_answers.json');joint=set(a)&set(b);ap=sum(a[c]['status']=='POSSIBLE' for c in joint);bp=sum(b[c]['status']=='POSSIBLE' for c in joint);rows=[]
    for cid in sorted(set(a)|set(b)):
        meta=a.get(cid,b.get(cid));rows.append(dict(case_id=cid,view=meta['view'],style=meta['style'],k=meta['k'],blind=a.get(cid),assisted=b.get(cid)))
    outcome=('PASS' if bp>ap else 'FAIL') if len(joint)==32 else ('PARTIAL_PASS' if bp>ap else 'PARTIAL_FAIL')
    out=base/'COMPARISON';out.mkdir(exist_ok=False);dump(out/'paired_results.json',rows);dump(out/'summary.json',dict(status='pass_paired_synthetic_calibration_summary',all_complete=True,joint_attempted=len(joint),planned=32,blind_verified_positives=ap,assisted_verified_positives=bp,prediction_P3=outcome,full_planned_coverage=len(joint)==32,partial_cohort_warning=len(joint)!=32,oracle_information_not_available_for_native=True,no_language_rank_or_native_search=True))
