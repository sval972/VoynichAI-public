"""Relevant-stage gate only. Never import a PDF capsule or touch its installation."""
from pathlib import Path
import sys,json,re,hashlib,copy
ROLES={'ORDINARY_HTML':'use_default','REVIEWED_NETWORK_HTML':'require_escalated'}
def normalized(path):
    assert type(path) is str and path and '\0' not in path
    return path.replace('\\','/')
def forbidden(path):
    value=normalized(path).lower()
    return '/envs/e1056_pdf2/' in value or value.endswith('/pymupdf.exe')
class Trace:
    def __init__(self,reader=None):self.events=[];self.reader=reader
    def digest(self,path,phase):
        if forbidden(path):
            self.events.append(dict(path=path,phase=phase,kind='FORBIDDEN_BEFORE_OPEN'));raise ValueError('Forbidden unrelated PDF path')
        self.events.append(dict(path=path,phase=phase,kind='FILE_OPEN'))
        raw=Path(path).read_bytes() if self.reader is None else self.reader(path)
        assert type(raw) is bytes
        return hashlib.sha256(raw).hexdigest()
def records(rows,trace=None):
    assert type(rows) is list and 0<len(rows)<=512
    seen=set();prior='';mapping={}
    for row in rows:
        assert type(row) is dict and set(row)=={'path','sha256'}
        p=row['path'];h=row['sha256'];assert type(p) is str and re.fullmatch('[A-Za-z]:/[^\0]+',p) and '\\' not in p and type(h) is str and re.fullmatch('[0-9a-f]{64}',h)
        if forbidden(p):
            if trace is not None:trace.events.append(dict(path=p,phase='SELECTION',kind='FORBIDDEN_BEFORE_OPEN'))
            raise ValueError('Forbidden PDF selection')
        assert all(s and s not in ['.','..'] and ':' not in s for s in p[3:].split('/'))
        assert p.casefold() not in seen and p>prior;seen.add(p.casefold());prior=p;mapping[p]=h
    return mapping
def validate(cap,master,role,execution_context,interpreter,trace):
    assert role in ROLES and execution_context==ROLES[role]
    assert type(cap) is dict and set(cap)=={'schema','roles','interpreter','inherited_records','runtime_records','binding_records'} and type(cap['schema']) is int and cap['schema']==1 and cap['roles']==list(ROLES)
    assert type(cap['interpreter']) is str and cap['interpreter']==interpreter
    inherited=records(cap['inherited_records'],trace);runtime=records(cap['runtime_records'],trace);bindings=records(cap['binding_records'],trace)
    assert cap['interpreter'] in runtime
    assert all(runtime.get(p)==h for p,h in inherited.items())
    assert not(set(runtime)&set(bindings))
    assert json.dumps(cap,sort_keys=True,allow_nan=False)==json.dumps(master,sort_keys=True,allow_nan=False)
    return runtime,bindings
def gate(master,role,execution_context,callback,cap=None,reader=None,interpreter=None):
    trace=Trace(reader);entries=0;runtime_complete=False;value=None;error=None;accepted=False
    cap=master if cap is None else cap;interpreter=normalized(sys.executable) if interpreter is None else interpreter
    try:
        runtime,bindings=validate(cap,master,role,execution_context,interpreter,trace);accepted=True
        for p,h in sorted({**runtime,**bindings}.items()):assert trace.digest(p,'BEFORE')==h,'Selected file hash mismatch'
        runtime_complete=True;entries+=1;value=callback()
        for p,h in sorted({**runtime,**bindings}.items()):assert trace.digest(p,'AFTER')==h,'Selected file changed after callback'
        passed=True
    except Exception as exc:passed=False;error=type(exc).__name__
    return dict(gate_pass=passed,input_capsule_accepted=accepted,runtime_check_complete=runtime_complete,callback_entries=entries,value=value if passed else None,private_error_class=error,selected_file_trace=trace.events,filesystem_open_entries=sum(v['kind']=='FILE_OPEN' for v in trace.events),forbidden_preopen_refusals=sum(v['kind']=='FORBIDDEN_BEFORE_OPEN' for v in trace.events))
