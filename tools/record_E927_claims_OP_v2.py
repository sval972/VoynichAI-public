from pathlib import Path
import sys,hashlib,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E927_io as io
from tools.E927_claims import TITLE,check as A
from tools.E927_claims_reference import check as B
from tools.E927_sections import section as S
from tools.E927_sections_reference import section as T
io.guard('OP_E927_reading_return_v1');a=io.read(io.BASE+'/window_audit.json');p=a['projection'];w=p['window']
assert p['window_scalars']==16000 and p['unread_remainder_scalars']==18587 and not p['tool_raised'];assert S(w)==T(w)==dict(main5_count=0,body_span=None)
s=w.index(TITLE,w.index('L11:'));row=dict(field='IDENTITY',scope='SELECTED_STUDY',resource_context='Selected citing-work heading in the returned window',literal=TITLE,start=s,end=s+len(TITLE),interpretation='The returned heading identifies the selected citing work; it does not establish that the requested named section is in the fixed window.',confidence='HIGH',abstraction='UNKNOWN')
c=dict(kind='DOCUMENTARY_WINDOW',claims=[row],observations=['The returned window contains the selected paper heading and begins at source line zero.','No qualifying numeric main heading5 occurs in the fixed window; the forward reference to that section is not its heading.','Most source body text repeats the earlier already-read E926 prefix.'],
 inferences=['The named-section reading is unassessable under the prospective readiness rule. This is not a negative annotation result and does not establish why the tool returned this range.'],
 unknowns=['The actual Section5 annotation definitions, creation, uncertainty and study roles remain unassessed.','Internal link resolution, anchor handling, caching and renderer/backend behavior were not observed or diagnosed.','The closed returned remainder is unassessed; no whole-paper or named-section absence follows.','Original DIBCO target identity, provider TRAIN eligibility and physical reference-annotation quality remain unresolved.'],
 contradictions=['The requested named-section reference did not produce a qualifying section heading inside the registered window. Cause UNKNOWN; no fallback, shifted window or repaired pass.'],public_native_example_observed=False)
v=A(c,w);assert v==B(c,w)and v['HIGH_selected_identity']and v['prediction_pass']is None and v['secondary_TRAIN_prediction_pass']is None and v['P1']=='NOT_READY_SOURCE_IDENTITY_OR_SECTION'and v['literal_words']==10
io.write(io.BASE+'/claims.json',c)
# Exposure-only derivation from the TWO ALREADY HUMAN-READ windows, never either rawreturn/tail.
prior=io.read('results/E926/v1/window_audit.json')['projection']['window'];oldbody=prior[prior.index('\nL0:')+1:];newbody=w[w.index('\nL0:')+1:]
common=0
for x,y in zip(oldbody,newbody):
 if x!=y:break
 common+=1
assert common==len(os.path.commonprefix([oldbody,newbody]))
assert common==len(oldbody)and newbody.startswith(oldbody)
io.write('data/metadata/E927_read_window_overlap.json',dict(utc=io.now(),purpose='EXPOSURE_ONLY_NOT_NEW_RESULT_OR_SOURCE_NORMALIZATION',inputs=['results/E926/v1/window_audit.json','results/E927/v1/window_audit.json'],input_file_SHA256=[io.sha('results/E926/v1/window_audit.json'),io.sha(io.BASE+'/window_audit.json')],both_original_read_window_scalars=16000,
 marker='LF_L0_COLON',old_body_prefix_scalars=len(oldbody),new_body_prefix_scalars=len(newbody),common_body_prefix_scalars=common,new_body_suffix_after_old_read_prefix_scalars=len(newbody)-common,old_read_body_is_complete_prefix_of_new_read_body=True,
 old_body_UTF8_SHA256=hashlib.sha256(oldbody.encode('utf8')).hexdigest(),new_body_UTF8_SHA256=hashlib.sha256(newbody.encode('utf8')).hexdigest(),independent_manual_loop_vs_standard_prefix_agree=True,
 only_already_humanread_windows_consumed=True,no_old_rawreturn_closedtail_or_projection_rerender=True,same_work_not_independence_or_pristine=True))
io.write('data/metadata/E927_human_claim_recording.json',dict(utc=io.now(),claim_count=1,literal_words=10,window_SHA256=p['window_UTF8_SHA256'],identity_explicit=True,main5_count=0,GT_and_studyTRAIN_unassessed=True,no_section_absence_or_backend_failurecause_inferred=True,remainder_not_read=True,human_semantics_not_independently_certified=True))
print('E927identityonly/10words, uniqueheading5absent/bothpredictionsNone; read-prefix overlap logged, no tail read.')
