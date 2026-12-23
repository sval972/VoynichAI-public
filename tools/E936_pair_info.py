from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
assert io.local(io.BASE+'/view/capture_receipt.json').exists()and not io.local(io.BASE+'/view/return.json').exists()
c=io.read(io.BASE+'/view/capture_receipt.json');print(json.dumps(dict(intent_SHA256=io.sha(io.BASE+'/view/intent.json'),capture_receipt_SHA256=io.sha(io.BASE+'/view/capture_receipt.json'),emit_ready=c['emit_ready'],registered_source_tool_calls=c['source_tool_calls'])))
