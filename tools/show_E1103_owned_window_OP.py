"""One exclusive owned whole-window emission with prospective fixed bound."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1103_transport import *
assert len(sys.argv)==2 and sys.argv[1] in FLOWS[:3]
flow=sys.argv[1];freeze_check();guard('OP_E1103_actual_preparation_v1')
i=FLOWS.index(flow)
if i:
    assert read(BASE+'/actual/transport/'+FLOWS[i-1]+'/receipt.json')['status']=='COMPLETE_EXACT_WHOLE_RECEIPT'
path=BASE+'/actual/prepared/'+flow+'.display.bin'
raw=local(path).read_bytes();assert len(raw)<=17408
payload_raw=local(BASE+'/actual/prepared/'+flow+'.payload.bin').read_bytes()
assert raw==display(payload_raw)
write(BASE+'/actual/'+flow+'_emission_intent.json',dict(utc=now(),display_SHA256=sha(path),
      display_bytes=len(raw),whole_payload_bytes=len(payload_raw),tool_output_tokens=20000,
      first_original_return_required=True,owned_only=True))
sys.stdout.buffer.write(raw)
