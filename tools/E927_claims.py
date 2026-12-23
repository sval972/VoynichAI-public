"""New section-only gate on the unchanged qualified producer claim schema."""
from tools.E926_claims import check as baseline,TITLE
from tools.E927_sections import section
def check(c,window,raised=False):
 b=baseline(c,window,raised);s=section(window);span=s['body_span'];gt=[];train=[];outside=[]
 for name,target in [('qualifying_selected_GT_claim_indices',gt),('qualifying_selected_TRAIN_claim_indices',train)]:
  for n in b[name]:
   r=c['claims'][n]
   if span is not None and span['start']<=r['start']<r['end']<=span['end']:target.append(n)
   else:outside.append(n)
 ready=not raised and c['kind']=='DOCUMENTARY_WINDOW'and b['HIGH_selected_identity']and span is not None
 result=dict(b);result.update(documentwide_qualifying_selected_GT_claim_indices=b['qualifying_selected_GT_claim_indices'],documentwide_qualifying_selected_TRAIN_claim_indices=b['qualifying_selected_TRAIN_claim_indices'],
  section5=s,outside_section_GT_or_TRAIN_indices=sorted(set(outside)),qualifying_selected_GT_claim_indices=gt,qualifying_selected_TRAIN_claim_indices=train,prediction_pass=bool(gt)if ready else None,secondary_TRAIN_prediction_pass=bool(train)if ready else None,
  P1='NOT_READY_SOURCE_IDENTITY_OR_SECTION'if not ready else'EXPLICIT_SELECTED_STUDY_GT_DEFINITION'if gt else'NO_QUALIFYING_STUDY_GT_DEFINITION_IN_WINDOW')
 return result
