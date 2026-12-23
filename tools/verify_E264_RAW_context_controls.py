from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from math import log2,isclose
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.research_checkpoint_helpers import check_guard
o=Path('results/E264/v1');reg=load('data/metadata/E264_preregistration.json');begin=time.perf_counter();check_guard('E264_RAW_context_controls_v1')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'validation.json').exists()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_raw_token_probability','tests.test_canonical_surface_probability','tests.test_abbreviation_rival_inventory'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 68 tests' in q.stderr
def fit(pairs,order):
    counts=defaultdict(Counter);total=0
    for word,role in pairs:
        history='^'*order+word
        for i,c in enumerate(word+'$'):counts[role,history[i:i+order]][c]+=1;total+=1
    return counts,total
def prob(word,role,order,state,alphabet='abcdefghijklmnopqrstuvwxyz',terminate=True):
    counts,_=state;history='^'*order+word;out=F(1)
    for i,c in enumerate(word+('$' if terminate else '')):
        row=counts.get((role,history[i:i+order]),{});out*=F(10*row.get(c,0)+1,10*sum(row.values())+len(alphabet)+1)
    return out
toy=[('a','FIRST'),('ae','FIRST'),('fa','OTHER'),('eee','OTHER'),('faf','FIRST'),('ef','OTHER')];mass_rows=[];cases=0
for order in (1,2,3,4):
    state=fit(toy,order)
    for role in ('FIRST','OTHER'):
        total=F()
        for size in range(7):
            for seq in product('aef',repeat=size):total+=prob(''.join(seq),role,order,state,'aef');cases+=1
        surviving=F()
        for seq in product('aef',repeat=7):surviving+=prob(''.join(seq),role,order,state,'aef',False);cases+=1
        assert total+surviving==1;mass_rows.append(dict(order=order,role=role,EOS_word_cases=1093,surviving_prefix_cases=2187,EOS_mass=[total.numerator,total.denominator],surviving_mass=[surviving.numerator,surviving.denominator],combined_mass_one=True))
assert cases==26240 and load(o/'sourcefree_mass.json')==dict(cases=cases,records=mass_rows)
source=readgz('results/E263/v1/prediction_records.jsonl.gz');saved=readgz(o/'prediction_records.jsonl.gz');models=load(o/'fold_models.json');split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];ptr=mptr=newfractions=oldfractions=contexts=0
for r in source:
    row=r['original_reference']['input_row'];assert split[row['folio_group']]['split']=='train' and r['fold']==folds[row['folio_group']] and r['role']==('FIRST' if row['token_index']==0 else 'OTHER')
for view in ('ZL_strict-v1','IT_strict-v1'):
    rows=[(i,r) for i,r in enumerate(source) if r['view']==view]
    for fold in range(5):
        fitting=[(i,r) for i,r in rows if r['fold']!=fold];target=[(i,r) for i,r in rows if r['fold']==fold];pairs=[(r['original_reference']['input_row']['token'],r['role']) for _,r in fitting];states={order:fit(pairs,order) for order in (1,2,3,4)}
        for order in (1,3,4):
            counts,total=states[order];lower=F(1,10*total+27)
            for key,c in counts.items():
                denominator=10*sum(c.values())+27;assert sum(F(10*c.get(ch,0)+1,denominator) for ch in 'abcdefghijklmnopqrstuvwxyz$')==1 and F(10*c.get('$',0)+1,denominator)>=lower;contexts+=1
            expected=dict(view=view,fold=fold,order=order,fitting_E263_indices=[i for i,_ in fitting],target_E263_indices=[i for i,_ in target],total_training_characters_including_EOS=total,conditional_contexts=len(counts),EOS_lower_bound=[lower.numerator,lower.denominator],conditional_counts=[dict(role=k[0],context=k[1],counts=dict(sorted(v.items()))) for k,v in sorted(counts.items())]);assert expected==models[mptr];mptr+=1
        for index,r in target:
            actual=saved[ptr];expected=dict(E263_prediction_index=index,E262_reference_index=r['E262_reference_index'],view=view,fold=fold,role=r['role'],original_reference=r['original_reference']);assert {k:v for k,v in actual.items() if k!='new_RAW_models'}==expected;word=r['original_reference']['input_row']['token']
            old=prob(word,r['role'],2,states[2]);assert r['models']['RAW']['total_probability']==[old.numerator,old.denominator];oldfractions+=1
            for order in (1,3,4):
                p=prob(word,r['role'],order,states[order]);row=actual['new_RAW_models'][str(order)];assert row['probability']==[p.numerator,p.denominator] and isclose(row['nll_bits'],log2(p.denominator)-log2(p.numerator),abs_tol=1e-10,rel_tol=0);newfractions+=1
            ptr+=1
        dump(o/'audit_progress.json',dict(view=view,fold=fold,references=ptr,new_exact_fractions=newfractions,old_RAW2_exact_fractions=oldfractions,seconds=time.perf_counter()-begin));print(load(o/'audit_progress.json'),flush=True)
        if time.perf_counter()-begin>600:dump(o/'audit_incomplete.json',dict(references=ptr,gates_not_scored=True));sys.exit(2)
assert ptr==len(saved)==len(source)==11290 and mptr==len(models)==30
metrics={};gm={}
for view in ('ZL_strict-v1','IT_strict-v1'):
    rs=[r for r in saved if r['view']==view];groups=defaultdict(list)
    for r in rs:groups[r['original_reference']['input_row']['folio_group']].append(r)
    gm[view]={g:{order:dict(tokens=len(rows),total_bits=sum(r['new_RAW_models'][order]['nll_bits'] for r in rows),bits_per_token=sum(r['new_RAW_models'][order]['nll_bits'] for r in rows)/len(rows)) for order in ('1','3','4')} for g,rows in sorted(groups.items())}
    metrics[view]={order:dict(tokens=len(rs),groups=len(groups),bits_per_token=sum(r['new_RAW_models'][order]['nll_bits'] for r in rs)/len(rs),equal_folio_bits_per_token=sum(gm[view][g][order]['bits_per_token'] for g in groups)/len(groups),bits_per_original_character=sum(r['new_RAW_models'][order]['nll_bits'] for r in rs)/sum(len(r['original_reference']['input_row']['token']) for r in rs)) for order in ('1','3','4')}
assert gm==load(o/'group_metrics.json');old=load('results/E263/v1/summary.json')['witness_metrics'];pred=dict(RAW3_beats_both_order2_allographs_token_and_folio_both_witnesses=all(all(metrics[v]['3']['bits_per_token']<old[v][m]['bits_per_token'] and metrics[v]['3']['equal_folio_bits_per_token']<old[v][m]['equal_folio_bits_per_token'] for m in ('ALLOGRAPH_A','ALLOGRAPH_B')) for v in metrics),RAW4_beats_RAW3_token_both_witnesses=all(s['4']['bits_per_token']<s['3']['bits_per_token'] for s in metrics.values()),RAW1_worse_than_original_RAW2_token_both_witnesses=all(metrics[v]['1']['bits_per_token']>old[v]['RAW']['bits_per_token'] for v in metrics))
assert dict(predictions=pred,joint_descriptive_pass=all(pred.values()),new_RAW_witness_metrics=metrics,reused_E263_metrics=old,reference_records=ptr,new_token_model_predictions=33870,new_fitted_models=30,reused_E263_token_model_predictions=56450,not_exact_capacity_match=True,no_length_oracle_or_representation_adoption=True,TRAIN_only=True)==load(o/'summary.json')
prior=prior_checks();dump(o/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixtures=68,independent_sourcefree_mass_cases=cases,eligible_reference_records=ptr,independently_fitted_new_models=mptr,exact_new_probability_fractions=newfractions,exact_old_RAW2_probability_fractions=oldfractions,exact_conditional_contexts=contexts,all_sources_roles_folds_counts_metrics_predictions_exact=True,no_length_oracle_or_representation_adoption=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(load(o/'validation.json'))
