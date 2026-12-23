from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import sys,time,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E289_independent_spelling_reference import SpellingReference,qualification
T=time.perf_counter();O=Path('results/E289/v2');reg=load('data/metadata/E289_preregistration.json');audit=load('data/metadata/E289_audit_registration.json');amend=load('data/metadata/E289_background_field_amendment.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code'],**amend['code']}.items():assert sha(p)==h
assert not (O/'validation.json').exists();fixture_checks=qualification();assert fixture_checks==18258
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');training=readgz('results/E280/v1/candidate_rows.jsonl.gz');fits=readgz('results/E286/v1/fitted_models.jsonl.gz');old=readgz('results/E284/v1/proposals.jsonl.gz');rows=readgz(O/'observation_counts.jsonl.gz');proposals=readgz(O/'proposals.jsonl.gz');totals=readgz(O/'fold_counts.jsonl.gz');lookup={(r['fold'],r['variant'],r['removed_unit'],r['surface']):r for r in rows};assert len(lookup)==len(rows)
assert rows==[json.loads(line) for line in (O/'observation_progress.jsonl').read_text(encoding='utf-8').splitlines()]
partial=[json.loads(line) for line in Path('results/E289/v1/observation_progress.jsonl').read_text(encoding='utf-8').splitlines()];assert partial==rows[:79]
expectedkeys=set();bindings=defaultdict(int);conservation=[];moment_checks=0;full_q_checks=0;observation_checks=0;checked_aggregates={}
def compare(actual,expected):
    global moment_checks
    a={(r['unit'],r['spelling']):r['expected_occurrence_count'] for r in actual};assert len(a)==len(actual) and set(a)==set(expected)
    for key,n in expected.items():assert abs(a[key]-n)<1e-8;moment_checks+=1
for lex,fit in zip(lexicons,fits):
    fold=lex['fold'];prior={r['word']:float(F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']};trainingrows=[r for r in training if r['fold']==fold];rules=tuple(tuple(r) for r in fit['rules']);theta=fit['fit']['theta'];aggregate={v:defaultdict(float) for v in ['FULL','REMOVE_UNIT_RULES']};rrtotal=defaultdict(float);bbtotal=defaultdict(float)
    def observation(reference,row,variant,unit=None,previous=None):
        global moment_checks,full_q_checks,observation_checks
        key=(fold,variant,unit,row['surface']);expectedkeys.add(key);actual=lookup[key];counts=defaultdict(float);rr=defaultdict(float);bb=defaultdict(float);z=0.
        for word in row['candidates']:
            q,c,r,b=reference.statistics(row['surface'],word);assert q>0;mass=prior[word]*q;z+=mass;bindings[variant]+=1
            if previous is not None:assert abs(previous['conditional_probabilities'][word]-q)<1e-10;full_q_checks+=1
            for k,n in c.items():
                if unit is None or k[0]==unit:counts[k]+=mass*n
            if unit is None:
                for k,n in r.items():rr[k]+=mass*n
                for k,n in b.items():bb[k]+=mass*n
            else:assert not any(u==unit for u,spell in r)
        assert z>0 and abs(actual['evidence']-z)<1e-10 and actual['count']==row['count'] and actual['candidates']==len(row['candidates']);counts={k:row['count']*n/z for k,n in counts.items() if n};compare(actual['spelling_counts'],counts)
        for k,n in counts.items():aggregate[variant][k]+=n
        if unit is None:
            rr={k:row['count']*n/z for k,n in rr.items() if n};bb={k:row['count']*n/z for k,n in bb.items() if n};compare(actual['rule_spelling_counts'],rr);compare(actual['background_spelling_counts'],bb)
            for k,n in rr.items():rrtotal[k]+=n
            for k,n in bb.items():bbtotal[k]+=n
        observation_checks+=1
        if time.perf_counter()-T>1200:raise RuntimeError('registered twenty-minute audit cap')
    full=SpellingReference(lex['marker_units'],8,rules,theta,F(1,1000))
    for row,previous in zip(trainingrows,fit['fit']['final_statistics']['records']):observation(full,row,'FULL',previous=previous)
    chosen=[rrtotal.get((unit,spelling),0.) for spelling,unit in rules];background=[sum(n for (u,s),n in bbtotal.items() if u==unit and len(s)==length) for unit in lex['marker_units'] for length in range(1,9)];saved=fit['fit']['final_statistics'];oldbackground=[sum(row['count']*stats['chosen_background'][k] for row,stats in zip(trainingrows,saved['records'])) for k in range(len(lex['marker_units'])*8)]
    assert all(abs(a-b)<1e-8 for a,b in zip(chosen,saved['chosen_rules'])) and all(abs(a-b)<1e-8 for a,b in zip(background,oldbackground))
    for unit in lex['marker_units']:
        ids=[i for i,(spelling,u) in enumerate(rules) if u!=unit];reference=SpellingReference(lex['marker_units'],8,[rules[i] for i in ids],[theta[i] for i in ids],F(1,1000))
        for row in trainingrows:
            if unit in row['surface']:observation(reference,row,'REMOVE_UNIT_RULES',unit)
    for variant,counts in aggregate.items():
        savedcounts=next(r for r in totals if r['fold']==fold and r['variant']==variant);compare(savedcounts['spelling_counts'],counts)
        # Use retained, independently checked binary64 totals for exact ranking.
        checked_aggregates[fold,variant]={(r['unit'],r['spelling']):r['expected_occurrence_count'] for r in savedcounts['spelling_counts']}
    dump(O/'audit_progress.json',dict(fold=fold,observation_checks=observation_checks,candidate_reconstructions=dict(bindings),moment_checks=moment_checks,seconds=time.perf_counter()-T));print(dict(verified_fold=fold,seconds=time.perf_counter()-T),flush=True)
assert set(lookup)==expectedkeys and len(proposals)==296 and len(totals)==10 and bindings['FULL']==129788
frozen=load(O/'proposals_frozen_before_annotation_assessment.json');assert frozen['no_annotation_inventory_read_before_proposals'] and frozen['no_refit_or_target_native_reads']
for p,h in frozen['paths'].items():assert sha(p)==h
models=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];assessment=readgz(O/'annotation_assessment.jsonl.gz');alook={(r['fold'],r['unit'],r['variant']):r for r in assessment};assert len(alook)==296
for proposal in proposals:
    fold,variant,unit=proposal['fold'],proposal['variant'],proposal['unit'];ranked=sorted([(s,n) for (u,s),n in checked_aggregates[fold,variant].items() if u==unit and n>0],key=lambda r:(-r[1],r[0]));total=sum(n for s,n in ranked);eligible=bool(ranked) and total>=.1
    assert proposal['status']==('PROPOSED' if eligible else 'ABSTAIN') and proposal['spelling']==(ranked[0][0] if eligible else None) and proposal['alternatives']==[dict(spelling=s,expected_count=n) for s,n in ranked]
    assert proposal['total_expected_count']==total and proposal['top_expected_count']==(ranked[0][1] if ranked else 0.) and proposal['top_share']==(ranked[0][1]/total if total else None) and proposal['top_count_margin']==(ranked[0][1]-ranked[1][1] if len(ranked)>1 else None)
    actual=sorted({e[1] for e in models[fold]['model']['markers'] if e[2]==unit});row=alook[fold,unit,variant]
    assert row==dict(fold=fold,unit=unit,variant=variant,status=proposal['status'],proposed_spelling=proposal['spelling'],annotated_fitting_alternatives=actual,proposal_in_annotation_inventory=proposal['spelling'] in actual if eligible else None)
variants=['FULL','REMOVE_UNIT_RULES'];oldmap={(r['fold'],r['unit']):r for r in old};groups={};transitions={}
for variant in variants:
    groups[variant]={}
    for cohort in ['ALL','OLD_PROPOSED','OLD_ABSTAIN']:
        selected=[r for r in assessment if r['variant']==variant and (cohort=='ALL' or oldmap[r['fold'],r['unit']]['status']==cohort[4:])];groups[variant][cohort]=dict(entries=len(selected),proposed=sum(r['status']=='PROPOSED' for r in selected),matches=sum(r['proposal_in_annotation_inventory'] is True for r in selected),abstained=sum(r['status']=='ABSTAIN' for r in selected))
match={(r['fold'],r['unit'],r['variant']):r['proposal_in_annotation_inventory'] is True for r in assessment}
for cohort in ['ALL','OLD_PROPOSED','OLD_ABSTAIN']:
    selected=[r for r in old if cohort=='ALL' or r['status']==cohort[4:]];transitions[cohort]={f'{int(a)}_to_{int(b)}':sum(match[r['fold'],r['unit'],'FULL']==a and match[r['fold'],r['unit'],'REMOVE_UNIT_RULES']==b for r in selected) for a,b in [(False,False),(False,True),(True,False),(True,True)]}
full=groups['FULL'];remove=groups['REMOVE_UNIT_RULES'];pred=dict(complete_qualified_extraction_and_conservation_pending_audit=True,old_proposal_matches_gain_ge3=remove['OLD_PROPOSED']['matches']>=full['OLD_PROPOSED']['matches']+3,retains_full_proposal_count_minus5=remove['ALL']['proposed']>=full['ALL']['proposed']-5,old_abstain_new_matches_ge3=remove['OLD_ABSTAIN']['matches']>=3);margins={v:sum(r['variant']==v and r['status']=='PROPOSED' and r['top_count_margin'] is not None and r['top_count_margin']<1e-8 for r in proposals) for v in variants};s=load(O/'summary.json')
assert s['groups']==groups and s['match_transitions']==transitions and s['predictions']==pred and s['joint_descriptive_pass']==all(pred.values()) and s['proposal_top_count_margins_below_1e_minus8']==margins and s['candidate_bindings']==dict(bindings) and s['total_observation_records']==len(rows) and s['removal_observations']==len(rows)-400
prior=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],reference_exact_fixture_word_outputs=fixture_checks,independent_candidate_probability_and_moment_reconstructions=dict(bindings),FULL_saved_word_probability_checks=full_q_checks,complete_observation_contribution_checks=observation_checks,spelling_moment_and_aggregate_checks=moment_checks,all_fold_unit_proposal_checks=296,annotation_set_checks=296,groups=groups,match_transitions=transitions,predictions=pred,joint_descriptive_pass=all(pred.values()),v1_partial79_records_preserved_and_identical=True,prior_unique_hash_checks=len(prior),actual_historical_per_word_moments_not_individually_stored=True,no_producer_count_probability_or_summary_kernel=True,seconds=time.perf_counter()-T));print(dict(status='PASS',groups=groups,predictions=pred))
