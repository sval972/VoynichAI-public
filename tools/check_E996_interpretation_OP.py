from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
a=read('results/E996/v1/independent_audit.json');p=a['projection'];edge=p['counts_by_cohort']['CONSERVATIVE_P0P1_EDGE_SENSITIVITY'];inside=p['counts_by_cohort']['CONSERVATIVE_P0P1_LOCAL']
assert a['prediction_pass']is True and a['complete_numeric_ledger_bytes_identical']is True and p['completed_queries']==p['mathematical_queries']==108 and p['old_neighbor_subset_verified_queries']==108 and p['r0_or_allcopy_equality_verified_queries']==72
assert p['input_counts']==dict(questions=12096,cells=4032,targets=24,resources=50861,old_neighbor_cache=108,old_question_outcomes=12096)and p['recorded_TRAIN_references_checked']==24
assert edge==dict(cells=2016,excluded=2016,weak=0,censored=0,newly_weak=0,cells_with_added_neighbors=180,cells_with_non_power_neighbors=60)
assert inside==dict(cells=2016,excluded=464,weak=1552,censored=0,newly_weak=80,cells_with_added_neighbors=120,cells_with_non_power_neighbors=40)
assert inside['weak']-inside['newly_weak']==1472 and inside['excluded']+inside['newly_weak']==544
c=read('logs/resume_20261019_checkpoint_212.json');assert c['total_original_P0_partial_scopes']==27 and c['closed_scopes']==296 and c['actual_native_shape_analysis_observation']=={'E996':True}and c['fresh_no_native_transcription_body_or_fitted_statistics']is False and c['no_native_feature_design_or_statistics_or_calibration_or_training']is False and c['fresh_scope_no_deliberately_addressed_protected_logical_entity']is True
write('data/metadata/E996_interpretation_check.json',dict(utc=now(),status='PASS',numeric_and_conditional_interpretation_source_bindings={p:sha(p)for p in ['results/E996/v1/independent_audit.json','reports/E996_LAST_ELIGIBLE_INTERPRETATION_ADDENDUM.md','data/metadata/E996_prior_report_display_context.json','logs/resume_20261019_checkpoint_212.json']},old_interior_counts_derived_by_monotone_subset_and_new_weak_definition=True,checkpoint_explicit_native_TRAIN_analysis_not_source_free=True))
print('E996 additive interpretation arithmetic and actual-TRAIN checkpoint flags verified.')
