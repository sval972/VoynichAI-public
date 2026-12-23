"""New scope orchestration, retaining existing immutable process lifecycle primitive."""
from tools.E1104_pipeline import *
from tools.E1103_operations import run

def controller_gate():
    e=read(INDEX)['controller'];assert sha(e['path'])==e['sha256']
    c=read(e['path'])
    assert c['executable'].casefold()==sys.executable.replace('\\','/').casefold() and c['version']==sys.version
    for p,h in c['files'].items():assert fingerprint(p)==h
    return True

def actor(root,name,role,input_name,mode='OWNED_SIMULATION',action='normal',runtime=None,capsule=None):
    controller_gate()
    req=dict(mode=mode,role=role,input=OWNED.get(input_name,input_name),action=action,
             capsule=capsule or read(INDEX)['readers'][role]['path'])
    path=root+'/'+name+'/request.json';write(path,req)
    if mode=='REAL_SOURCE':source_permit(req,path)
    cmd=[runtime or read(SPEC)['bundled'],'-I','-B','-X','utf8',str(R/'tools/E1104_reader.py'),path]
    t=run(root,name,cmd,timeout=0.25 if action=='sleep' else 60)
    raw=local(t['stdout']).read_bytes();assert len(raw)<=1048576
    record=strict(raw) if raw else None
    if record is not None:assert record['pid']==t['pid'] and record['parent_pid']==os.getpid()
    return dict(request=req,request_path=path,terminal=t,record=record)

def pair(root,name,mode='OWNED_SIMULATION'):
    source=name if mode=='REAL_SOURCE' else name
    actors=[actor(root,role if mode=='REAL_SOURCE' else name+'_'+role,role,source,mode) for role in ROLES]
    raw=validate_pair(actors,mode,None if mode=='REAL_SOURCE' else name)
    # Independently serialized complete typed value, no merging or normalization.
    other=dict(experiment='E1104',mode=mode,physical_page=3,
               witnesses=dict(zip(ROLES,[a['record']['text'] for a in actors])))
    assert json.dumps(other,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')==raw
    write(root+'/pair.json' if mode=='REAL_SOURCE' else root+'/'+name+'_pair.json',dict(actors=actors,
          whole_payload_SHA256=hashlib.sha256(raw).hexdigest(),separate_witnesses=True,whole_serializations_agree=True))
    return raw

def exact_bound():
    left='LF\nCRLF\r\nQUOTE\" SLASH\\ COMBININGe\u0301 NONBMP\U0001f642 PRIVATE\ue000'
    right='x'*(16384-len(payload(left,'','OWNED_SIMULATION')))
    assert len(payload(left,right,'OWNED_SIMULATION'))==16384
    return left,right
