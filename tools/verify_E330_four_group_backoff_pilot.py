from pathlib import Path
from collections import Counter
from fractions import Fraction as F
import sys,time,math
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E330_pilot_spec import *
from tools.E330_independent_surface_reference import fit,snapshot,probabilities,decimal_bits,nextp
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E330/v1');reg=load('data/metadata/E330_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E330_four_group_backoff_pilot_v1');assert load(R/'fixtures.json')==dict(tests=44,failures=0,errors=0,pass_=True)
split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];metadata={r['group']:r for r in load('results/E329/v1/group_eligibility.json')};assert tuple(sorted(g for g,r in metadata.items() if r['eligible_train']))==GROUPS
selected=[];excluded=[]
for i,r in enumerate(readgz('results/E263/v1/prediction_records.jsonl.gz')):
    row=r['original_reference']['input_row'];group=row['folio_group'];assert split[group]['split']=='train' and r['fold']==folds[group] and r['view'] in VIEWS
    reason='DOCUMENTARY_GROUP' if metadata[group]['documentary_excluded'] else ('OUTSIDE_REGISTERED_GROUPS' if group not in GROUPS else None)
    if reason:excluded.append(dict(E263_prediction_index=i,view=r['view'],group=group,page=row['page'],locus_id=row['locus_id'],token_index=row['token_index'],reason=reason));continue
    word=row['token'];assert word and len(word)<=4096 and set(word)<=set('abcdefghijklmnopqrstuvwxyz') and not any(b in word for b in ('cth','ckh','cfh','cph'))
    role='FIRST' if row['token_index']==0 else 'OTHER';assert r['role']==role
    selected.append(dict(E263_prediction_index=i,view=r['view'],group=group,original_development_fold=r['fold'],original_reference=r['original_reference'],role=role))
assert readgz(R/'selected_references.jsonl.gz')==selected and readgz(R/'excluded_reference_metadata.jsonl.gz')==excluded
support={};ready=True
for view in VIEWS:
    rows=[r for r in selected if r['view']==view];counts={g:sum(r['group']==g for r in rows) for g in GROUPS};marked=sum(bool(set(r['original_reference']['input_row']['token'])&{'f','p'}) for r in rows);enough=sum(counts[g]>=MIN_TOKENS_PER_GROUP for g in GROUPS)>=MIN_SUPPORTED_GROUPS and marked>=MIN_MARKED_TOKENS;ready=ready and enough
    support[view]=dict(group_tokens=counts,marked_token_occurrences=marked,supported_groups=sum(counts[g]>=MIN_TOKENS_PER_GROUP for g in GROUPS),gate=enough)
assert load(R/'support.json')==support;s=load(R/'summary.json');assert s['support']==support and s['support_pass']==ready and s['selected_references']==len(selected) and s['excluded_references']==len(excluded) and s['no_native_validation_final_images_or_language_claim']
receipt=load(R/'exposure_receipt.json');assert receipt==dict(source='results/E263/v1/prediction_records.jsonl.gz',source_sha256=sha('results/E263/v1/prediction_records.jsonl.gz'),allowed_groups=list(GROUPS),selected_references=len(selected),excluded_reference_metadata=len(excluded),native_TRAIN_development_only=True,original_splits_folds_and_exclusions_preserved=True,no_old_fitted_scores_used=True,support_computed_before_any_model_fit=True,registration_sha256=sha('data/metadata/E330_preregistration.json'))
model_count=term_count=row_checks=0;max_nll_difference=0.;metrics=None
if not ready:
    assert s['fitted_models']==s['prediction_records']==0 and s['metrics'] is None
    assert not tuple(R.glob('*_models.jsonl.gz')) and not tuple(R.glob('*_predictions.jsonl.gz'))
    pred=dict(witness_token_support_pass=False,all44_fixtures_models_probabilities_exact=None,BACKOFF_RAW_improves_both_means_both_witnesses=None,all_allograph_gains_shrink_both_means_both_witnesses=None,operational_900seconds_peak1GiB=s['seconds']<=900 and s['memory']['peak_working_set_bytes']<2**30)
else:
    grades=[]
    for view in VIEWS:
        rows=[r for r in selected if r['view']==view]
        for held in GROUPS:
            fitting=[r for r in rows if r['group']!=held];targets=[r for r in rows if r['group']==held];pairs=[(r['original_reference']['input_row']['token'],r['role']) for r in fitting];assert pairs
            refs={};expected_models=[]
            for kind in KINDS:
                for name in MAPPINGS:
                    key=kind+'_'+name;m=fit(pairs,name,kind);refs[key]=m;ss=snapshot(m);expected_models.append(dict(view=view,held_group=held,fitting_indices=[r['E263_prediction_index'] for r in fitting],target_indices=[r['E263_prediction_index'] for r in targets],model=ss));model_count+=1
                    for role,context in sorted(m['c2']):
                        row=[nextp(m,role,context,c) for c in m['options']];assert sum(row,F())==1 and row[-1]>=ss['stop_lower_bound'];row_checks+=1
            assert readgz(R/f'{view}_{held}_models.jsonl.gz')==encode(expected_models)
            saved=readgz(R/f'{view}_{held}_predictions.jsonl.gz');assert len(saved)==len(targets)
            for r,p in zip(targets,saved):
                assert {k:v for k,v in p.items() if k!='models'}==dict(**r,held_group=held);scores={}
                for key,m in refs.items():
                    y,c,ch,total=probabilities(m,r['original_reference']['input_row']['token'],r['role']);expected=dict(canonical=y,canonical_probability=[c.numerator,c.denominator],surface_probability=[ch.numerator,ch.denominator],total_probability=[total.numerator,total.denominator]);actual=p['models'][key];assert {k:actual[k] for k in expected}==expected
                    cb,sb,bits=map(decimal_bits,(c,ch,total));scores[key]=dict(nll_bits=bits,canonical_nll_bits=cb,surface_nll_bits=sb)
                    for field,numeric in scores[key].items():difference=abs(actual[field]-numeric);max_nll_difference=max(max_nll_difference,difference);assert difference<=TOLERANCE
                    term_count+=3
                grades.append(dict(**r,held_group=held,models=scores))
            dump(R/'audit_progress.json',dict(view=view,held_group=held,models_checked=model_count,exact_probability_terms=term_count,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
    assert model_count==80 and len(grades)==len(selected) and s['fitted_models']==80 and s['prediction_records']==len(selected)
    metrics={};groups={};keys=tuple(kind+'_'+name for kind in KINDS for name in MAPPINGS)
    for view in VIEWS:
        rows=[r for r in grades if r['view']==view];metrics[view]={};groups[view]={};nonempty=[g for g in GROUPS if any(r['group']==g for r in rows)]
        for g in GROUPS:
            rr=[r for r in rows if r['group']==g];groups[view][g]={key:dict(tokens=len(rr),total_bits=math.fsum(r['models'][key]['nll_bits'] for r in rr),bits_per_token=math.fsum(r['models'][key]['nll_bits'] for r in rr)/len(rr) if rr else None) for key in keys}
        for key in keys:
            metrics[view][key]=dict(tokens=len(rows),nonempty_groups=len(nonempty),bits_per_token=math.fsum(r['models'][key]['nll_bits'] for r in rows)/len(rows),equal_group_bits_per_token=math.fsum(groups[view][g][key]['bits_per_token'] for g in nonempty)/len(nonempty),bits_per_original_character=math.fsum(r['models'][key]['nll_bits'] for r in rows)/sum(len(r['original_reference']['input_row']['token']) for r in rows),canonical_bits_per_token=math.fsum(r['models'][key]['canonical_nll_bits'] for r in rows)/len(rows),surface_bits_per_token=math.fsum(r['models'][key]['surface_nll_bits'] for r in rows)/len(rows))
            for field,value in metrics[view][key].items():assert abs(s['metrics'][view][key][field]-value)<=TOLERANCE
    saved_groups=load(R/'group_metrics.json')
    for view in VIEWS:
        for group in GROUPS:
            for key in keys:
                for field,value in groups[view][group][key].items():
                    if value is None:assert saved_groups[view][group][key][field] is None
                    else:assert abs(saved_groups[view][group][key][field]-value)<=TOLERANCE*max(1,groups[view][group][key]['tokens'])
    raw_gain=all(m['ADDITIVE_RAW'][field]-m['BACKOFF_RAW'][field]>TOLERANCE for m in metrics.values() for field in ('bits_per_token','equal_group_bits_per_token'))
    shrink=all((m['ADDITIVE_RAW'][field]-m['ADDITIVE_'+name][field])-(m['BACKOFF_RAW'][field]-m['BACKOFF_'+name][field])>TOLERANCE for m in metrics.values() for name in ('ALLOGRAPH_A','ALLOGRAPH_B') for field in ('bits_per_token','equal_group_bits_per_token'))
    pred=dict(witness_token_support_pass=True,all44_fixtures_models_probabilities_exact=True,BACKOFF_RAW_improves_both_means_both_witnesses=raw_gain,all_allograph_gains_shrink_both_means_both_witnesses=shrink,operational_900seconds_peak1GiB=s['seconds']<=900 and s['memory']['peak_working_set_bytes']<2**30)
assert s['predictions']==pred and s['joint_pilot_pass']==all(p is True for p in pred.values());assert time.perf_counter()-T<=900;numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_pilot_pass=all(p is True for p in pred.values()),support_pass=ready,selected_references=len(selected),excluded_references=len(excluded),fitted_models=model_count,exact_probability_terms=term_count,conditional_rows_checked=row_checks,scientific_fixtures=44,max_nll_difference=max_nll_difference,independent_direct_counts_channels_Decimal64_no_model_probability_import=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(dict(status='pass',support=ready,models=model_count,predictions=pred))
