from hashlib import sha256
from collections import defaultdict
from fractions import Fraction as F
from tools.E269_control_spec import encode
from tools.E270_control_spec import metrics
from src.statistics.opportunity_abbreviation_channel import OpportunityAbbreviationChannel as Channel

CHANNELS=('OLD_POSITION','OPPORTUNITY_POSITION')
PRIORS=('OPEN_M2','LEX90_M2_10')

def select_indices(source,models,count=100):
    if not isinstance(count,int) or count<1:raise ValueError('positive count required')
    out=[]
    for mr in models:
        ids=mr['target_source_indices']
        if len(ids)<count:raise ValueError('not enough original held records')
        ranked=sorted(ids,key=lambda i:(int(sha256(('E272-all-word-held-v1\0'+source[i]['record_id']).encode('utf-8')).hexdigest(),16),i))
        out.extend((mr['fold'],i) for i in ranked[:count])
    return out

def restore_opportunity(record):
    model=record['model'];c=Channel(model['markers'],'OPPORTUNITY_POSITION');c.training_events=model['training_events'];c.training_statistics=model['training_statistics'];c.fits={ctx:{**f,'weights':tuple(F(*x) for x in f['weights'])} for ctx,f in model['fits'].items()}
    assert encode(c.model_parameters())==model;return c

def summarize(rows,expected=500):
    done=[r for r in rows if r['status']=='COMPLETE'];unresolved=[r for r in rows if r['status']!='COMPLETE'];complete=len(done)==expected and len(rows)==expected;groups={}
    for channel in CHANNELS:
        groups[channel]={}
        for prior in PRIORS:
            groups[channel][prior]={}
            for scope in ('ALL','CHANGED','UNCHANGED'):
                selected=[r for r in done if scope=='ALL' or r['changed']==(scope=='CHANGED')];key=channel+'/'+prior;metrics_rows=[dict(original_reference=r['original_reference'],comparison=r['analyses'][key]['comparison']) for r in selected];finite=[r for r in metrics_rows if r['comparison']['comparison_status']=='FINITE'];a=[r['analyses'][key] for r in selected]
                groups[channel][prior][scope]=dict(records=len(selected),exact=sum(x['truth']['exact_mode'] for x in a),supported=sum(x['supported'] for x in a),truth_not_positive=sum(not x['truth']['positive_candidate'] for x in a),truth_absent_training_vocabulary=sum(not x['truth']['in_training_vocabulary'] for x in a),wrong_ge99pct=sum(not x['truth']['exact_mode'] and x['max_word_posterior'] is not None and F(*x['max_word_posterior'])>=F(99,100) for x in a),full_canonical_loss_infinite=any(not x['supported'] for x in a),full_RAW_loss_infinite=any(not F(*x['comparison']['RAW_probability']) for x in a),finite_comparison_records=len(finite),finite_canonical_metrics=metrics(finite,'canonical'),finite_RAW_metrics=metrics(finite,'RAW'))
    opportunity=groups['OPPORTUNITY_POSITION'];mixture=opportunity['LEX90_M2_10'];recovery=mixture['ALL']['exact']>=F(9,10)*expected and bool(mixture['CHANGED']['records']) and mixture['CHANGED']['exact']>=F(85,100)*mixture['CHANGED']['records']
    density=all(opportunity[p]['ALL']['finite_comparison_records']==expected and groups['OLD_POSITION'][p]['ALL']['finite_comparison_records']==expected and all(opportunity[p]['ALL']['finite_canonical_metrics'][m]<groups['OLD_POSITION'][p]['ALL']['finite_canonical_metrics'][m] for m in ('bits_per_surface','equal_page_bits_per_surface')) for p in PRIORS)
    predictions=dict(all_queries_completed=complete,opportunity_mixture_exact_overall90_and_changed85=recovery if complete else None,opportunity_density_beats_old_both_priors_all_supported=density if complete else None)
    return dict(expected_cases=expected,case_records=len(rows),completed_cases=len(done),unresolved_cases=len(unresolved),predictive_gates_scored=complete,completed_only_diagnostics=not complete,groups=groups,predictions=predictions,joint_descriptive_pass=complete and all(predictions.values()),same_previously_exposed_historical_source=True,no_native_or_calibrated_confidence_claim=True)
