from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E921_io as io
from tools.E921_claims import check as A
from tools.E921_claims_reference import check as B
io.guard('OP_E921_reading_return_v1');a=io.read(io.BASE+'/pre_read_audit.json');m=a['metadata'];assert a['stage']=='HTML_METADATA_READY'and m['full_text_scalars']==m['window_scalars']==3770 and m['unread_remainder_scalars']==0
text=m['text_window'];claims=[]
for field,literal,meaning in [
 ('IDENTITY','DIBCO 2019','The title names the selected competition; source self-identification, not external authentication.'),
 ('ROLE_TEST','testing dataset','The selected competition states that its testing release will be made public after the event. This historical statement is not a current availability check or TRAIN role.'),
 ('OTHER','Resulting binary image','Expected output type for the evaluation executable; this does not define what ground-truth foreground labels denote.'),
 ('OTHER','machine-printed and handwritten','The selected competition describes both printed and handwritten material; this does not establish the script, period or roles of actual assets.')]:
 start=text.index(literal);claims.append(dict(field=field,scope='SELECTED_2019_RELEASE',literal=literal,start=start,end=start+len(literal),interpretation=meaning,confidence='HIGH',abstraction='UNKNOWN'))
record=dict(claims=claims,observations=['The complete collected text fits the fixed window.','No qualifying explicit GT_DEFINITION or selected-release ROLE_TRAIN statement observed in that text.','The public static anchor count is23; their entire display list was omitted under the frozen count rule.'],
 inferences=['The documentary label-meaning and TRAIN-readiness questions remain unresolved; a testing release is not admissible training data by implication.'],
 unknowns=['Ground-truth ink/region abstraction and label creation/uncertainty','Selected-release TRAIN role and current data availability','Script/period/scale/ruling and image/label quality','All linked resource bodies, images and labels'],public_native_example_observed=False)
v=A(record,text);assert v==B(record,text)and v['prediction_pass']is False and v['secondary_TRAIN_prediction_pass']is False and v['literal_words']<=25
io.write(io.BASE+'/claims.json',record)
print('E921 four short attributed claims recorded/independently spanchecked; GT and TRAIN predicates False, meanings unknown.')
