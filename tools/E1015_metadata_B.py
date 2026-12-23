from tools.E1009_frame_B import load
from tools.E1009_certificate_B import certify
from tools.E1009_selector_B import select as old_select
from tools.E1010_selection_B import load as old_load
from tools.E1015_selector_B import select
def project(problem):
 pairs=certify(load(problem['input'],problem['profile']),problem['profile']);pilot=old_load(problem['pilot'],problem['pilot_logical_SHA256']);old,original=old_select(pairs)
 if old['prediction_pass'] is not True or original!=pilot:raise ValueError('exact original pilot source membership')
 return select(pairs,pilot,problem['groups'],problem['group_size'])
