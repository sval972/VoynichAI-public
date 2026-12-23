"""New authorized page3 route; old E1103 apparatus and E1092 private outputs never activated."""
from pathlib import Path
import sys,os,time,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
from tools.E1103_pipeline import strict,ascii_json,fingerprint,load_reader,fragment_check,exact_return
from tools import E1103_independent as second
BASE='results/E1104/v1'
SPEC='data/metadata/E1104_input_spec.json'
INDEX='data/metadata/E1104_context_index_v1.json'
FREEZE='data/metadata/E1104_code_freeze.json'
OWNED={'canonical':'output/pdf/E1103_owned_v1/canonical.pdf',
       'blank':'output/pdf/E1103_owned_v1/blank.pdf',
       'encrypted':'output/pdf/E1103_owned_v1/encrypted.pdf',
       'corrupt':'results/E1103/v1/owned/corrupt.bin'}
ROLES=('pypdf','mupdf')

def guard(tag):
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json')
    assert type(g['worker_returncode']) is int and g['worker_returncode']==0
    assert g['stop_reason'] is None and g['storage_events']==[]
    return g

def verify_map(mapping):
    assert type(mapping) is dict and mapping
    for p,h in mapping.items():assert sha(p)==h
    return True

def freeze_check():
    f=read(FREEZE);verify_map(f['bindings']);guard('OP_E1104_freeze_v1')
    return f

def authorized():
    spec=read(SPEC);auth=spec['authorization']
    assert sha(auth)==spec['authorization_SHA256']
    a=read(auth)
    assert a['authority']=='DIRECT_HUMAN_MESSAGE_IN_CURRENT_CHAT'
    assert a['source_exception_received'] is True and a['physical_pages']==[3]
    assert a['source']==spec['source'] and a['source_SHA256']==spec['source_SHA256']
    assert a['new_source_reader_processes']==2 and a['whole_paired_windows']==1
    assert a['old_E1092_replay_or_backfill'] is False and a['E1103_source_activation'] is False
    return spec

def lexical(req):
    # No document Path construction/resolve/stat/hash/open or reader import.
    if type(req) is not dict or set(req)!={'mode','role','input','action','capsule'}:raise ValueError('request schema')
    if req['role'] not in ROLES or type(req['role']) is not str:raise ValueError('role')
    if type(req['input']) is not str or type(req['capsule']) is not str:raise ValueError('paths')
    if req['mode']=='OWNED_SIMULATION':
        if req['input'] not in OWNED.values():raise ValueError('exact owned input')
        if req['action'] not in ('normal','raise','missing','sleep'):raise ValueError('action')
    elif req['mode']=='REAL_SOURCE':
        if req['input']!='data/raw/external_documentation/E1085/retained_entity.bin' or req['action']!='normal':
            raise ValueError('exact authorized source/action')
    else:raise ValueError('mode')
    return True

def source_permit(req,request_path):
    spec=authorized()
    assert req['mode']=='REAL_SOURCE' and req['input']==spec['source']
    assert request_path==BASE+'/actual/'+req['role']+'/request.json'
    assert request_path in spec['actual_requests']
    freeze_check()
    p=read(BASE+'/launch_permit.json');g=guard('OP_E1104_launch_v1')
    assert p['creator_pid']==g['worker_pid']
    assert p['freeze_SHA256']==sha(FREEZE) and p['authorization_SHA256']==spec['authorization_SHA256']
    assert p['source_reader_budget']==2 and p['whole_window_budget']==1
    return spec

def runtime_gate(req):
    entry=read(INDEX)['readers'][req['role']]
    assert req['capsule']==entry['path'] and sha(entry['path'])==entry['sha256']
    c=read(entry['path'])
    assert c['role']==req['role'] and c['executable'].casefold()==sys.executable.replace('\\','/').casefold()
    assert c['version']==sys.version
    for p,h in c['files'].items():assert fingerprint(p)==h
    mod=load_reader(req['role'])
    assert mod.__file__.replace('\\','/')==c['reader_module_origin']
    return mod,c

def witness(req,request_path):
    counters=dict(authorization_complete=False,context_complete=False,document_callbacks=0,text_callbacks=0)
    record=dict(role=req.get('role'),mode=req.get('mode'),input=req.get('input'),status='REFUSED',text=None,
                pid=os.getpid(),parent_pid=os.getppid(),counters=counters)
    try:
        lexical(req)
        spec=source_permit(req,request_path) if req['mode']=='REAL_SOURCE' else read(SPEC)
        counters['authorization_complete']=True
        mod,c=runtime_gate(req);counters['context_complete']=True
        path=req['input']
        if req['mode']=='REAL_SOURCE':expected=spec['source_SHA256'];pages=29
        else:expected=read('data/metadata/E1103_owned_fixture_manifest_v1.json')['inputs'][path];pages=3
        # Source identity I/O is permitted only after BOTH source-permit and runtime gates.
        before=sha(path);assert before==expected
        if req['mode']=='REAL_SOURCE':assert local(path).stat().st_size==spec['source_bytes']
        if req['action']=='raise':raise RuntimeError('owned failure before document')
        if req['action']=='missing':return None
        if req['action']=='sleep':time.sleep(120)
        counters['document_callbacks']+=1
        if req['role']=='pypdf':
            with local(path).open('rb') as handle:
                doc=mod.PdfReader(handle,strict=True)
                assert not doc.is_encrypted and len(doc.pages)==pages
                counters['text_callbacks']+=1;text=doc.pages[2].extract_text()
        else:
            with mod.open(local(path)) as doc:
                assert not doc.needs_pass and not doc.is_encrypted and not doc.is_repaired and doc.page_count==pages
                counters['text_callbacks']+=1;text=doc[2].get_text('text',sort=False)
        assert type(text) is str and len(text.encode('utf8'))<=spec['private_witness_cap']
        assert sha(path)==before
        for p,h in c['files'].items():assert fingerprint(p)==h
        record.update(status='COMPLETE',text=text,input_SHA256=before,page_count=pages,physical_page=3,
              request_path=request_path,request_SHA256=sha(request_path),context_SHA256=sha(req['capsule']),
              input_preserved=True,context_preserved=True)
        if len(ascii_json(record))>spec['private_witness_cap']:raise ValueError('whole private record cap')
    except Exception as exc:
        record.update(status='REFUSED',text=None,error_type=type(exc).__name__)
    return record

def payload(left,right,mode):
    assert mode in ('OWNED_SIMULATION','REAL_SOURCE')
    assert type(left) is str and type(right) is str
    assert all(len(t.encode('utf8'))<=1048576 for t in (left,right))
    raw=ascii_json(dict(experiment='E1104',mode=mode,physical_page=3,witnesses={'pypdf':left,'mupdf':right}))
    if len(raw)>16384:raise ValueError('whole payload overflow')
    return raw

def display(raw):
    assert type(raw) is bytes and len(raw)<=16384 and ascii_json(strict(raw))==raw
    result=b'E1104 WHOLE PAIRED PAGE3 WINDOW\n'+raw+b'\nEND E1104 WHOLE PAIRED PAGE3 WINDOW\n'
    assert len(result)<=17408
    return result

def validate_pair(actors,mode,name=None):
    assert len(actors)==2;strings=[]
    spec=read(SPEC);m=read('data/metadata/E1103_owned_fixture_manifest_v1.json')
    expected_path=OWNED[name] if mode=='OWNED_SIMULATION' else spec['source']
    expected_hash=m['inputs'][expected_path] if mode=='OWNED_SIMULATION' else spec['source_SHA256']
    for role,a in zip(ROLES,actors):
        r=a['record'];t=a['terminal']
        assert type(r) is dict and set(r)=={'role','mode','input','status','text','pid','parent_pid','counters',
            'input_SHA256','page_count','physical_page','request_path','request_SHA256','context_SHA256','input_preserved','context_preserved'}
        assert r['role']==role and r['mode']==mode and r['input']==expected_path and r['status']=='COMPLETE'
        assert t['returncode']==0 and t['timeout'] is False and t['child_ended'] is True
        assert type(r['pid']) is int and r['pid']==t['pid'] and type(r['parent_pid']) is int and r['parent_pid']==t['parent_pid']
        assert r['counters']==dict(authorization_complete=True,context_complete=True,document_callbacks=1,text_callbacks=1)
        assert r['counters']['authorization_complete'] is True and r['counters']['context_complete'] is True
        assert type(r['counters']['document_callbacks']) is int and type(r['counters']['text_callbacks']) is int
        assert type(r['physical_page']) is int and r['physical_page']==3
        assert type(r['page_count']) is int and r['page_count']==(3 if mode=='OWNED_SIMULATION' else 29)
        assert r['input_SHA256']==expected_hash and r['input_preserved'] is True and r['context_preserved'] is True
        assert r['request_path']==a['request_path'] and r['request_SHA256']==sha(a['request_path'])
        assert r['context_SHA256']==read(INDEX)['readers'][role]['sha256']
        assert sha(t['stdout'])==t['stdout_SHA256'] and strict(local(t['stdout']).read_bytes())==r
        assert sha(t['stderr'])==t['stderr_SHA256']
        if mode=='OWNED_SIMULATION':assert r['text']==m['complete_expected_texts'][name+'_'+role]
        assert type(r['text']) is str
        strings.append(r['text'])
    return payload(*strings,mode)
