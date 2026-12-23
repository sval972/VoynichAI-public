from pathlib import Path
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.canonical_surface_probability import CanonicalSurfaceModel,MAPPINGS,transform
o=Path('results/E263/v1');reg=load('data/metadata/E263_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'prediction_records.jsonl.gz').exists()
toy=[('fa','FIRST'),('tea','FIRST'),('pa','OTHER'),('kea','OTHER'),('ff','OTHER'),('kte','FIRST')];toy_cases=variant_count=0
for name in list(MAPPINGS)[1:]:
    m=CanonicalSurfaceModel(name).fit(toy)
    for size in range(5):
        for chars in product('aekt',repeat=size):
            y=''.join(chars)
            for role in ('FIRST','OTHER'):
                variants=m.surface_variants(y,role);assert sum(p for _,p in variants)==1 and len({x for x,_ in variants})==len(variants)
                for x,p in variants:assert transform(x,m.mapping)[0]==y and m.surface_probability(x,role)[1]==p
                toy_cases+=1;variant_count+=len(variants)
dump(o/'sourcefree_channel_qualification.json',dict(canonical_word_model_role_cases=toy_cases,emitted_variants=variant_count,exact_mass_one=True,unique_preimage=True))
source=readgz('results/E262/v2/reference_records.jsonl.gz');folds=load('data/metadata/E005_development_folds.json')['folds'];selected=[];excluded=[]
for index,r in enumerate(source):
    row=r['original_reference']['input_row'];word=row['token'];reason=r['excluded_reason'] or ('BENCHED_TOKEN' if any(b in word for b in ('cth','ckh','cfh','cph')) else None)
    item=dict(E262_reference_index=index,view=r['view'],original_reference=r['original_reference'],excluded_reason=reason,fold=folds[row['folio_group']])
    (excluded if reason else selected).append(item)
savegz(o/'exclusion_records.jsonl.gz',excluded);models=[];predictions=[]
for view in ('ZL_strict-v1','IT_strict-v1'):
    rows=[r for r in selected if r['view']==view]
    for fold in range(5):
        fitting=[r for r in rows if r['fold']!=fold];target=[r for r in rows if r['fold']==fold];assert fitting and target
        pairs=[(r['original_reference']['input_row']['token'],'FIRST' if r['original_reference']['input_row']['token_index']==0 else 'OTHER') for r in fitting]
        fitted={name:CanonicalSurfaceModel(name).fit(pairs) for name in MAPPINGS}
        for name,m in fitted.items():
            models.append(dict(view=view,excluded_fold=fold,name=name,fitting_reference_indices=[r['E262_reference_index'] for r in fitting],target_reference_indices=[r['E262_reference_index'] for r in target],training_characters_including_EOS=m.total_training_characters,conditional_contexts=len(m.counts),channel_contexts=len(m.channel),EOS_lower_bound=[m.stop_probability_lower_bound().numerator,m.stop_probability_lower_bound().denominator],conditional_counts=[dict(role=k[0],context=k[1],counts=dict(sorted(v.items()))) for k,v in sorted(m.counts.items())],channel_counts=[dict(role=k[0],piece=k[1],position=k[2],next=k[3],uncompressed=v.get(False,0),compressed=v.get(True,0)) for k,v in sorted(m.channel.items())],pooled_channel_counts=[dict(piece=k,uncompressed=v.get(False,0),compressed=v.get(True,0)) for k,v in sorted(m.pooled.items())]))
        for r in target:
            row=r['original_reference']['input_row'];role='FIRST' if row['token_index']==0 else 'OTHER';predictions.append(dict(**r,role=role,models={name:m.score(row['token'],role) for name,m in fitted.items()}))
        dump(o/'progress.json',dict(view=view,excluded_fold=fold,prediction_records=len(predictions),seconds=time.perf_counter()-begin));print(load(o/'progress.json'),flush=True)
        if time.perf_counter()-begin>1200:savegz(o/'incomplete_predictions.jsonl.gz',predictions);dump(o/'incomplete.json',dict(gates_not_scored=True));sys.exit(2)
savegz(o/'prediction_records.jsonl.gz',predictions);dump(o/'fold_models.json',models)
summaries={};groups={}
for view in ('ZL_strict-v1','IT_strict-v1'):
    vr=[r for r in predictions if r['view']==view];bygroup=defaultdict(list)
    for r in vr:bygroup[r['original_reference']['input_row']['folio_group']].append(r)
    groups[view]={g:{name:dict(tokens=len(rs),total_bits=sum(r['models'][name]['nll_bits'] for r in rs),bits_per_token=sum(r['models'][name]['nll_bits'] for r in rs)/len(rs)) for name in MAPPINGS} for g,rs in sorted(bygroup.items())}
    summaries[view]={name:dict(tokens=len(vr),groups=len(bygroup),bits_per_token=sum(r['models'][name]['nll_bits'] for r in vr)/len(vr),equal_folio_bits_per_token=sum(groups[view][g][name]['bits_per_token'] for g in bygroup)/len(bygroup),bits_per_original_character=sum(r['models'][name]['nll_bits'] for r in vr)/sum(len(r['original_reference']['input_row']['token']) for r in vr),canonical_bits_per_token=sum(r['models'][name]['canonical_nll_bits'] for r in vr)/len(vr),surface_bits_per_token=sum(r['models'][name]['surface_nll_bits'] for r in vr)/len(vr)) for name in MAPPINGS}
pred=dict(A_beats_RAW_token_and_equal_folio_both_witnesses=all(s['ABBREV_A']['bits_per_token']<s['RAW']['bits_per_token'] and s['ABBREV_A']['equal_folio_bits_per_token']<s['RAW']['equal_folio_bits_per_token'] for s in summaries.values()),A_beats_B_token_both_witnesses=all(s['ABBREV_A']['bits_per_token']<s['ABBREV_B']['bits_per_token'] for s in summaries.values()),A_beats_both_allographs_token_both_witnesses=all(all(s['ABBREV_A']['bits_per_token']<s[n]['bits_per_token'] for n in ('ALLOGRAPH_A','ALLOGRAPH_B')) for s in summaries.values()))
dump(o/'group_metrics.json',groups);dump(o/'summary.json',dict(predictions=pred,joint_descriptive_pass=all(pred.values()),witness_metrics=summaries,original_reference_rows=len(source),selected_reference_rows=len(selected),excluded_reference_rows=len(excluded),prediction_records=len(predictions),fold_models=len(models),proper_surface_probability_no_length_oracle=True,TRAIN_only=True,no_historical_representation_adoption=True));dump(o/'execution.json',dict(seconds=time.perf_counter()-begin,source_unchanged=True));print(dict(status='generated',predictions=pred))
