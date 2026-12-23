import re
def verify(p,receipts):
 if type(p)is not dict or type(p['prediction_pass'])is not bool or type(receipts)is not list or len(receipts)!=2:raise ValueError('selection coherence types')
 if any(type(r)is not dict or r['status']!='COMPLETE'or type(r['rows'])is not int for r in receipts):raise ValueError('complete selection receipt')
 if p['payload_read_permission']!='CLOSED':raise ValueError('payload remains closed')
 if p['prediction_pass']:
  h=p['selected_logical_SHA256']
  if type(h)is not str or re.fullmatch('[0-9a-f]{64}',h)is None or type(p['selected_pair_count'])is not int or p['selected_pair_count']!=8 or type(p['selected_character_directory_count'])is not int or p['selected_character_directory_count']!=4 or p['role']!='EXTERNAL_CONTROL_DEVELOPMENT_PILOT'or p['output_row_counts']!={'selection':8}:raise ValueError('exact declared selection')
  if any(r['rows']!=8 or r['decoded_SHA256']!=h for r in receipts):raise ValueError('declared selection digest/row linkage')
 else:
  h=None
  if any(p[k]is not None for k in ['selected_pair_count','selected_character_directory_count','role','selected_logical_SHA256'])or p['output_row_counts']!={'selection':0}or any(r['rows']!=0 for r in receipts):raise ValueError('false condition emits no pilot')
 return dict(status='PASS',declared_selection_matches_complete_receipts=True,selected_logical_SHA256=h,payload_read_permission='CLOSED')
