"""Complete managed-value encoding and fixed new-scope routing; no Python network/PDF API."""
from pathlib import Path
import sys,os,json,hashlib,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
from tools.E1103_pipeline import strict,ascii_json,fragment_check,exact_return,fingerprint
from tools.E1103_independent import assembled,whole_return
from tools.E1094_selector_B import encode as recursive_encode
from tools.E1103_operations import run
BASE='results/E1105/v1';SPEC='data/metadata/E1105_input_spec.json';FREEZE='data/metadata/E1105_code_freeze.json'
PROFILE='data/metadata/E1105_runtime_v1.json'
PREFIX=b'E1105 COMPLETE MANAGED REGISTRY LOCATOR RETURN\n'
SUFFIX=b'\nEND E1105 COMPLETE MANAGED REGISTRY LOCATOR RETURN\n'

def guard(tag):
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json')
    assert type(g['worker_returncode']) is int and g['worker_returncode']==0 and g['stop_reason'] is None and g['storage_events']==[]
    return g

def verify_map(m):
    assert type(m) is dict and m
    for p,h in m.items():assert sha(p)==h
    return True

def runtime(profile=None):
    p=read(PROFILE) if profile is None else profile
    assert p['interpreter'].casefold()==sys.executable.replace('\\','/').casefold() and p['version']==sys.version
    assert p['record_count']==len(p['files']) and p['record_count']>=54
    for path,h in p['files'].items():assert fingerprint(path)==h
    return True

def verify(owned=False):
    path='data/metadata/E1105_owned_manifest_v1.json' if owned else FREEZE
    verify_map(read(path)['bindings']);runtime()
    if not owned:guard('OP_E1105_freeze_v1')
    return True

def encode_A(value):
    def check(v):
        if type(v) is str:assert all(not 0xd800<=ord(c)<=0xdfff for c in v)
        elif type(v) is list:
            for x in v:check(x)
        elif type(v) is dict:
            for k,x in v.items():assert type(k) is str;check(k);check(x)
        else:assert v is None or type(v) in (bool,int,float)
    check(value);return ascii_json(value)

def encode_B(value):return recursive_encode(value).encode('ascii')

def render(raw):
    assert type(raw) is bytes and len(raw)<=16384
    v=strict(raw);assert encode_A(v)==encode_B(v)==raw
    out=PREFIX+raw+SUFFIX;assert len(out)<=17408
    return out

def envelope(e):
    assert type(e) is dict and set(e)=={'index','call_args','started_utc','finished_utc','return_value','tool_raised'}
    assert type(e['index']) is int and e['index']==0 and type(e['tool_raised']) is bool
    assert encode_A(e['call_args'])==encode_A(read(SPEC)['call'])
    from datetime import datetime,timedelta
    ts=[datetime.fromisoformat(e[k]) for k in ('started_utc','finished_utc')]
    assert all(t.tzinfo and t.utcoffset()==timedelta(0) for t in ts) and ts[0]<=ts[1]
    value=e['return_value'];error=value.get('isError',False) if type(value) is dict else False
    assert type(error) is bool
    return e['tool_raised'] or error

def actor_value(role,path,owned,action='normal'):
    assert role in ('A','B') and type(owned) is bool
    prefix=BASE+'/qualification/' if owned else BASE+'/raw/'
    assert type(path) is str and path.startswith(prefix) and path.endswith('.json')
    assert '\\' not in path and ':' not in path and all(p not in ('','.','..') for p in path.split('/'))
    verify(owned)
    if not owned:assert path==BASE+'/raw/envelope.json' and action=='normal';guard('OP_E1105_capture_managed_v1')
    assert action in ('normal','raise','missing','sleep')
    if action=='raise':raise RuntimeError('owned failure')
    if action=='missing':return None
    if action=='sleep':time.sleep(120)
    raw=local(path).read_bytes();assert len(raw)<=131072;e=strict(raw);bad=envelope(e)
    body=encode_A(e['return_value']) if role=='A' else encode_B(e['return_value'])
    view=render(body).decode('ascii')
    return dict(role=role,owned=owned,input=path,input_SHA256=sha(path),status='COMPLETE',
        value=dict(view=view,explicit_error=bad,full_value_SHA256=hashlib.sha256(body).hexdigest()),
        pid=os.getpid(),parent_pid=os.getppid(),runtime_gate=True)

def actors(root,path,owned):
    results=[]
    for role in ('A','B'):
        t=run(root,role,[sys.executable,'-I','-B','-X','utf8',str(R/'tools/E1105_worker.py'),role,path,str(int(owned)),'normal'])
        assert t['returncode']==0 and not t['timeout']
        v=strict(local(t['stdout']).read_bytes())
        assert set(v)=={'role','owned','input','input_SHA256','status','value','pid','parent_pid','runtime_gate'}
        assert v['role']==role and v['owned'] is owned and v['input']==path and v['input_SHA256']==sha(path)
        assert v['status']=='COMPLETE' and v['runtime_gate'] is True
        assert type(v['pid']) is int and v['pid']==t['pid'] and v['parent_pid']==t['parent_pid']==os.getpid()
        results.append(dict(record=v,terminal=t))
    assert encode_A(results[0]['record']['value'])==encode_A(results[1]['record']['value'])
    write(root+'/pair.json',dict(actors=results,complete_values_agree=True))
    return results[0]['record']['value']

def capture_root(kind):
    assert kind in ('owned','managed','console')
    verify(kind=='owned')
    if kind=='managed':guard('OP_E1105_authorize_v1')
    if kind=='console':guard('OP_E1105_actual_v1')
    return BASE+'/capture/'+kind

def part(kind,seq,total,length,h):
    root=capture_root(kind)
    assert type(seq) is int and type(total) is int and type(length) is int
    assert 0<=seq<total<=128 and 0<length<=131072
    assert type(h) is str and 0<len(h)<=4096 and len(h)%2==0 and all(c in '0123456789abcdef' for c in h)
    for i in range(seq):assert local(root+'/'+str(i)+'.json').is_file()
    if local(root).is_dir():assert all(p.stem.isdecimal() and int(p.stem)<seq for p in local(root).glob('*.json'))
    if seq:assert read(root+'/0.json')['total']==total
    v=dict(seq=seq,total=total,hex=h);write(root+'/'+str(seq)+'.json',v);return v

def finish(kind,length):
    root=capture_root(kind);total=read(root+'/0.json')['total']
    assert len(list(local(root).glob('*.json')))==total
    parts=[read(root+'/'+str(i)+'.json') for i in range(total)]
    raw=fragment_check(parts,length);assert raw==assembled(parts,length)
    with local(root+'/original_typed_return.json').open('xb') as h:h.write(raw)
    v=strict(raw)
    if kind=='managed':
        # Complete original retained BEFORE ending clock and envelope creation.
        intent=read(BASE+'/tool_intent.json');ended=now()
        e=dict(index=0,call_args=read(SPEC)['call'],started_utc=intent['utc'],finished_utc=ended,
               return_value=v,tool_raised=False)
        write(BASE+'/raw/envelope.json',e)
    else:
        path=BASE+('/qualification/display.bin' if kind=='owned' else '/run/display.bin')
        expected=local(path).read_bytes();exact_return(v,expected);whole_return(raw,expected)
    write(root+'/receipt.json',dict(utc=now(),status='COMPLETE_ORIGINAL_RETAINED',original_SHA256=sha(root+'/original_typed_return.json'),
           original_bytes=len(raw),fragments=total,complete_typed_value_preserved=True,
           original_before_ending_clock=True,wire_or_provider_bytes_not_attested=True))
    return v

def candidate_check(a,window):
    assert type(a) is dict and set(a)=={'primary','usable','candidate','association','reason','semantic_observers'}
    assert a['primary'] is None or type(a['primary']) is bool
    assert type(a['usable']) is bool and type(a['semantic_observers']) is int and a['semantic_observers']==1
    assert type(a['reason']) is str and 0<len(a['reason'])<=6000
    if a['candidate'] is None:
        assert a['association'] is None and a['primary'] is (False if a['usable'] else None)
    else:
        assert a['usable'] is True and a['primary'] is True
        from urllib.parse import urlsplit
        p=urlsplit(a['candidate']);assert p.scheme=='https' and p.netloc=='itscj.ipsj.or.jp'
        assert p.path not in ('','/','/iso-ir/','/iso-ir') and not p.query and not p.fragment
        assert a['candidate'] in window
        c=a['association'];assert set(c)=={'start','end','quote'} and type(c['start']) is int and type(c['end']) is int
        assert 0<=c['start']<c['end']<=len(window) and window[c['start']:c['end']]==c['quote']
        assert a['candidate'] in c['quote'] and ('Bliss' in c['quote'] or ('169' in c['quote'] and 'ISO' in c['quote']))
    return a['primary']
