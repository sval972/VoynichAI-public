"""One observer's assessment after complete whole-window receipt; no repeat source display."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1105_core import *
from tools.E1105_candidate_B import check
verify();guard('OP_E1105_actual_v1')
assert read(BASE+'/capture/console/display_terminal.json')['complete_exact_output_received'] is True
assert read(BASE+'/capture/console/receipt.json')['status']=='COMPLETE_ORIGINAL_RETAINED'
a=dict(primary=False,usable=True,candidate=None,association=None,semantic_observers=1,
       reason='The complete managed window explicitly reports Empty search results and no results for the provided query. It supplies no literal registry URL or associated result title/snippet, so there is no eligible first candidate under the fixed host/record gate. This is a negative for this exact query/window, not institutional indexing completeness, document absence, an HTTP status, host correctness, source identity, an encoding contract or a Voynich inference. No query/host/client/source-copy rescue or followup is performed.')
window=local(BASE+'/run/display.bin').read_bytes().decode('ascii')
assert candidate_check(a,window) is check(a,window) is False
write(BASE+'/assessment.json',a)
print('E1105 one-observer assessment False: complete explicit empty query window; no eligible pointer.')
