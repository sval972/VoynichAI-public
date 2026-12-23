"""Adapt already checked E345 audit operations to fixed native populations.

Writes new source only; never reads fit/prediction data or computes outcomes.
All textual replacement counts are explicit; original sources are preserved.
"""
from pathlib import Path
import ast
original=Path('tools/verify_E345_natural_MAP_contrast_v2.py');out=Path('tools/verify_E346_original_native_MAP_contrast_v2.py');assert not out.exists();s=original.read_text(encoding='utf-8')
def replace(a,b,count=1):
 global s
 assert s.count(a)==count,(a,s.count(a),count);s=s.replace(a,b)
replace('from tools.E345_natural_MAP_spec import *','from tools.E346_native_MAP_spec import *')
replace('from tools.E345_audit_helpers import dec,Comparator','from tools.E345_audit_helpers import dec,Comparator\nfrom tools.E282_process_memory import memory')
replace("amend=load('data/metadata/E345_natural_snapshot_amendment_v3.json')\nfor p,h in amend['bindings'].items():assert sha(p)==h,p\n",'')
replace("reg=load('data/metadata/E345_preregistration.json')","reg=load('data/metadata/E346_preregistration.json')")
replace("R=Path('results/E345/v1')","R=Path('results/E346/v1')")
replace("old=Path('results/E339/v1')","old=Path('results/E340/v1')")
start=s.index('prefixes={}');end=s.index('C=Comparator()',start)
s=s[:start]+"from tools.E346_independent_native_inputs import input_gate\nallpairs,pool,support,ready=input_gate();assert ready and load(R/'support.json')==dict(witnesses=support,pre_fit_support_pass=ready,original_pair_identity_exact=True);assert load(R/'fixtures.json')==dict(tests=10,failures=0,errors=0,pass_=True)\nex=load(R/'exposure_receipt.json');assert ex['native_TRAIN_only'] and ex['before_fitting'] and ex['reused_development_not_fresh'] and ex['relevance_review_sha256']==sha('data/metadata/E346_documentary_relevance_review.json') and ex['original_pairs']==1602 and ex['selected_references']==1959\n"+s[end:]
replace('for lang in LANGUAGES:','for vi,lang in enumerate(VIEWS):',2)
replace('enumerate(GROUPS[lang])','enumerate(GROUPS)')
replace("training=[r for oi in range(4) if oi!=gi for r in prefixes[lang,oi]];evaluation=prefixes[lang,gi][:128]","training=[r for other in GROUPS if other!=g for r in pool[lang,other]];evaluation=pool[lang,g];n=len(evaluation);assert n>0")
replace('{lang}_{gi}','{vi}_{gi}',8)
replace("assert len(predicted)==len(evaluation)==128","assert len(predicted)==len(evaluation)==n")
replace('128-supported','n-supported')
replace(',128);',',n);')
replace('/128','/n',4)
replace("'language'","'view'",2)
replace('n=sum(r[\'evaluation_pairs\'] for r in selected)','n=sum(r[\'evaluation_pairs\'] for r in selected)')
replace("('LOCAL_over_ENDING_bits','LOCAL_over_POOL_bits')) else all(v>MARGIN for v in gains['MIXTURE_MAP'].values())","('LOCAL_over_ENDING_bits','LOCAL_over_POOL_bits')) else all(v>MARGIN for v in gains['MIXTURE_MAP'].values())")
replace("bounds.append(bounded)","bounds.append(joint)")
replace('(8,256,1024,11264,5120)','(8,256,1602,17622,8010)')
replace('identical_sources_folds_settings_exposure=True','original_identity_prefit_support_and_10fixtures=ready')
replace("minimum_supported_pairs=all(r['supported_pairs']>=MIN_SUPPORTED_PAIRS for r in graded)","postfit_support=all(sum(r['supported_pairs']>=MIN_PAIRS for r in graded if r['view']==v)>=MIN_SUPPORTED_GROUPS for v in VIEWS)")
replace('independent_arithmetic_and_preservation=True','independent_arithmetic_and_preservation=True')
replace('ordinary_language_pool_benefit_bound=all(v is True for v in bounds)','native_joint_margin_both_witnesses_weightings=all(v is True for v in bounds)')
replace("source_FIT_crossvalidation_previously_exposed=True,ordinary_language_dependence_not_noncopying_truth=True","native_TRAIN_crossvalidation_previously_exposed=True,transcription_adjacency_not_certified_physical_order=True")
replace('old_E339_density_identity_matches','old_E340_density_identity_matches')
replace('source_FIT_folds_exposed_not_fresh','native_TRAIN_folds_exposed_not_fresh')
replace('no_native_or_copying_identification=True','no_copying_or_reading_inference=True')
replace('dict(sources=aggregate','dict(witnesses=aggregate')
replace('assert time.perf_counter()-T<=AUDIT_SECONDS','assert time.perf_counter()-T<=AUDIT_SECONDS and memory()[\'peak_working_set_bytes\']<=2*2**30',2)
replace('Decimal_precision=80,','Decimal_precision=80,memory=memory(),')
# Exactly five scientific gates: operations remain a separate resource gate.
replace("gates=dict(mathematical_qualification=True,","gates=dict(")
replace("native_joint_margin_both_witnesses_weightings=all(v is True for v in bounds))","native_joint_margin_both_witnesses_weightings=all(v is True for v in bounds),operational_caps_and_preservation=load(R/'producer_summary.json')['seconds']<=PRODUCER_SECONDS and load(R/'producer_summary.json')['memory']['peak_working_set_bytes']<=2*2**30 and time.perf_counter()-T<=AUDIT_SECONDS)")
# Meaning of pool-bound diagnostic is now descriptive only; primary is jointgain.
replace('ordinary_language_dependence_not_noncopying_truth','native_dependence_not_copying_truth',0)
ast.parse(s);out.write_text(s,encoding='utf-8');print('Independent native auditor source written; no outcome access')
