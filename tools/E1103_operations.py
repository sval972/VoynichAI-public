"""Owned process lifecycle, complete ledgers and actual-flow preparation."""
from pathlib import Path
import sys, subprocess, os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1103_pipeline import *
from tools.E1010_process_tree_v2 import stop_tree
from tools import E1103_independent as second

def guard(tag):
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json')
    assert type(g['worker_returncode']) is int and g['worker_returncode']==0
    assert g['stop_reason'] is None and g['storage_events']==[]
    return g

def controller_gate():
    index=read(INDEX);entry=index['controller']
    assert sha(entry['path'])==entry['sha256']
    capsule=read(entry['path'])
    assert capsule['executable'].casefold()==sys.executable.replace('\\','/').casefold()
    assert capsule['version']==sys.version
    for p,h in capsule['files'].items():assert fingerprint(p)==h
    return True

def run(root,name,command,timeout=60):
    stem=root+'/'+name
    write(stem+'_intent.json',dict(utc=now(),command=command,parent_pid=os.getpid(),owned_only=True))
    out=stem+'.stdout.bin';err=stem+'.stderr.bin'
    with local(out).open('xb') as stdout,local(err).open('xb') as stderr:
        child=subprocess.Popen(command,cwd=R,stdout=stdout,stderr=stderr)
        cleanup=None;expired=False
        try:code=child.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            expired=True;cleanup=stop_tree(child,local(stem+'_cleanup'));code=child.wait(timeout=10)
    t=dict(utc=now(),pid=child.pid,parent_pid=os.getpid(),command=command,returncode=code,
           timeout=expired,child_ended=child.poll() is not None,cleanup=cleanup,
           stdout=out,stderr=err,stdout_SHA256=sha(out),stderr_SHA256=sha(err))
    write(stem+'_terminal.json',t)
    assert t['child_ended']
    return t

def actor(root,name,role,input_name,action='normal',runtime=None,capsule=None):
    controller_gate()
    request=dict(mode='OWNED_SIMULATION',role=role,input=INPUTS.get(input_name,input_name),action=action,
                 capsule=capsule or read(INDEX)['readers'][role]['path'])
    p=root+'/'+name+'/request.json';write(p,request)
    command=[runtime or read(SPEC)['bundled'],'-I','-B','-X','utf8',str(R/'tools/E1103_reader.py'),p]
    terminal=run(root,name,command,timeout=0.25 if action=='sleep' else 60)
    raw=local(terminal['stdout']).read_bytes()
    record=strict(raw) if raw else None
    if record is not None:
        assert record['pid']==terminal['pid'] and record['parent_pid']==os.getpid()
    return dict(request=request,terminal=terminal,record=record)

def prepare_pair(root,name):
    actors=[actor(root,name+'_'+role,role,name) for role in ROLES]
    assert all(a['terminal']['returncode']==0 and not a['terminal']['timeout'] for a in actors)
    records=[a['record'] for a in actors]
    raw=validate_pair(records,name)
    m=read('data/metadata/E1103_owned_fixture_manifest_v1.json')
    oracle=[m['complete_expected_texts'][name+'_'+role] for role in ROLES]
    alt=second.pair(records,oracle,[INPUTS[name]]*2,[m['inputs'][INPUTS[name]]]*2)
    assert raw==alt
    write(root+'/'+name+'_pair.json',dict(actors=actors,whole_payload_SHA256=hashlib.sha256(raw).hexdigest(),
          whole_exact_oracles=True,validators_agree=True))
    return raw

def exact_bound():
    left='LF\nCRLF\r\nQUOTES\"\\ COMBINING:e\u0301 NONBMP:\U0001f642 PRIVATE:\ue000 END'
    empty=payload(left,'')
    right='x'*(16384-len(empty))
    assert len(payload(left,right))==16384
    return left,right

def freeze_check():
    freeze=read('data/metadata/E1103_code_freeze_v1.json')
    for p,h in freeze['bindings'].items():assert sha(p)==h
    guard('OP_E1103_freeze_v1')
    controller_gate()
    return freeze
