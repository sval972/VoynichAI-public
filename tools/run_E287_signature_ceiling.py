from pathlib import Path
from fractions import Fraction as F
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from src.statistics.fixed_prior_signature_bounds import exclusion
from src.statistics.sparse_spelling_rule_channel import SparseSpellingRuleChannel
T=time.perf_counter();O=Path('results/E287/v1');reg=load('data/metadata/E287_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not O.exists();O.mkdir(parents=True)
suite=unittest.defaultTestLoader.discover('tests',pattern='test_fixed_prior_signature_bounds.py');f=unittest.TextTestRunner(verbosity=1).run(suite);dump(O/'fixtures.json',dict(tests=f.testsRun,errors=len(f.errors),failures=len(f.failures),pass_=f.wasSuccessful()));assert f.wasSuccessful() and f.testsRun==12
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');proposals=readgz('results/E284/v1/proposals.jsonl.gz');models=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];vectors=readgz('results/E286/v1/observation_vectors.jsonl.gz');cases=readgz('results/E286/v1/case_records.jsonl.gz');rows=[];groups={};refinement_checks=0
families=['BACKGROUND_ONLY','PROPOSAL_RULES','ORACLE_UNION']
for lex in lexicons:
    fold=lex['fold'];prior={r['word']:F(2*r['count']+1,lex['lexical_denominator']) for r in lex['word_counts']}
    proposal=tuple((r['spelling'],r['unit']) for r in proposals if r['fold']==fold and r['status']=='PROPOSED');oracle=tuple(sorted(set(proposal)|{(e[1],e[2]) for e in models[fold]['model']['markers']},key=lambda r:(r[1],r[0])))
    channels={name:SparseSpellingRuleChannel(lex['marker_units'],8,rules,F(1,1000)) for name,rules in zip(families,[(),proposal,oracle])};byquery={}
    for vector in [r for r in vectors if r['fold']==fold]:
        if time.perf_counter()-T>600:raise RuntimeError('registered ten-minute signature phase cap')
        words=sorted(vector['analyses']['TOPRULE_LATENT']['statistics']['posterior']);signatures={name:{w:c.signature(vector['surface'],w) for w in words} for name,c in channels.items()}
        # Check partition refinement independent of target answers.
        for low,high in zip(families,families[1:]):
            parent={}
            for word in words:
                child=signatures[high][word]
                if child in parent:assert parent[child]==signatures[low][word]
                else:parent[child]=signatures[low][word]
                refinement_checks+=1
        byquery[vector['observation_index']]=(words,signatures)
    for case in [r for r in cases if r['fold']==fold]:
        words,signatures=byquery[case['observation_index']];truth=case['original_reference']['dipl']
        for family in families:
            result=exclusion(truth,words,prior,signatures[family]);row=encode(dict(target_index=case['target_index'],fold=fold,observation_index=case['observation_index'],changed=case['changed'],family=family,original=truth,diagnostic=result));rows.append(row)
            if family in families[:2]:
                label='BACKGROUND_ONLY' if family=='BACKGROUND_ONLY' else 'TOPRULE_LATENT'
                assert not (case['analyses'][label]['truth']['exact_mode'] and result['excluded'])
    savegz(O/'diagnostics_progress.jsonl.gz',rows);dump(O/'progress.json',dict(fold=fold,diagnostics=len(rows),refinement_checks=refinement_checks,seconds=time.perf_counter()-T));print(dict(fold_complete=fold,seconds=time.perf_counter()-T),flush=True)
savegz(O/'diagnostics.jsonl.gz',rows);assert len(rows)==1500
for family in families:
    groups[family]={}
    for scope in ['ALL','CHANGED','UNCHANGED']:
        selected=[r for r in rows if r['family']==family and (scope=='ALL' or r['changed']==(scope=='CHANGED'))];unsupported=sum(r['diagnostic']['reason']=='TRUTH_OUTSIDE_SUPPORT' for r in selected);dominated=sum(r['diagnostic']['excluded'] and r['diagnostic']['reason']!='TRUTH_OUTSIDE_SUPPORT' for r in selected)
        groups[family][scope]=dict(records=len(selected),outside_support=unsupported,same_signature_exclusions=dominated,conservative_correct_upper_bound=len(selected)-unsupported-dominated,supported_originals=len(selected)-unsupported,supported_original_correct_upper_bound=len(selected)-unsupported-dominated,upper_bound_is_not_tight=True)
upper=[groups[f]['ALL']['conservative_correct_upper_bound'] for f in families]
pred=dict(complete_diagnostics_and_no_actual_exact_excluded=True,nested_bounds_nondecreasing=upper==sorted(upper),proposal_bound_le405=upper[1]<=405,oracle_union_increases_bound_ge10=upper[2]>=upper[1]+10)
dump(O/'summary.json',dict(case_family_diagnostics=1500,families=families,groups=groups,partition_refinement_word_checks=refinement_checks,predictions=pred,joint_descriptive_pass=all(pred.values()),answer_informed_diagnostic_not_a_decoder=True,known_fixed_prior_literal_marker_and_rule_family=True,oracle_union_extra_annotation_supervision=True,not_a_tight_optimum_or_universal_decipherment_impossibility=True,seconds=time.perf_counter()-T));print(dict(status='producer complete',upper_bounds=upper,predictions=pred))
