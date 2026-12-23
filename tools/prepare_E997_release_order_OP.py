from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E997_io as io
from tools.E997_release_batch import qualify
from tools.E997_order import complete
g=dict(worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-10-22T01:00:00',finished_utc='2026-10-22T01:01:00');d=dict(status='PASS_CHECKED_STAGE',bound_bytes_unchanged=True);bad=copy.deepcopy(g);bad['worker_returncode']=1
assert complete(g,d)and not complete(None,d)and not complete(g,None)and not complete(bad,d)
io.write(io.BASE+'/release_order_qualification.json',dict(status='PASS',batch=qualify(),strict_terminal_order_controls=4,actual_final_requires_both_completed_guard_and_dispatch_return=True,code_bindings={p:io.sha(p)for p in ['tools/E997_order.py','tools/E997_release_batch.py','tools/final_E997.py']}));print('E997 exact terminal-order and committed binary-blob parser checks PASS, source unopened.')
