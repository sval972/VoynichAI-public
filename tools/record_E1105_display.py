"""Observe completed exact display command without reconstructing source content."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1105_core import *
assert len(sys.argv)==3 and sys.argv[1] in ('owned','console')
kind=sys.argv[1];capture_root(kind);h=sys.argv[2]
assert 0<len(h)<=4096 and len(h)%2==0 and all(c in '0123456789abcdef' for c in h)
v=strict(bytes.fromhex(h));assert type(v['exit_code']) is int and v['exit_code']==0 and v['complete_exact_output_received'] is True
assert read(BASE+'/capture/'+kind+'/receipt.json')['status']=='COMPLETE_ORIGINAL_RETAINED'
write(BASE+'/capture/'+kind+'/display_terminal.json',v)
print('E1105',kind,'complete exact display terminal recorded.')
