from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E982_io as io
io.permit();io.guard('OP_E982_reading_prepare_v1');folder=io.BASE+'/reading';intent=io.read(folder+'/intent.json');ret=io.read(folder+'/original_tool_return.json');raw=io.local(intent['path']).read_bytes()
assert io.sha(intent['path'])==intent['SHA256']and len(raw)==intent['ASCII_scalars']<=4096
assert ret['exit_code']==0 and ret['output'].encode('ascii')==raw
io.write(folder+'/return.json',dict(utc=io.now(),status='COMPLETE',original_tool_return_path=folder+'/original_tool_return.json',original_tool_return_SHA256=io.sha(folder+'/original_tool_return.json'),intent_SHA256=io.sha(folder+'/intent.json'),displayed_ASCII_scalars=len(raw),exact_original_output_bytes_verified=True,no_E981_replay=True,participant_plaintext_displayed=False))
print('E982 original small integrity summary read completely; exact exec return retained.')
