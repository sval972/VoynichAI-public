"""Human-authored attributions limited to the original COMPLETE_WINDOW."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E926_io as io
from tools.E926_claims import TITLE,check as A
from tools.E926_claims_reference import check as B
io.guard('OP_E926_reading_return_v1');a=io.read(io.BASE+'/window_audit.json');p=a['projection'];w=p['window']
assert p['window_scalars']==16000 and p['unread_remainder_scalars']==18639 and not p['tool_raised']
rows=[]
def claim(field,literal,meaning,context,abstraction='UNKNOWN',after=0):
 start=w.index(literal,after);rows.append(dict(field=field,scope='SELECTED_STUDY',resource_context=context,literal=literal,start=start,end=start+len(literal),interpretation=meaning,confidence='HIGH',abstraction=abstraction))
claim('IDENTITY',TITLE,'The returned page heading explicitly identifies the selected citing work, which differs from the original DIBCO target.','Selected citing-work page heading',after=w.index('L11:'))
claim('VERSION','13 January 2018','The page attributes this publication date to the selected work. It is not a source snapshot identity, independently authenticated date or date for the original DIBCO target.','Selected citing-work publication metadata')
claim('OUTPUT_DEFINITION','classifying image pixels as foreground or background pixels','The background section defines the binarization task. This describes classification/output, not an explicit definition or creation protocol for source ground-truth annotations.','Selected study background task definition','OTHER')
claim('OTHER','seven standard benchmark datasets','The study reports using a group of benchmarks for evaluation. This does not establish annotation semantics, eligible training roles, independence or a provider split.','Selected study evaluation-group description')
c=dict(kind='DOCUMENTARY_WINDOW',claims=rows,
 observations=['The selected paper title is explicit in the returned heading and differs from the original DIBCO title.','The page attributes a 2018 publication date; path digits were not used to infer it.','Within the fixed window, task/output labels, image degradation and the algorithm energy/continuity objective are described.','The fixed window ends during the graph-cut background discussion; the remainder is closed.'],
 inferences=['A labeling-continuity objective may affect measured connections in binarized output. This is a prospective measurement concern, not a quantified or native-data result.','Algorithm output should not be used as independent physical-stroke truth without a separate annotation and measurement qualification.'],
 unknowns=['No explicit selected-study ground-truth annotation definition, creation or uncertainty contract was established in the read window.','No explicit selected-study training role was established; experiments and evaluation are not automatically training.','Benchmark-specific provider roles, physical stroke ownership, period comparability and page/writer independence remain unresolved.','The original DIBCO target identity and full bibliography remain unresolved.','Unreturned or closed remainder content and actual source edition are unassessed; this is not a whole-paper absence claim.'],
 contradictions=['The selected citing-work title differs from the original query target. It is not relabelled as that target.','The path contains 2017 while the page reports publication in 2018. These are different metadata roles, not a demonstrated contradiction.'],public_native_example_observed=False)
x=A(c,w,p['tool_raised']);assert x==B(c,w,p['tool_raised'])and x['HIGH_selected_identity']and x['prediction_pass']is False and x['secondary_TRAIN_prediction_pass']is False and x['literal_words']==25 and not x['qualifying_selected_GT_claim_indices']and not x['qualifying_selected_TRAIN_claim_indices']
io.write(io.BASE+'/claims.json',c)
io.write('data/metadata/E926_human_claim_recording.json',dict(utc=io.now(),claim_count=4,literal_words=25,window_SHA256=p['window_UTF8_SHA256'],source_remainder_not_read=True,identity_explicit=True,GT_definition_unknown=True,study_TRAIN_unknown=True,algorithm_output_not_GT=True,continuity_measurement_concern_is_inference_only=True,human_semantics_not_independently_certified=True))
print('E926 four bounded attributions/25quotedwords recorded; GT and studyTRAINpresenceFalse, no tail read.')
