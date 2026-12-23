"""First owned actual flow preparation; frozen release before any actor or emission."""
from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1103_transport import *
freeze=freeze_check()
revision=subprocess.run(['git','rev-parse','HEAD'],cwd=R,capture_output=True,check=True).stdout.decode().strip()
assert len(revision)==40
# Verify the release contains the frozen code bytes, not merely an unrelated commit.
for p,h in freeze['bindings'].items():
    tracked=subprocess.run(['git','show',revision+':'+p],cwd=R,capture_output=True)
    assert tracked.returncode==0 and hashlib.sha256(tracked.stdout).hexdigest()==h
root=BASE+'/actual';local(root).mkdir(parents=True,exist_ok=False)
write(root+'/release.json',dict(utc=now(),commit=revision,freeze_SHA256=sha('data/metadata/E1103_code_freeze_v1.json'),
      source_budget=0))
out=root+'/prepared';local(out).mkdir(parents=True,exist_ok=False)
payloads=[prepare_pair(root,'canonical'),prepare_pair(root,'blank'),payload(*exact_bound())]
for flow,raw in zip(FLOWS,payloads):
    with local(out+'/'+flow+'.payload.bin').open('xb') as handle:handle.write(raw)
    with local(out+'/'+flow+'.display.bin').open('xb') as handle:handle.write(display(raw))
left,right=exact_bound()
try:payload(left,right+'x')
except ValueError:pass
else:raise AssertionError('overflow admitted')
write(out+'/PAYLOAD_OVERFLOW_REFUSAL.json',dict(status='REFUSED_WHOLE_OVERFLOW',payload_bytes=16385,
      whole_payload_cap=16384,writer_callbacks=0,not_a_source_window=True))
write('data/metadata/E1103_actual_preparation_v1.json',dict(utc=now(),status='OWNED_WINDOWS_PREPARED_NOT_EMITTED',
      release_commit=revision,flows=list(FLOWS),source_budget=0,all_children_ended=True,
      payloads={flow:sha(out+'/'+flow+'.payload.bin') for flow in FLOWS[:3]}))
print('E1103 frozen owned windows prepared, not emitted; all actors ended; source budget0.')
