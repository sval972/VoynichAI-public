from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
from tools.E936_observations import check as A
from tools.E936_observations_reference import check as B
v=io.read(io.BASE+'/view/return.json');assert v['status']in ['COMPLETE','PARTIAL','TRUNCATED','NOT_EMITTED']and v['intent_SHA256']==io.sha(io.BASE+'/view/intent.json')and v['capture_receipt_SHA256']==io.sha(io.BASE+'/view/capture_receipt.json')
o=io.read(io.BASE+'/observations.json');a=A(o,v['status']=='COMPLETE');assert a==B(o,v['status']=='COMPLETE')
if v['status']=='COMPLETE':assert io.read(io.BASE+'/view/capture_receipt.json')['emit_ready']is True
io.write(io.BASE+'/view/observation_completion.json',dict(utc=io.now(),view_return_SHA256=io.sha(io.BASE+'/view/return.json'),observation_SHA256=io.sha(io.BASE+'/observations.json'),schema_agreement=True,original_once_no_redisplay=True,known_primed_TRAIN_not_independent_confirmation=True,H006='UNTESTED',all_semantic_fields_unestablished=True));print('E936 immediatepairedreturn and frozenobservation ledger schema agree; no visualtruth certification.')
