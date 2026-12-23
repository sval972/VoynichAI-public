"""Exclusive whole emission, mechanically prepared; no semantic selection."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1104_transport import *
assert len(sys.argv)==2;phase=sys.argv[1];route(phase)
raw=local(BASE+'/'+phase+'/prepared/payload.bin').read_bytes();framed=display(raw)
assert framed==local(BASE+'/'+phase+'/prepared/display.bin').read_bytes()
write(BASE+'/'+phase+'/emission_intent.json',dict(utc=now(),whole=True,whole_payload_bytes=len(raw),
      display_bytes=len(framed),display_SHA256=hashlib.sha256(framed).hexdigest(),tool_output_tokens=20000))
sys.stdout.buffer.write(framed)
