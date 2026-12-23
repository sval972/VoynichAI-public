"""Actual audit-hook negative controls, using exclusively owned fixture bytes."""
from pathlib import Path
import sys,subprocess,socket,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E901_read_policy import make_policy
base=R/'results/E901/v1/policy_qualification'
base.mkdir(parents=True,exist_ok=False)
good=base/'allowed.bin';bad=base/'forbidden.bin';out=base/'receipt.json';escape=base/'forbidden_write.bin'
good.write_bytes(b'owned');bad.write_bytes(b'owned forbidden')
audit,denied,opened=make_policy({good,Path(__file__)},out,Path(sys.base_prefix)/'Lib')
sys.addaudithook(audit)
assert good.read_bytes()==b'owned'
checks=[]
for name,fn in [('unadmitted_read',lambda:bad.read_bytes()),
                ('unadmitted_write',lambda:escape.write_bytes(b'forbidden')),
                ('socket_creation',lambda:socket.socket()),
                ('process_creation',lambda:subprocess.Popen([sys.executable,'-c','pass']))]:
    try:fn()
    except PermissionError:checks.append(name)
    else:raise AssertionError(name)
assert len(denied)==4 and not escape.exists()
with out.open('x',encoding='utf8',newline='\n') as f:
    json.dump(dict(status='PASS',positive_read=True,negative_cases=checks,denials=denied,
        owned_fixtures_only=True,no_network_or_child_started=True),f,indent=2);f.write('\n')
print('Actual audit hook: allowed fixture read and four preserved negative denials PASS.')
