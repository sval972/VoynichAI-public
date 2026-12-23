"""Record observed complete display process after controller compares whole strings."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1104_transport import *
assert len(sys.argv)==3;phase=sys.argv[1];root=route(phase);h=sys.argv[2]
assert len(h)<=4096 and len(h)%2==0 and all(c in '0123456789abcdef' for c in h)
v=strict(bytes.fromhex(h))
assert set(v)=={'exit_code','complete_exact_output_received','chunk_id','wall_time_seconds','original_whole_bytes','opaque_parts'}
assert type(v['exit_code']) is int and v['exit_code']==0 and v['complete_exact_output_received'] is True
assert read(root+'/receipt.json')['status']=='COMPLETE_EXACT_WHOLE_RECEIPT'
write(root+'/display_command_terminal.json',v)
print('E1104',phase,'complete once-display terminal retained.')
