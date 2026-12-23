from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E929_io as io
from tools.E929_claims import check as A
from tools.E929_claims_reference import check as B
io.guard('OP_E929_reading_return_v1');a=io.read(io.BASE+'/window_audit.json');p=a['projection'];assert p['window_scalars']==p['full_representation_scalars']==235 and p['unread_remainder_scalars']==0 and not p['tool_raised']
c=dict(kind='ACCESS_OR_ERROR_ONLY',claims=[],observations=['The one managedopen returned a normal string containing a tool accessibility message, not an identified paper record or methods text.'],
 inferences=['Neither annotation prediction can be assessed from this return. No work absence or specific network/server/access-control cause follows.'],unknowns=['Original record identity, reference-annotation definition, creation, uncertainty and study/provider roles remain unassessed.','The relationship among catalogue-issued2010, secondarycitation2011 and title2009 is unresolved; none is promoted to a newsource date claim.','Underlying HTTPstatus, redirect, network/server cause and complete paper content were not established.'],contradictions=[],public_native_example_observed=False)
x=A(c,p['window'],p['tool_raised']);assert x==B(c,p['window'],p['tool_raised'])and x['prediction_pass']is None and x['secondary_TRAIN_prediction_pass']is None and not x['HIGH_selected_identity']and x['literal_words']==0 and all(not v for v in x['date_role_claim_indices'].values())
io.write(io.BASE+'/claims.json',c)
io.write('data/metadata/E929_human_claim_recording.json',dict(utc=io.now(),kind='ACCESS_OR_ERROR_ONLY',claim_count=0,literal_words=0,all_date_role_indices_empty=True,window_SHA256=p['window_UTF8_SHA256'],original_paper_identity_annotations_roles_dates_unassessed=True,not_verified_HTTPstatus_or_specific_cause=True,no_source_retry_or_alternatepath=True,remainder_scalars=0,human_semantics_not_independently_certified=True))
print('E929erroronly/zero claims-datefields/bothpredictionsNone recorded, no sourcecause or missingfacts invented.')
