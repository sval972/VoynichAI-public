from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import sys,time,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,readgz,dump,sha,prior_checks
from tools.E289_independent_spelling_reference import SpellingReference,qualification
T=time.perf_counter();O=Path('results/E291/v1');reg=load('data/metadata/E291_preregistration.json');audit=load('data/metadata/E291_audit_registration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert sha(p)==h
assert sha('tools/E289_independent_spelling_reference.py')==audit['reference_sha256']
fixture_result=load(O/'fixtures.json');assert fixture_result['tests']==8 and fixture_result['pass_'] and not fixture_result['errors'] and not fixture_result['failures']
assert not (O/'validation.json').exists();fixture_checks=qualification();assert fixture_checks==18258
lexicons=readgz('results/E280/v1/fold_lexicons.jsonl.gz');inputs={v:readgz(p) for v,p in [('OLD100','results/E280/v1/candidate_rows.jsonl.gz'),('EXPANDED1000','results/E290/v1/candidate_rows.jsonl.gz')]};rows=readgz(O/'observation_counts.jsonl.gz');totals=readgz(O/'fold_counts.jsonl.gz');proposals=readgz(O/'proposals.jsonl.gz');inventories=readgz(O/'rule_inventories.jsonl.gz');lookup={(r['fold'],r['variant'],r['surface']):r for r in rows};assert len(lookup)==len(rows)==3495 and rows==[json.loads(line) for line in (O/'observation_progress.jsonl').read_text(encoding='utf-8').splitlines()]
assert proposals==readgz(O/'proposals_progress.jsonl.gz') and inventories==readgz(O/'rule_inventories_progress.jsonl.gz') and totals==readgz(O/'fold_counts_progress.jsonl.gz')
bindings=defaultdict(int);wordq=0;moment_checks=0;observations=0;checked={};keys=set();maxpostresidual=0.
def compare(actual,expected):
    global moment_checks
    a={(r['unit'],r['spelling']):r['expected_occurrence_count'] for r in actual};assert len(a)==len(actual) and set(a)==set(expected)
    for key,value in expected.items():assert abs(a[key]-value)<1e-8;moment_checks+=1
for lex in lexicons:
    fold=lex['fold'];prior={r['word']:float(F(2*r['count']+1,lex['lexical_denominator'])) for r in lex['word_counts']};reference=SpellingReference(lex['marker_units'],8,(),[],F(1,1000))
    for variant,training in inputs.items():
        aggregate=defaultdict(float)
        for row in [r for r in training if r['fold']==fold]:
            actual=lookup[fold,variant,row['surface']];keys.add((fold,variant,row['surface']));counts=defaultdict(float);z=0.;joint=[]
            for word in row['candidates']:
                q,c,r,b=reference.statistics(row['surface'],word);assert q>0 and not r and c==b;mass=prior[word]*q;z+=mass;joint.append(mass);bindings[variant]+=1;wordq+=1
                for key,n in c.items():counts[key]+=mass*n
            assert z>0 and abs(actual['evidence']-z)<1e-10 and actual['count']==row['count'] and actual['candidates']==len(row['candidates']);residual=abs(sum(m/z for m in joint)-1);assert residual<1e-10;maxpostresidual=max(maxpostresidual,residual);counts={k:row['count']*n/z for k,n in counts.items() if n};compare(actual['spelling_counts'],counts)
            for key,n in counts.items():aggregate[key]+=n
            observations+=1
            if time.perf_counter()-T>1200:raise RuntimeError('registered twenty-minute audit cap')
        saved=next(r for r in totals if r['fold']==fold and r['variant']==variant);compare(saved['spelling_counts'],aggregate);checked[fold,variant]={(r['unit'],r['spelling']):r['expected_occurrence_count'] for r in saved['spelling_counts']};dump(O/'audit_progress.json',dict(fold=fold,variant=variant,observations=observations,candidate_reconstructions=dict(bindings),moment_checks=moment_checks,seconds=time.perf_counter()-T));print(dict(verified_fold=fold,variant=variant,seconds=time.perf_counter()-T),flush=True)
assert keys==set(lookup) and len(proposals)==296 and len(inventories)==20 and len(totals)==10
expected_proposals=[];expected_inventories=[]
for lex in lexicons:
    for variant in ['OLD100','EXPANDED1000']:
        fold=lex['fold'];counts=checked[fold,variant];top1=[];top3=[]
        for unit in lex['marker_units']:
            rank=sorted([(s,n) for (u,s),n in counts.items() if u==unit and n>0],key=lambda r:(-r[1],r[0]));total=sum(n for s,n in rank);eligible=bool(rank) and total>=.1;expected_proposals.append(dict(fold=fold,variant=variant,unit=unit,status='PROPOSED' if eligible else 'ABSTAIN',spelling=rank[0][0] if eligible else None,total_expected_count=total,alternatives=[dict(spelling=s,expected_count=n) for s,n in rank],top_count_margin=rank[0][1]-rank[1][1] if len(rank)>1 else None))
            if eligible:
                for index,(spelling,count) in enumerate(rank[:3],1):
                    if index==1 or count>=.1:
                        entry=dict(unit=unit,spelling=spelling,rank=index,expected_count=count);top3.append(entry)
                        if index==1:top1.append(entry)
        expected_inventories.extend([dict(fold=fold,variant=variant,inventory='TOP1',rules=top1),dict(fold=fold,variant=variant,inventory='TOP3',rules=top3)])
assert proposals==expected_proposals and inventories==expected_inventories
frozen=load(O/'proposals_frozen_before_annotation_assessment.json');assert frozen['no_annotation_inventory_read_before_proposals'] and frozen['no_parameter_fit_or_target_native_reads']
for p,h in frozen['paths'].items():assert sha(p)==h
models=[m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant']=='FULL_POSITION'];known={m['fold']:{(e[2],e[1]) for e in m['model']['markers']} for m in models};assessment=readgz(O/'annotation_assessment.jsonl.gz');r_assessment=readgz(O/'rule_annotation_assessment.jsonl.gz');expected=[];expected_r=[]
for p in proposals:expected.append(dict(fold=p['fold'],variant=p['variant'],unit=p['unit'],status=p['status'],proposed_spelling=p['spelling'],annotated_fitting_alternatives=sorted(s for u,s in known[p['fold']] if u==p['unit']),proposal_in_annotation_inventory=(p['unit'],p['spelling']) in known[p['fold']] if p['status']=='PROPOSED' else None))
for inventory in inventories:expected_r.append(dict(fold=inventory['fold'],variant=inventory['variant'],inventory=inventory['inventory'],rule_count=len(inventory['rules']),matching_rules=sum((r['unit'],r['spelling']) in known[inventory['fold']] for r in inventory['rules']),rules=[dict(**r,in_annotation_inventory=(r['unit'],r['spelling']) in known[inventory['fold']]) for r in inventory['rules']]))
assert assessment==expected and r_assessment==expected_r;groups={}
for variant in ['OLD100','EXPANDED1000']:
    selected=[r for r in assessment if r['variant']==variant];groups[variant]=dict(entries=len(selected),proposed=sum(r['status']=='PROPOSED' for r in selected),abstained=sum(r['status']=='ABSTAIN' for r in selected),TOP1_matches=sum(r['proposal_in_annotation_inventory'] is True for r in selected),inventories={inventory:dict(rules=sum(r['rule_count'] for r in r_assessment if r['variant']==variant and r['inventory']==inventory),matching_rules=sum(r['matching_rules'] for r in r_assessment if r['variant']==variant and r['inventory']==inventory)) for inventory in ['TOP1','TOP3']})
old,new=groups['OLD100'],groups['EXPANDED1000'];multi=new['inventories']['TOP3'];pred=dict(complete_qualified_extraction_and_conservation_pending_audit=True,expanded_TOP1_match_gain_ge10=new['TOP1_matches']>=old['TOP1_matches']+10,expanded_proposal_gain_ge15=new['proposed']>=old['proposed']+15,expanded_TOP3_matching_gain_ge10_precision_ge_half=multi['matching_rules']>=new['TOP1_matches']+10 and 2*multi['matching_rules']>=multi['rules']);margins={variant:sum(r['variant']==variant and r['status']=='PROPOSED' and r['top_count_margin'] is not None and r['top_count_margin']<1e-8 for r in proposals) for variant in groups};s=load(O/'summary.json');assert s['groups']==groups and s['predictions']==pred and s['joint_descriptive_pass']==all(pred.values()) and s['proposal_top_count_margins_below_1e_minus8']==margins and s['candidate_bindings']==dict(bindings) and abs(s['max_source_posterior_sum_residual']-maxpostresidual)<1e-10
prior=prior_checks();dump(O/'validation.json',dict(status='pass',code=audit['code'],exact_reference_fixture_outputs=fixture_checks,independent_candidate_probability_moment_reconstructions=dict(bindings),complete_observation_contribution_checks=observations,spelling_moment_and_aggregate_checks=moment_checks,all_fold_unit_proposal_checks=296,nested_inventory_checks=20,groups=groups,predictions=pred,joint_descriptive_pass=all(pred.values()),prior_unique_hash_checks=len(prior),actual_historical_per_word_moments_not_individually_stored=True,no_producer_probability_count_ranking_or_summary_kernel=True,seconds=time.perf_counter()-T));print(dict(status='PASS',groups=groups,predictions=pred))
