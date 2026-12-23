"""Full selected runtime per actual interpreter; source-free, no installation mutation."""
import sys,json,hashlib,re
from pathlib import Path
from tools import E1087_io as io
def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def context():
    exe=io.normalized(sys.executable);s=io.read(io.SPEC)
    for name,key in [('controller','base_python'),('bundled','bundled_python')]:
        if exe==io.normalized(s[key]):return name
    raise ValueError('Unregistered interpreter')
def capture():
    exe=io.normalized(sys.executable);records={r['path']:r['sha256']for r in io.prior.decoder_runtime()};records[exe]=digest(exe)
    return dict(context=context(),interpreter=exe,interpreter_SHA256=digest(exe),records=[dict(path=p,sha256=h)for p,h in sorted(records.items())])
def schema(cap):
    assert type(cap)is dict and set(cap)=={'context','interpreter','interpreter_SHA256','records'}and cap['context']in ['controller','bundled']and type(cap['interpreter'])is str and type(cap['interpreter_SHA256'])is str and re.fullmatch('[0-9a-f]{64}',cap['interpreter_SHA256'])
    rows=cap['records'];assert type(rows)is list and rows and all(type(v)is dict and set(v)=={'path','sha256'}and type(v['path'])is str and v['path']and type(v['sha256'])is str and re.fullmatch('[0-9a-f]{64}',v['sha256'])for v in rows)
    paths=[v['path']for v in rows];assert paths==sorted(set(paths))and dict((v['path'],v['sha256'])for v in rows).get(cap['interpreter'])==cap['interpreter_SHA256'];return True
def typed(v):return json.dumps(v,sort_keys=True,ensure_ascii=True,separators=(',',':'),allow_nan=False)
def gate(cap,expected_context):
    assert schema(cap)and type(expected_context)is str and expected_context==context()==cap['context']and io.normalized(sys.executable)==cap['interpreter']
    assert typed(capture())==typed(cap)
    assert all(digest(v['path'])==v['sha256']for v in cap['records'])
    return True
def gated(cap,expected_context,callback):
    try:assert gate(cap,expected_context)
    except Exception as e:return dict(gate_pass=False,callback_entries=0,private_error_class=type(e).__name__,value=None)
    return dict(gate_pass=True,callback_entries=1,private_error_class=None,value=callback())
def union(caps):
    records={}
    for cap in caps:
        assert schema(cap)
        for row in cap['records']:
            p,h=row['path'],row['sha256'];assert p not in records or records[p]==h;records[p]=h
    return [dict(path=p,sha256=h)for p,h in sorted(records.items())]
