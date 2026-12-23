from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
from itertools import product
from math import log
import sys,time,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E282_independent_word_reference import prepare
from tools.E284_independent_reference import enumerate_expansion_paths
from tools.E284_spelling_reference import spelling_statistics
T=time.perf_counter();O=Path('results/E284/v1');reg=load('data/metadata/E284_preregistration.json');audit=load('data/metadata/E284_audit_registration.json')
for p,h in audit['code'].items():assert sha(p)==h
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'validation.json').exists() and not (O/'incomplete.json').exists()
qualified=load(O/'qualification_validation.json');assert qualified['status']=='pass' and qualified['reference_sha256']==sha('tools/E284_independent_reference.py')
cases=[('x','xy'),('a','aa'),('ü','xy')];weights=[(F(1,4),F(1,8),F(1,5),F(1,10)),(F(2),F(3),F(1,2),F(1,3))];words=sorted(''.join(x) for n in range(5) for x in product('ab',repeat=n))
scientific=readgz(O/'scientific_qualification.jsonl.gz');seen={};paths=0;fixture_checks=0
for ci,units in enumerate(cases):
    for wi,vector in enumerate(weights):
        prepared=prepare(units,2,[log(float(w)) for w in vector])
        for word in words:
            refs,n=enumerate_expansion_paths(word,units,vector);paths+=n
            for raw,(q,counts) in sorted(refs.items()):
                qr,cr=spelling_statistics(raw,word,prepared);expected={key:float(mass/q) for key,mass in counts.items()}
                assert abs(qr-float(q))<1e-10 and set(cr)==set(expected) and all(abs(cr[k]-v)<1e-10 for k,v in expected.items());fixture_checks+=1
                seen[ci,wi,word,raw]=(float(q),expected)
assert len(scientific)==len(seen)==qualified['word_output_cases'] and paths==qualified['exhaustive_paths']
for row in scientific:
    q,counts=seen[row['case'],row['weight_index'],row['word'],row['raw']];actual={(r['unit'],r['spelling']):r['expected'] for r in row['spelling_counts']}
    assert len(actual)==len(row['spelling_counts']) and abs(row['probability']-q)<1e-10 and set(actual)==set(counts) and all(abs(actual[k]-n)<1e-10 for k,n in counts.items())
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');training=readgz('results/E280/v1/candidate_rows.jsonl.gz');fits=readgz('results/E283/v1/fitted_models.jsonl.gz');rows=readgz(O/'observation_counts.jsonl.gz')
assert rows==[json.loads(line) for line in (O/'observation_progress.jsonl').read_text(encoding='utf-8').splitlines()] and len(rows)==400
totals=readgz(O/'fold_spelling_counts.jsonl.gz');assert totals==readgz(O/'fold_spelling_counts_progress.jsonl.gz')
proposals=readgz(O/'proposals.jsonl.gz');assert proposals==readgz(O/'proposals_progress.jsonl.gz')
conservation=load(O/'conservation.json');assert conservation==load(O/'conservation_progress.json')
proposal_freeze=load(O/'proposals_frozen_before_annotation_assessment.json')
for p,h in proposal_freeze['paths'].items():assert sha(p)==h
assert proposal_freeze['no_annotated_expansion_inventory_read_before_proposals']
expected_proposals=[];word_checks=0;spelling_bindings=0
for lex,fit,total,conserve in zip(lexicons,fits,totals,conservation):
    fold=lex['fold'];assert fit['fold']==total['fold']==conserve['fold']==fold
    prior={r['word']:float(F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']};prepared=prepare(lex['marker_units'],8,fit['fit']['theta']);aggregate=defaultdict(float)
    local=[r for r in rows if r['fold']==fold];original=[r for r in training if r['fold']==fold]
    assert len(local)==len(original)==fit['unique_observations']
    for row,old,oldstats in zip(local,original,fit['fit']['final_statistics']['records']):
        assert row['surface']==old['surface'] and row['count']==old['count'] and row['candidates']==len(old['candidates'])
        masses=defaultdict(float);z=0.
        for word in old['candidates']:
            q,counts=spelling_statistics(row['surface'],word,prepared);assert q>0 and abs(oldstats['conditional_probabilities'][word]-q)<1e-10
            mass=prior[word]*q;z+=mass;word_checks+=1
            for key,n in counts.items():masses[key]+=mass*n
        assert z>0 and abs(z-row['evidence'])<1e-10 and abs(z-oldstats['evidence'])<1e-10
        expected={k:row['count']*n/z for k,n in masses.items() if n!=0};actual={(r['unit'],r['spelling']):r['expected_occurrence_count'] for r in row['spelling_counts']}
        assert len(actual)==len(row['spelling_counts']) and set(actual)==set(expected) and all(abs(actual[k]-n)<1e-8 for k,n in expected.items());spelling_bindings+=len(expected)
        for key,n in expected.items():aggregate[key]+=n
        dump(O/'audit_progress.json',dict(fold=fold,word_checks=word_checks,spelling_bindings=spelling_bindings,seconds=time.perf_counter()-T))
        if time.perf_counter()-T>1200:raise RuntimeError('registered twenty-minute independent audit cap')
    actual={(r['unit'],r['spelling']):r['expected_occurrence_count'] for r in total['spelling_counts']};assert len(actual)==len(total['spelling_counts']) and set(actual)==set(aggregate) and all(abs(actual[k]-n)<1e-8 for k,n in aggregate.items())
    features=[sum(n for (u,s),n in aggregate.items() if u==unit and len(s)==length) for unit in lex['marker_units'] for length in range(1,9)];assert all(abs(a-b)<1e-8 for a,b in zip(features,fit['fit']['final_statistics']['chosen'])) and all(abs(a-b)<1e-8 for a,b in zip(features,conserve['expected_counts'])) and conserve['max_marker_length_residual']<1e-8
    for unit in lex['marker_units']:
        # Independently checked counts above use the frozen 1e-8 tolerance.
        # Audit the exact binary64 rank rule on retained counts, rather than
        # demand identical last-bit rounding from different summation orders.
        ranked=sorted([(s,n) for (u,s),n in actual.items() if u==unit],key=lambda r:(-r[1],r[0]));unit_total=sum(n for s,n in ranked);chosen=bool(ranked) and unit_total>=.1
        oldproposal=next(r for r in proposals if r['fold']==fold and r['unit']==unit)
        assert oldproposal['status']==('PROPOSED' if chosen else 'ABSTAIN') and oldproposal['spelling']==(ranked[0][0] if chosen else None)
        assert abs(oldproposal['total_expected_count']-unit_total)<1e-8 and abs(oldproposal['top_expected_count']-(ranked[0][1] if ranked else 0.))<1e-8
        assert [r['spelling'] for r in oldproposal['alternatives']]==[s for s,n in ranked] and all(abs(r['expected_count']-n)<1e-8 for r,(s,n) in zip(oldproposal['alternatives'],ranked))
        if unit_total:assert abs(oldproposal['top_share']-ranked[0][1]/unit_total)<1e-10
        else:assert oldproposal['top_share'] is None
    print(dict(verified_fold=fold,word_checks=word_checks,seconds=time.perf_counter()-T),flush=True)
models=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];assessment=readgz(O/'annotation_assessment.jsonl.gz');assert len(assessment)==len(proposals)
for p,a in zip(proposals,assessment):
    actual=sorted({e[1] for e in models[p['fold']]['model']['markers'] if e[2]==p['unit']})
    assert a==dict(fold=p['fold'],unit=p['unit'],status=p['status'],proposed_spelling=p['spelling'],annotated_fitting_alternatives=actual,proposal_in_annotation_inventory=p['spelling'] in actual if p['status']=='PROPOSED' else None)
selected=[r for r in assessment if r['status']=='PROPOSED'];matches=sum(r['proposal_in_annotation_inventory'] for r in selected);foldcounts=[sum(r['fold']==fold for r in selected) for fold in range(5)]
pred=dict(complete_qualified_extraction_and_conservation=True,at_least5_proposals_every_fold=all(n>=5 for n in foldcounts),at_least_half_proposals_match_annotated_inventory=bool(selected) and 2*matches>=len(selected))
s=load(O/'summary.json');assert s['scientific_word_output_cases']==fixture_checks and s['training_observations']==400 and s['training_candidate_bindings']==word_checks==129788
assert s['marker_unit_records']==len(proposals) and s['proposed']==len(selected) and s['abstained']==len(proposals)-len(selected) and s['proposals_in_annotation_inventory']==matches and s['per_fold_proposal_counts']==foldcounts
assert s['producer_predictions']==dict(complete_qualified_extraction_and_conservation_pending_audit=True,at_least5_proposals_every_fold=pred['at_least5_proposals_every_fold'],at_least_half_proposals_match_annotated_inventory=pred['at_least_half_proposals_match_annotated_inventory'])
f=load(O/'fixtures.json');assert f['tests']==12 and f['pass_'] and f['errors']==f['failures']==0
near_ties=sum(p['status']=='PROPOSED' and len(p['alternatives'])>1 and p['alternatives'][0]['expected_count']-p['alternatives'][1]['expected_count']<1e-8 for p in proposals)
old=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],scientific_word_output_checks=fixture_checks,exhaustive_paths=paths,fixtures=12,training_observation_checks=400,training_candidate_probability_spelling_checks=word_checks,observation_spelling_binding_checks=spelling_bindings,fold_aggregate_conservation_checks=5,proposal_inventory_checks=len(proposals),proposed=len(selected),matches=matches,proposal_top_count_margins_below1e8=near_ties,exact_binary64_ranking_checked_on_independently_verified_retained_counts=True,predictions=pred,joint_descriptive_pass=all(pred.values()),prior_unique_hash_checks=len(old),no_producer_expansion_kernel_in_reference=True,seconds=time.perf_counter()-T));print(dict(status='verified',proposals=len(selected),matches=matches,predictions=pred))
