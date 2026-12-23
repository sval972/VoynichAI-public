"""Record observed actual once-display command terminal after exact controller equality."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1103_transport import *
assert len(sys.argv)==3 and sys.argv[1] in FLOWS[:3]
flow=sys.argv[1];h=sys.argv[2]
assert 0<len(h)<=4096 and len(h)%2==0 and all(c in '0123456789abcdef' for c in h)
v=strict(bytes.fromhex(h))
assert set(v)=={'exit_code','complete_exact_output_received','chunk_id','wall_time_seconds','original_whole_bytes','opaque_parts'}
assert type(v['exit_code']) is int and v['exit_code']==0 and v['complete_exact_output_received'] is True
assert type(v['original_whole_bytes']) is int and 0<v['original_whole_bytes']<=131072
assert type(v['opaque_parts']) is int and v['opaque_parts']>0
freeze_check();assert read(BASE+'/actual/transport/'+flow+'/receipt.json')['status']=='COMPLETE_EXACT_WHOLE_RECEIPT'
write(BASE+'/actual/transport/'+flow+'/display_command_terminal.json',v)
print('E1103',flow,'complete once-display command terminal recorded.')
