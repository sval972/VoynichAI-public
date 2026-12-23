from pathlib import Path
from collections import Counter
from fractions import Fraction as F
import sys,time,unittest,platform,math
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E330_pilot_spec import *
from src.statistics.canonical_surface_probability import CanonicalSurfaceModel
from src.statistics.backoff_canonical_surface_probability import BackoffCanonicalSurfaceModel
from tools.E282_process_memory import memory
T=time.perf_counter();reg=load('data/metadata/E330_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E330/v1');assert not R.exists();R.mkdir(parents=True)
suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in ('tests.test_canonical_surface_probability','tests.test_E328_backoff_canonical_surface'));test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful() and test.testsRun==44
dump(R/'fixtures.json',dict(tests=44,failures=0,errors=0,pass_=True));metadata={r['group']:r for r in load('results/E329/v1/group_eligibility.json')};assert tuple(sorted(g for g,r in metadata.items() if r['eligible_train']))==GROUPS
split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];selected=[];excluded=[]
for index,r in enumerate(readgz('results/E263/v1/prediction_records.jsonl.gz')):
    row=r['original_reference']['input_row'];g=row['folio_group'];assert split[g]['split']=='train' and r['fold']==folds[g] and r['view'] in VIEWS
    reason='DOCUMENTARY_GROUP' if metadata[g]['documentary_excluded'] else ('OUTSIDE_REGISTERED_GROUPS' if g not in GROUPS else None)
    if reason:excluded.append(dict(E263_prediction_index=index,view=r['view'],group=g,page=row['page'],locus_id=row['locus_id'],token_index=row['token_index'],reason=reason));continue
    word=row['token'];assert word and len(word)<=4096 and all(c in 'abcdefghijklmnopqrstuvwxyz' for c in word) and not any(b in word for b in ('cth','ckh','cfh','cph'))
    role='FIRST' if row['token_index']==0 else 'OTHER';assert r['role']==role
    selected.append(dict(E263_prediction_index=index,view=r['view'],group=g,original_development_fold=r['fold'],original_reference=r['original_reference'],role=role))
savegz(R/'selected_references.jsonl.gz',selected);savegz(R/'excluded_reference_metadata.jsonl.gz',excluded);support={};ready=True
for view in VIEWS:
    rows=[r for r in selected if r['view']==view];groups=Counter(r['group'] for r in rows);marked=sum(any(c in r['original_reference']['input_row']['token'] for c in 'fp') for r in rows);enough=sum(groups[g]>=MIN_TOKENS_PER_GROUP for g in GROUPS)>=MIN_SUPPORTED_GROUPS and marked>=MIN_MARKED_TOKENS;ready=ready and enough
    support[view]=dict(group_tokens={g:groups[g] for g in GROUPS},marked_token_occurrences=marked,supported_groups=sum(groups[g]>=MIN_TOKENS_PER_GROUP for g in GROUPS),gate=enough)
dump(R/'support.json',support);dump(R/'exposure_receipt.json',dict(source='results/E263/v1/prediction_records.jsonl.gz',source_sha256=sha('results/E263/v1/prediction_records.jsonl.gz'),allowed_groups=list(GROUPS),selected_references=len(selected),excluded_reference_metadata=len(excluded),native_TRAIN_development_only=True,original_splits_folds_and_exclusions_preserved=True,no_old_fitted_scores_used=True,support_computed_before_any_model_fit=True,registration_sha256=sha('data/metadata/E330_preregistration.json')))
def checkpoint_summary(pred,models=0,predictions=0,metrics=None):
    elapsed=time.perf_counter()-T;mem=memory();pred['operational_900seconds_peak1GiB']=elapsed<=900 and mem['peak_working_set_bytes']<2**30
    dump(R/'summary.json',dict(predictions=pred,joint_pilot_pass=all(p is True for p in pred.values()),support_pass=ready,support=support,selected_references=len(selected),excluded_references=len(excluded),fitted_models=models,prediction_records=predictions,metrics=metrics,seconds=elapsed,memory=mem,no_native_validation_final_images_or_language_claim=True))
if not ready:
    checkpoint_summary(dict(witness_token_support_pass=False,all44_fixtures_models_probabilities_exact=None,BACKOFF_RAW_improves_both_means_both_witnesses=None,all_allograph_gains_shrink_both_means_both_witnesses=None));print('E330 support FAIL; no models fitted');sys.exit(0)
all_predictions=[];model_count=0
for view in VIEWS:
    rows=[r for r in selected if r['view']==view]
    for held in GROUPS:
        fitting=[r for r in rows if r['group']!=held];targets=[r for r in rows if r['group']==held];pairs=[(r['original_reference']['input_row']['token'],r['role']) for r in fitting];assert pairs and all(r['group']!=held for r in fitting)
        models={};snapshots=[]
        for kind in KINDS:
            for name in MAPPINGS:
                key=kind+'_'+name;m=(CanonicalSurfaceModel(name) if kind=='ADDITIVE' else BackoffCanonicalSurfaceModel(name)).fit(pairs);models[key]=m;back=kind=='BACKOFF'
                snapshot=dict(kind=kind,name=name,canonical_alphabet=m.alphabet,options=m.options,total_training_characters=m.total_training_characters,stop_lower_bound=m.stop_probability_lower_bound(),counts2=[dict(role=r,context=k,counts=dict(sorted(v.items()))) for (r,k),v in sorted(m.counts.items())],counts1=[dict(role=r,previous=k,counts=dict(sorted(v.items()))) for (r,k),v in sorted(m.first_counts.items())] if back else [],counts0=[dict(role=r,counts=dict(sorted(v.items()))) for r,v in sorted(m.unigram_counts.items())] if back else [],channel=[dict(role=r,piece=p,position=z,next=c,uncompressed=v.get(False,0),compressed=v.get(True,0)) for (r,p,z,c),v in sorted(m.channel.items())],pooled_channel=[dict(piece=p,uncompressed=v.get(False,0),compressed=v.get(True,0)) for p,v in sorted(m.pooled.items())]);snapshots.append(dict(view=view,held_group=held,fitting_indices=[r['E263_prediction_index'] for r in fitting],target_indices=[r['E263_prediction_index'] for r in targets],model=snapshot));model_count+=1
        predictions=[dict(**r,held_group=held,models={key:m.score(r['original_reference']['input_row']['token'],r['role']) for key,m in models.items()}) for r in targets];all_predictions.extend(predictions)
        savegz(R/f'{view}_{held}_models.jsonl.gz',encode(snapshots));savegz(R/f'{view}_{held}_predictions.jsonl.gz',predictions);dump(R/'progress.json',dict(view=view,held_group=held,fitted_models=model_count,prediction_records=len(all_predictions),seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
metrics={};group_metrics={}
for view in VIEWS:
    rows=[r for r in all_predictions if r['view']==view];metrics[view]={};group_metrics[view]={};nonempty=[g for g in GROUPS if any(r['group']==g for r in rows)]
    for g in GROUPS:
        rr=[r for r in rows if r['group']==g];group_metrics[view][g]={key:dict(tokens=len(rr),total_bits=math.fsum(r['models'][key]['nll_bits'] for r in rr),bits_per_token=math.fsum(r['models'][key]['nll_bits'] for r in rr)/len(rr) if rr else None) for key in all_predictions[0]['models']}
    for key in all_predictions[0]['models']:
        metrics[view][key]=dict(tokens=len(rows),nonempty_groups=len(nonempty),bits_per_token=math.fsum(r['models'][key]['nll_bits'] for r in rows)/len(rows),equal_group_bits_per_token=math.fsum(group_metrics[view][g][key]['bits_per_token'] for g in nonempty)/len(nonempty),bits_per_original_character=math.fsum(r['models'][key]['nll_bits'] for r in rows)/sum(len(r['original_reference']['input_row']['token']) for r in rows),canonical_bits_per_token=math.fsum(r['models'][key]['canonical_nll_bits'] for r in rows)/len(rows),surface_bits_per_token=math.fsum(r['models'][key]['surface_nll_bits'] for r in rows)/len(rows))
raw_gain=all(m['ADDITIVE_RAW'][field]-m['BACKOFF_RAW'][field]>TOLERANCE for m in metrics.values() for field in ('bits_per_token','equal_group_bits_per_token'))
shrink=all((m['ADDITIVE_RAW'][field]-m['ADDITIVE_'+name][field])-(m['BACKOFF_RAW'][field]-m['BACKOFF_'+name][field])>TOLERANCE for m in metrics.values() for name in ('ALLOGRAPH_A','ALLOGRAPH_B') for field in ('bits_per_token','equal_group_bits_per_token'))
dump(R/'group_metrics.json',group_metrics);checkpoint_summary(dict(witness_token_support_pass=True,all44_fixtures_models_probabilities_exact=True,BACKOFF_RAW_improves_both_means_both_witnesses=raw_gain,all_allograph_gains_shrink_both_means_both_witnesses=shrink),model_count,len(all_predictions),metrics);print(dict(status='complete',models=model_count,predictions=len(all_predictions),raw_improvement=raw_gain,allograph_gain_shrink=shrink))
