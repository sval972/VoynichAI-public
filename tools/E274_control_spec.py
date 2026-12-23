from collections import defaultdict,Counter
from fractions import Fraction as F
from tools.E269_control_spec import encode
from src.statistics.surface_density_comparison import compare_probabilities

def describe(left,right):
    c=compare_probabilities(left,right);status=c['comparison_status'].replace('CANONICAL_ZERO','LEFT_ZERO').replace('RAW_ZERO','RIGHT_ZERO')
    return dict(left_probability=c['canonical_probability'],right_probability=c['RAW_probability'],left_nll_bits=c['canonical_nll_bits'],right_nll_bits=c['RAW_nll_bits'],left_gain_bits=c['canonical_gain_bits'],comparison_status=status)

def metrics(rows,pair,side):
    pages=defaultdict(list)
    for r in rows:pages[r['original_reference']['page_event_path']].append(r['comparisons'][pair][side+'_nll_bits'])
    return dict(records=len(rows),pages=len(pages),bits_per_surface=sum(v for values in pages.values() for v in values)/len(rows) if rows else None,equal_page_bits_per_surface=sum(sum(v)/len(v) for v in pages.values())/len(pages) if pages else None,page_metrics={p:dict(records=len(v),total_bits=sum(v),bits_per_surface=sum(v)/len(v)) for p,v in sorted(pages.items())})

def summarize(rows,previous):
    groups={}
    for scope in ('ALL','CHANGED','UNCHANGED'):
        chosen=[r for r in rows if scope=='ALL' or r['changed']==(scope=='CHANGED')];a=[r['analysis'] for r in chosen];groups[scope]=dict(records=len(chosen),exact=sum(x['truth']['exact_mode'] for x in a),supported=sum(x['supported'] for x in a),wrong_ge99pct=sum(not x['truth']['exact_mode'] and x['max_word_posterior'] is not None and F(*x['max_word_posterior'])>=F(99,100) for x in a),full_context_CAN_loss_infinite=any(not x['supported'] for x in a))
    comparisons={}
    for pair in ('CONTEXT_CAN_vs_GLOBAL_CAN','CONTEXT_CAN_vs_CONTEXT_RAW','CONTEXT_RAW_vs_GLOBAL_RAW'):
        finite=[r for r in rows if r['comparisons'][pair]['comparison_status']=='FINITE'];comparisons[pair]=dict(finite_records=len(finite),left=metrics(finite,pair,'left'),right=metrics(finite,pair,'right'),full_left_loss_infinite=any(not F(*r['comparisons'][pair]['left_probability']) for r in rows),full_right_loss_infinite=any(not F(*r['comparisons'][pair]['right_probability']) for r in rows))
    def beats(pair):
        c=comparisons[pair];return c['finite_records']==499 and all(c['left'][m]<c['right'][m] for m in ('bits_per_surface','equal_page_bits_per_surface'))
    pred=dict(context_exact_beats492_overall_and174_changed=len(rows)==500 and groups['ALL']['exact']>492 and groups['CHANGED']['exact']>174,context_CAN_beats_global_CAN_token_and_page_fixed499=beats('CONTEXT_CAN_vs_GLOBAL_CAN'),context_CAN_beats_context_RAW_token_and_page_fixed499=beats('CONTEXT_CAN_vs_CONTEXT_RAW'))
    return dict(case_records=len(rows),groups=groups,comparisons=comparisons,context_status_counts=dict(sorted(Counter(r['context_status'] for r in rows).items())),previous_unique_observations=len(previous),previous_status_counts=dict(sorted(Counter(r['status'] for r in previous).items())),predictions=pred,joint_descriptive_pass=all(pred.values()),observed_raw_neighbor_uncertainty_integrated=True,no_true_neighbor_or_target_input=True,same_developmental_historical_cases=True,no_native_or_calibrated_confidence_claim=True)
