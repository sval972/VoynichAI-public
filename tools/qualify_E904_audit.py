from pathlib import Path
import sys
import copy
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E904_io import read,write,BASE
from tools.E904_producer import analyze
from tools.E904_audit_cases import audit_cases
fixture=read(BASE+'/qualification/owned_valid.json')
doc=fixture['source_document']
source=doc['value']['baseline']['worker_checks']
base=analyze(doc,fixture['configuration'])
assert len(audit_cases(source,base))==2
cases=[]
for name,mutate in [
    ('missing_original_role',lambda x:x['roles'].pop()),
    ('missing_intervention',lambda x:x['roles'][0]['cases'].pop()),
    ('case_ID_corruption',lambda x:x['roles'][0]['cases'][0].update(case_id='other')),
    ('boolean_source_index',lambda x:x['roles'][0]['cases'][0].update(source_row_index=False)),
    ('score_value_changed',lambda x:x['roles'][0]['cases'][0]['rank']['remaining_scores'].__setitem__(0,0.000000001)),
    ('remaining_label_changed',lambda x:x['roles'][0]['cases'][0]['rank']['remaining_labels'].__setitem__(0,999)),
    ('truth_flag_changed',lambda x:x['roles'][0]['cases'][0]['rank'].update(truth_in_menu=True)),
    ('acceptance_changed',lambda x:x['roles'][0]['cases'][0]['rank'].update(accepted=False)),
    ('false_counts_as_bool',lambda x:x['roles'][0]['counts'].update(known_incorrect=False)),
    ('inflated_count',lambda x:x['roles'][0]['counts'].update(known_correct=25)),
    ('gap_claim_changed',lambda x:x['roles'][0]['confidence_gaps'][0].update(retaining_all_known_rejecting_all_unknown_threshold_exists=False)),
    ('missing_confidence_metric',lambda x:x['roles'][0]['confidence_gaps'].pop()),
    ('changed_extreme_IDs',lambda x:x['roles'][0]['confidence_gaps'][0].update(unknown_max_case_ids=[])),
    ('changed_baseline',lambda x:x['roles'][0]['full_menu_baseline'].pop()),
    ('changed_cutoff',lambda x:x.update(original_margin=2e-7)),
    ('changed_class_order',lambda x:x.update(class_order=[362,361,363,364]))]:
    bad=copy.deepcopy(base);mutate(bad)
    try:
        audit_cases(source,bad)
    except (AssertionError,ValueError,TypeError,IndexError,KeyError):
        pass
    else:
        raise AssertionError('countercorruption accepted: '+name)
    cases.append(name)
tied=copy.deepcopy(doc)
for worker in tied['value']['baseline']['worker_checks']:
    for i,row in enumerate(worker['F64']['rows'][:8]):
        row['scores']=[0.75 if j==i%4 else 0.25 for j in range(4)]
negative=analyze(tied,fixture['configuration'])
assert negative['prediction_pass']is False and len(audit_cases(tied['value']['baseline']['worker_checks'],negative))==2
write(BASE+'/audit_qualification.json',dict(status='PASS',owned_countercorruptions_refused=cases,
    valid_positive_and_valid_negative_intervention_accepted=True,
    no_real_retained_score_analysis=True))
print('E904 pure final auditor refuses16owned countercorruptions and accepts valid positive/negative controls.')
