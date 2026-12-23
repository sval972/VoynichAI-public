from pathlib import Path
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.raw_token_probability import RawTokenProbability
o=Path('results/E264/v1');reg=load('data/metadata/E264_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'prediction_records.jsonl.gz').exists()
toy=[('a','FIRST'),('ae','FIRST'),('fa','OTHER'),('eee','OTHER'),('faf','FIRST'),('ef','OTHER')];mass_records=[];sourcefree_cases=0
for order in (1,2,3,4):
    m=RawTokenProbability(order,'aef').fit(toy)
    for role in ('FIRST','OTHER'):
        mass=F();words=prefixes=0
        for size in range(7):
            for seq in product('aef',repeat=size):mass+=m.probability(''.join(seq),role);words+=1
        survival=sum((m.prefix_probability(''.join(seq),role) for seq in product('aef',repeat=7)),F());prefixes=3**7;assert mass+survival==1
        sourcefree_cases+=words+prefixes;mass_records.append(dict(order=order,role=role,EOS_word_cases=words,surviving_prefix_cases=prefixes,EOS_mass=[mass.numerator,mass.denominator],surviving_mass=[survival.numerator,survival.denominator],combined_mass_one=True))
assert sourcefree_cases==26240;dump(o/'sourcefree_mass.json',dict(cases=sourcefree_cases,records=mass_records))
source=readgz('results/E263/v1/prediction_records.jsonl.gz');out=[];models=[]
for view in ('ZL_strict-v1','IT_strict-v1'):
    rows=[(i,r) for i,r in enumerate(source) if r['view']==view]
    for fold in range(5):
        fitting=[(i,r) for i,r in rows if r['fold']!=fold];target=[(i,r) for i,r in rows if r['fold']==fold];assert fitting and target
        pairs=[(r['original_reference']['input_row']['token'],r['role']) for _,r in fitting];fitted={str(order):RawTokenProbability(order).fit(pairs) for order in (1,3,4)}
        for order,m in fitted.items():models.append(dict(view=view,fold=fold,order=int(order),fitting_E263_indices=[i for i,_ in fitting],target_E263_indices=[i for i,_ in target],total_training_characters_including_EOS=m.total,conditional_contexts=len(m.counts),EOS_lower_bound=[m.EOS_lower_bound().numerator,m.EOS_lower_bound().denominator],conditional_counts=[dict(role=k[0],context=k[1],counts=dict(sorted(v.items()))) for k,v in sorted(m.counts.items())]))
        for index,r in target:out.append(dict(E263_prediction_index=index,E262_reference_index=r['E262_reference_index'],view=view,fold=fold,role=r['role'],original_reference=r['original_reference'],new_RAW_models={order:m.score(r['original_reference']['input_row']['token'],r['role']) for order,m in fitted.items()}))
        dump(o/'progress.json',dict(view=view,fold=fold,predictions=len(out),seconds=time.perf_counter()-begin));print(load(o/'progress.json'),flush=True)
        if time.perf_counter()-begin>600:savegz(o/'incomplete_prediction_records.jsonl.gz',out);dump(o/'incomplete.json',dict(gates_not_scored=True));sys.exit(2)
savegz(o/'prediction_records.jsonl.gz',out);dump(o/'fold_models.json',models);metrics={};gm={}
for view in ('ZL_strict-v1','IT_strict-v1'):
    rows=[r for r in out if r['view']==view];groups=defaultdict(list)
    for r in rows:groups[r['original_reference']['input_row']['folio_group']].append(r)
    gm[view]={g:{order:dict(tokens=len(rs),total_bits=sum(r['new_RAW_models'][order]['nll_bits'] for r in rs),bits_per_token=sum(r['new_RAW_models'][order]['nll_bits'] for r in rs)/len(rs)) for order in ('1','3','4')} for g,rs in sorted(groups.items())}
    metrics[view]={order:dict(tokens=len(rows),groups=len(groups),bits_per_token=sum(r['new_RAW_models'][order]['nll_bits'] for r in rows)/len(rows),equal_folio_bits_per_token=sum(gm[view][g][order]['bits_per_token'] for g in groups)/len(groups),bits_per_original_character=sum(r['new_RAW_models'][order]['nll_bits'] for r in rows)/sum(len(r['original_reference']['input_row']['token']) for r in rows)) for order in ('1','3','4')}
old=load('results/E263/v1/summary.json')['witness_metrics'];pred=dict(RAW3_beats_both_order2_allographs_token_and_folio_both_witnesses=all(all(metrics[v]['3']['bits_per_token']<old[v][m]['bits_per_token'] and metrics[v]['3']['equal_folio_bits_per_token']<old[v][m]['equal_folio_bits_per_token'] for m in ('ALLOGRAPH_A','ALLOGRAPH_B')) for v in metrics),RAW4_beats_RAW3_token_both_witnesses=all(s['4']['bits_per_token']<s['3']['bits_per_token'] for s in metrics.values()),RAW1_worse_than_original_RAW2_token_both_witnesses=all(metrics[v]['1']['bits_per_token']>old[v]['RAW']['bits_per_token'] for v in metrics))
dump(o/'group_metrics.json',gm);dump(o/'summary.json',dict(predictions=pred,joint_descriptive_pass=all(pred.values()),new_RAW_witness_metrics=metrics,reused_E263_metrics=old,reference_records=len(out),new_token_model_predictions=3*len(out),new_fitted_models=len(models),reused_E263_token_model_predictions=5*len(source),not_exact_capacity_match=True,no_length_oracle_or_representation_adoption=True,TRAIN_only=True));dump(o/'execution.json',dict(seconds=time.perf_counter()-begin,original_sources_unchanged=True));print(load(o/'summary.json')['predictions'])
