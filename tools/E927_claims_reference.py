"""Separate section/range filtering on unchanged scalar claim validator."""
from tools.E926_claims_reference import check as baseline
from tools.E927_sections_reference import section
def check(record,text,raised=False):
 value=baseline(record,text,raised);geometry=section(text);region=geometry['body_span'];definitions=[];training=[];others=[]
 for number in value['qualifying_selected_GT_claim_indices']:
  row=record['claims'][number]
  if region is not None and row['start']>=region['start']and row['end']<=region['end']:definitions.append(number)
  else:others.append(number)
 for number in value['qualifying_selected_TRAIN_claim_indices']:
  row=record['claims'][number]
  if region is not None and row['start']>=region['start']and row['end']<=region['end']:training.append(number)
  else:others.append(number)
 eligible=raised is False and record['kind']=='DOCUMENTARY_WINDOW'and value['HIGH_selected_identity']and region is not None
 result={k:v for k,v in value.items()};result['documentwide_qualifying_selected_GT_claim_indices']=value['qualifying_selected_GT_claim_indices'];result['documentwide_qualifying_selected_TRAIN_claim_indices']=value['qualifying_selected_TRAIN_claim_indices']
 result['section5']=geometry;result['outside_section_GT_or_TRAIN_indices']=sorted(set(others));result['qualifying_selected_GT_claim_indices']=definitions;result['qualifying_selected_TRAIN_claim_indices']=training
 result['prediction_pass']=(len(definitions)>0)if eligible else None;result['secondary_TRAIN_prediction_pass']=(len(training)>0)if eligible else None;result['P1']='NOT_READY_SOURCE_IDENTITY_OR_SECTION'if not eligible else'EXPLICIT_SELECTED_STUDY_GT_DEFINITION'if definitions else'NO_QUALIFYING_STUDY_GT_DEFINITION_IN_WINDOW'
 return result
