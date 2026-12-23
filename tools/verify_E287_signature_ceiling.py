from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E287_independent_signature_reference import TransitionTables,classes,reference_exclusion
T=time.perf_counter();O=Path('results/E287/v1');reg=load('data/metadata/E287_preregistration.json');audit=load('data/metadata/E287_audit_registration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h
assert not (O/'validation.json').exists()
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');proposals=readgz('results/E284/v1/proposals.jsonl.gz');models=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];vectors=readgz('results/E286/v1/observation_vectors.jsonl.gz');cases=readgz('results/E286/v1/case_records.jsonl.gz');diagnostics=readgz(O/'diagnostics.jsonl.gz');summary=load(O/'summary.json')
assert len(diagnostics)==1500 and len({(r['target_index'],r['family']) for r in diagnostics})==1500
actual={(r['target_index'],r['family']):r for r in diagnostics};families=['BACKGROUND_ONLY','PROPOSAL_RULES','ORACLE_UNION'];expected=[];word_checks=0;refinements=0;queries=0;consistent_modes=0
for lex in lexicons:
    fold=lex['fold'];prior={r['word']:F(2*r['count']+1,lex['lexical_denominator']) for r in lex['word_counts']};proposal=tuple((r['spelling'],r['unit']) for r in proposals if r['fold']==fold and r['status']=='PROPOSED');oracle=tuple(sorted(set(proposal)|{(e[1],e[2]) for e in models[fold]['model']['markers']},key=lambda r:(r[1],r[0])))
    tables={name:TransitionTables(rules) for name,rules in zip(families,[(),proposal,oracle])};lookups={}
    for vector in [r for r in vectors if r['fold']==fold]:
        words=sorted(vector['analyses']['TOPRULE_LATENT']['statistics']['posterior']);query={name:classes(vector['surface'],words,table) for name,table in tables.items()};queries+=1;word_checks+=len(words)*3
        for old,new in zip(families,families[1:]):
            for children in query[new][0].values():
                parents={tuple(query[old][1][w]) for w in children};assert len(parents)==1;refinements+=len(children)
        lookups[vector['observation_index']]=(words,{name:lookup for name,(groups,lookup) in query.items()})
    for case in [r for r in cases if r['fold']==fold]:
        words,lookup=lookups[case['observation_index']];truth=case['original_reference']['dipl']
        for family in families:
            expected_row=reference_exclusion(truth,words,prior,lookup[family]);row=actual[case['target_index'],family]
            assert row['fold']==fold and row['observation_index']==case['observation_index'] and row['original']==truth and row['changed']==case['changed']
            result=row['diagnostic']
            for field in ['excluded','reason','competitor','candidate_count','class_size']:assert result[field]==expected_row[field],(fold,case['target_index'],family,field)
            assert (None if result['prior_ratio'] is None else F(*result['prior_ratio']))==expected_row['prior_ratio']
            gap=expected_row['dominance_gap_lower_bound'];given=result['dominance_gap_lower_bound']
            assert (given is None)==(gap is None)
            if gap is not None:assert abs(given-float(gap))<=1e-12*max(1.,abs(float(gap)))
            expected.append((case,family,expected_row))
            if family in families[:2]:
                label='BACKGROUND_ONLY' if family=='BACKGROUND_ONLY' else 'TOPRULE_LATENT'
                assert not (case['analyses'][label]['truth']['exact_mode'] and expected_row['excluded']);consistent_modes+=1
    dump(O/'audit_progress.json',dict(fold=fold,case_family_checks=len(expected),word_transition_tables=word_checks,seconds=time.perf_counter()-T));print(dict(verified_fold=fold,seconds=time.perf_counter()-T),flush=True)
    if time.perf_counter()-T>600:raise RuntimeError('registered ten-minute audit cap')
groups={}
for family in families:
    groups[family]={}
    for scope in ['ALL','CHANGED','UNCHANGED']:
        chosen=[(c,d) for c,f,d in expected if f==family and (scope=='ALL' or c['changed']==(scope=='CHANGED'))];outside=sum(d['reason']=='TRUTH_OUTSIDE_SUPPORT' for c,d in chosen);forced=sum(d['excluded'] and d['reason']!='TRUTH_OUTSIDE_SUPPORT' for c,d in chosen);bound=len(chosen)-outside-forced
        groups[family][scope]=dict(records=len(chosen),outside_support=outside,same_signature_exclusions=forced,conservative_correct_upper_bound=bound,supported_originals=len(chosen)-outside,supported_original_correct_upper_bound=bound,upper_bound_is_not_tight=True)
assert summary['groups']==groups and summary['partition_refinement_word_checks']==refinements and summary['families']==families
upper=[groups[f]['ALL']['conservative_correct_upper_bound'] for f in families];pred=dict(complete_diagnostics_and_no_actual_exact_excluded=True,nested_bounds_nondecreasing=upper==sorted(upper),proposal_bound_le405=upper[1]<=405,oracle_union_increases_bound_ge10=upper[2]>=upper[1]+10);assert summary['predictions']==pred and summary['joint_descriptive_pass']==all(pred.values())
fixtures=load(O/'fixtures.json');assert fixtures['tests']==12 and fixtures['pass_'] and not fixtures['errors'] and not fixtures['failures']
prior=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],fixtures=12,complete_observation_queries=queries,independent_word_transition_table_checks=word_checks,partition_refinement_word_checks=refinements,case_family_diagnostic_checks=len(expected),actual_mode_consistency_checks=consistent_modes,summary_scope_groups=9,groups=groups,predictions=pred,joint_descriptive_pass=all(pred.values()),prior_unique_hash_checks=len(prior),independent_rational_dominance_proof=True,no_producer_signature_or_bound_kernel_in_reference=True,answer_informed_not_decoder=True,seconds=time.perf_counter()-T));print(dict(status='PASS',upper_bounds=upper,predictions=pred))
