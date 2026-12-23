"""Only after exact original receipt and completed source guards, check literal human assessment."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1104_operations import *
from tools.E1104_semantics import envelope
freeze_check();actual=guard('OP_E1104_actual_v1')
prep=read(BASE+'/actual/preparation.json');assert prep['creator_pid']==actual['worker_pid'] and prep['all_children_ended'] is True
receipt=read(BASE+'/actual/transport/receipt.json');assert receipt['status']=='COMPLETE_EXACT_WHOLE_RECEIPT'
t=read(BASE+'/actual/transport/display_command_terminal.json');assert t['exit_code']==0 and t['complete_exact_output_received'] is True
original=local(BASE+'/actual/transport/original_typed_return.json').read_bytes()
assert hashlib.sha256(original).hexdigest()==receipt['original_SHA256']
expected=local(BASE+'/actual/prepared/display.bin').read_bytes()
exact_return(strict(original),expected);second.whole_return(original,expected)
pair_record=read(BASE+'/actual/pair.json');raw=validate_pair(pair_record['actors'],'REAL_SOURCE')
assert raw==local(BASE+'/actual/prepared/payload.bin').read_bytes()
texts=strict(raw)['witnesses'];a=read(BASE+'/semantic_assessment.json')
result=envelope(a,texts)
write(BASE+'/semantic_check.json',dict(utc=now(),status='PASS_LITERAL_ANCHOR_AND_THREE_VALUED_CONTRACT_ONLY',
      primary=result,assessment_SHA256=sha(BASE+'/semantic_assessment.json'),
      source_SHA256=read(SPEC)['source_SHA256'],physical_page=3,semantic_observers=1,
      independent_semantic_verification=False,physical_graphic_truth='UNVERIFIED',
      complete_original_receipt=True,all_owned_children_ended=True))
print('E1104 literal anchors/three-valued classification checked; semantic observers1; primary',result)
