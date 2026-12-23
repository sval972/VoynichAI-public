from fractions import Fraction as F
from tools.E269_control_spec import encode

PAIRS={'OPEN_M2':'RAW_M2','LEX90_M2_10':'RAW_LEX90_M2_10'}

def metrics(rows,which):
    values={}
    for r in rows:values.setdefault(r['original_reference']['page_event_path'],[]).append(r['comparison'][which+'_nll_bits'])
    total=sum(r['comparison'][which+'_nll_bits'] for r in rows)
    return dict(records=len(rows),pages=len(values),bits_per_surface=total/len(rows) if rows else None,equal_page_bits_per_surface=sum(sum(v)/len(v) for v in values.values())/len(values) if values else None,page_metrics={g:dict(records=len(v),total_bits=sum(v),bits_per_surface=sum(v)/len(v)) for g,v in sorted(values.items())})

def summarize(rows):
    comparison={}
    for label,rawlabel in PAIRS.items():
        original=[r for r in rows if r['pair']==label and r['kind']=='ORIGINAL'];common=[r for r in original if r['comparison']['comparison_status']=='FINITE'];altered=[r for r in rows if r['pair']==label and r['kind']=='ORDER_PERTURBED' and not r['identical_to_original']];bytarget={r['target_index']:r for r in original};paired=[(bytarget[r['target_index']],r) for r in altered if r['comparison']['comparison_status']=='FINITE' and bytarget[r['target_index']]['comparison']['comparison_status']=='FINITE']
        comparison[label]=dict(RAW_model=rawlabel,original_cases=len(original),canonical_original_supported=sum(F(*r['comparison']['canonical_probability'])>0 for r in original),RAW_original_supported=sum(F(*r['comparison']['RAW_probability'])>0 for r in original),canonical_full_original_loss_infinite=any(not F(*r['comparison']['canonical_probability']) for r in original),RAW_full_original_loss_infinite=any(not F(*r['comparison']['RAW_probability']) for r in original),common_original_metrics={which:metrics(common,which) for which in ('canonical','RAW')},altered_cases=len(altered),finite_paired_altered_cases=len(paired),finite_paired_target_indices=[a['target_index'] for a,b in paired],mean_original_gain_on_paired_targets=sum(a['comparison']['canonical_gain_bits'] for a,b in paired)/len(paired) if paired else None,mean_altered_gain_on_paired_targets=sum(b['comparison']['canonical_gain_bits'] for a,b in paired)/len(paired) if paired else None,all_record_status_counts={status:sum(r['comparison']['comparison_status']==status for r in rows if r['pair']==label) for status in ('FINITE','BOTH_ZERO','CANONICAL_ZERO','RAW_ZERO')})
    beats=lambda label:comparison[label]['original_cases']==100 and comparison[label]['common_original_metrics']['canonical']['records']==100 and comparison[label]['common_original_metrics']['canonical']['bits_per_surface']<comparison[label]['common_original_metrics']['RAW']['bits_per_surface'] and comparison[label]['common_original_metrics']['canonical']['equal_page_bits_per_surface']<comparison[label]['common_original_metrics']['RAW']['equal_page_bits_per_surface']
    pred=dict(OPEN_beats_RAW_token_and_page_all_100=beats('OPEN_M2'),mixture_beats_RAW_mixture_token_and_page_all_100=beats('LEX90_M2_10'),canonical_gain_original_exceeds_altered_both_pairs_all_67=all(v['altered_cases']==67 and v['finite_paired_altered_cases']==67 and v['mean_original_gain_on_paired_targets']>v['mean_altered_gain_on_paired_targets'] for v in comparison.values()))
    return dict(comparisons=comparison,predictions=pred,joint_descriptive_pass=all(pred.values()),comparison_records=len(rows),new_RAW_probability_values=len(rows),reused_canonical_evidence_values=len(rows),same_adaptive_pilot=True,extra_aligned_supervision_not_capacity_matched=True,no_native_or_semantic_confidence_claim=True)
