"""Exactly two fresh authorized third-page text witnesses, no semantic assessment."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1104_operations import *
guard('OP_E1104_launch_v1');freeze_check();controller_gate();spec=authorized()
root=BASE+'/actual';local(root).mkdir(parents=True,exist_ok=False)
write(root+'/attempt.json',dict(utc=now(),creator_pid=os.getpid(),source=spec['source'],physical_page=3,
      release_permit_SHA256=sha(BASE+'/launch_permit.json'),source_reader_budget=2,whole_window_budget=1))
raw=pair(root,spec['source'],'REAL_SOURCE')
prepared=root+'/prepared';local(prepared).mkdir(parents=True,exist_ok=False)
with local(prepared+'/payload.bin').open('xb') as h:h.write(raw)
with local(prepared+'/display.bin').open('xb') as h:h.write(display(raw))
write(root+'/preparation.json',dict(utc=now(),creator_pid=os.getpid(),payload_bytes=len(raw),display_bytes=len(display(raw)),
      whole_payload_SHA256=sha(prepared+'/payload.bin'),display_SHA256=sha(prepared+'/display.bin'),
      source_readers=2,all_children_ended=True,not_yet_emitted_or_semantically_assessed=True))
print('E1104 two fresh source reader processes ended; whole paired window prepared, not emitted.')
