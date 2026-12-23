"""Finite new documentary scope lifecycle; pure JSON actors, no native/PDF/network Python API."""
from tools.E1105_core import *
import subprocess,copy,importlib

def code_paths():
    p={x.relative_to(R).as_posix() for x in (R/'tools').glob('*E1105*') if x.is_file()}
    p.update(['tools/E896_common.py','tools/E1103_pipeline.py','tools/E1103_independent.py',
       'tools/E1103_operations.py','tools/E1010_process_tree_v2.py','tools/E1094_selector_B.py',SPEC,PROFILE,
       'data/metadata/E1105_preregistration.json','experiments/E1105_ISO_IR169_REGISTRY_LOCATOR_PROTOCOL.md',
       '.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'])
    return p

def prepare():
    guard('OP_E1105_registration_v1')
    inherited=read('data/metadata/E1104_context_controller_v1.json')['files'];files=dict(inherited);origins={}
    for p,h in inherited.items():assert fingerprint(p)==h
    for name in ('json','hashlib','subprocess','os','pathlib','time','base64','struct','zlib','codecs','encodings.utf_8','urllib.parse','copy','unittest.mock'):
        importlib.import_module(name)
    for name,module in sorted(sys.modules.items()):
        origin=getattr(module,'__file__',None)
        if origin:
            p=Path(origin).resolve()
            assert p.is_relative_to(Path(sys.executable).parent) or p.is_relative_to(R/'tools')
            if p.suffix.lower() in ('.py','.pyd','.dll') and p.is_file():files[p.as_posix()]=fingerprint(p);origins[name]=p.as_posix()
    write(PROFILE,dict(utc=now(),interpreter=sys.executable.replace('\\','/'),version=sys.version,
          files=files,record_count=len(files),module_origins=origins,
          coverage='FINITE_LOCAL_JSON_NOT_ALL_TRANSITIVE_OS_CONFIG_HOST_BACKEND'))
    write('data/metadata/E1105_owned_manifest_v1.json',dict(utc=now(),bindings={p:sha(p) for p in sorted(code_paths())},actual_calls=0))
    print('E1105 fresh finite local JSON context/owned manifest prepared; source calls0.')

def qualify():
    guard('OP_E1105_runtime_v1');verify(True)
    root=BASE+'/qualification';local(root).mkdir(parents=True,exist_ok=False);checks=[]
    def ok(name):checks.append(name)
    def no(fn):
        try:fn()
        except (AssertionError,ValueError,TypeError,KeyError,UnicodeError):return True
        raise AssertionError('expected refusal')
    values=[None,True,False,0,-1,1.25,'','LF\nCRLF\r\nTAB\tQUOTE\"SLASH\\','e\u0301\U0001f642\ue000',
            [],{},[None,True,3,{'x':'\u2028'}],{'z':1,'a':[{'q':'Bliss'}]}, {'isError':True,'message':'OWNED unavailable'}]
    for i,v in enumerate(values):
        a=encode_A(v);b=encode_B(v);assert a==b and strict(a)==v
        e=dict(index=0,call_args=read(SPEC)['call'],started_utc=now(),finished_utc=now(),return_value=v,tool_raised=False)
        path=root+'/case_'+str(i)+'.json';write(path,e)
        result=actors(root+'/case_'+str(i),path,True)
        assert result['view']==render(a).decode('ascii');ok('whole_value_'+str(i))
    for v in (float('nan'),float('inf'),{1:'bad'},('tuple',),'\ud800'):
        no(lambda x=v:encode_A(x));no(lambda x=v:encode_B(x));ok('unsupported_typed_value')
    for raw in (b'{"a":1,"a":2}',b'NaN',b'Infinity',b'{broken'):
        no(lambda x=raw:strict(x));ok('strict_json_refusal')
    raw=encode_A('x'*16382);assert len(raw)==16384;framed=render(raw)
    no(lambda:render(encode_A('x'*16383)));ok('exact_bound_plus_one')
    with local(root+'/display.bin').open('xb') as h:h.write(framed)
    test=ascii_json(dict(exit_code=0,output=framed.decode('ascii'),wall_time_seconds=0.1))
    for step in (1,31,2048):
        parts=[dict(seq=i,total=0,hex=test[k:k+step].hex()) for i,k in enumerate(range(0,len(test),step))]
        for p in parts:p['total']=len(parts)
        assert fragment_check(parts,len(test))==assembled(parts,len(test))==test
        for bad in (parts[:-1],parts+parts[-1:],list(reversed(parts))):
            no(lambda p=bad:fragment_check(p,len(test)));no(lambda p=bad:assembled(p,len(test)))
        bad=copy.deepcopy(parts);bad[0]['hex']='ff'+bad[0]['hex'][2:]
        no(lambda:whole_return(fragment_check(bad,len(test)),framed));ok('fragment_matrix_'+str(step))
    exact_return(strict(test),framed);whole_return(test,framed)
    for field,value in [('exit_code',True),('session_id',9),('output',framed.decode('ascii')+'x')]:
        v=strict(test);v[field]=value
        no(lambda:exact_return(v,framed));no(lambda:whole_return(ascii_json(v),framed));ok('whole_return_'+field)
    path=root+'/case_0.json'
    for role in ('A','B'):
        for action in ('raise','missing','sleep'):
            t=run(root,'fault_'+role+'_'+action,[sys.executable,'-I','-B','-X','utf8',str(R/'tools/E1105_worker.py'),role,path,'1',action],timeout=0.25 if action=='sleep' else 60)
            if action=='raise':assert t['returncode']!=0
            elif action=='missing':assert t['returncode']==0 and local(t['stdout']).read_bytes()==b''
            else:assert t['timeout']
            assert t['child_ended'];ok('actor_'+role+'_'+action)
        t=run(root,'wrong_runtime_'+role,[read('data/metadata/E1104_input_spec.json')['bundled'],'-I','-B','-X','utf8',str(R/'tools/E1105_worker.py'),role,path,'1','normal'])
        assert t['returncode']!=0 and local(t['stdout']).read_bytes()==b'';ok('wrong_runtime_'+role)
    cap=read(PROFILE)
    for mutation in ('drop','change'):
        c=copy.deepcopy(cap);p=next(iter(c['files']))
        if mutation=='drop':c['files'].pop(p)
        else:c['files'][p]='0'*64
        no(lambda:runtime(c));ok('runtime_'+mutation)
    no(lambda:actor_value('A','results/E1092/private_CANARY.json',True));ok('path_refusal')
    window='Bliss ISO-IR169 registration https://itscj.ipsj.or.jp/iso-ir/owned169.pdf'
    a=dict(primary=True,usable=True,candidate='https://itscj.ipsj.or.jp/iso-ir/owned169.pdf',
       association=dict(start=0,end=len(window),quote=window),reason='OWNED constructed candidate.',semantic_observers=1)
    assert candidate_check(a,window) is True
    for candidate in ('https://example.com/iso-ir/owned169.pdf','https://itscj.ipsj.or.jp/',
                      'https://itscj.ipsj.or.jp/iso-ir/','https://itscj.ipsj.or.jp/iso-ir/owned169.pdf?q=169'):
        x=copy.deepcopy(a);x['candidate']=candidate;no(lambda:candidate_check(x,window));ok('candidate_domain_root_query')
    for field,value in [('primary',1),('semantic_observers',2),('association',dict(start=1,end=len(window),quote=window))]:
        x=copy.deepcopy(a);x[field]=value;no(lambda:candidate_check(x,window));ok('candidate_type_anchor')
    for usable,answer in ((True,False),(False,None)):
        x=dict(primary=answer,usable=usable,candidate=None,association=None,reason='OWNED no candidate/error.',semantic_observers=1)
        assert candidate_check(x,'no result') is answer;ok('no_candidate_or_unavailable')
    # Same capture wrapper on invented parts: prefix order, duplicate and changed total.
    part('owned',0,2,len(test),test[:100].hex())
    no(lambda:part('owned',0,2,len(test),test[:100].hex()))
    no(lambda:part('owned',1,3,len(test),test[100:200].hex()))
    # This fault-test namespace is preserved; use a distinct kind for the real owned route.
    # Rename only this NEW owned test directory before real qualification emission.
    src=local(BASE+'/capture/owned');dest=local(root+'/capture_entry_fault_fixture')
    assert src.is_relative_to(R) and dest.is_relative_to(R) and not dest.exists()
    src.rename(dest)
    write('data/metadata/E1105_qualification_v1.json',dict(utc=now(),status='PASS_OWNED_CORE_AND_PROCESS',
          checks=checks,check_count=len(checks),actual_calls=0,all_owned_children_ended=True,
          no_external_semantic_verification=True))
    print('E1105 owned qualification PASS;',len(checks),'checks; source calls0.')

def freeze():
    guard('OP_E1105_qualification_v1');verify(True)
    assert read(BASE+'/capture/owned/receipt.json')['status']=='COMPLETE_ORIGINAL_RETAINED'
    assert read(BASE+'/capture/owned/display_terminal.json')['complete_exact_output_received'] is True
    paths=code_paths();paths.add('data/metadata/E1105_owned_manifest_v1.json')
    paths.add('data/metadata/E1105_qualification_v1.json')
    paths.update(p.relative_to(R).as_posix() for p in local(BASE+'/qualification').rglob('*') if p.is_file())
    paths.update(p.relative_to(R).as_posix() for p in local(BASE+'/capture/owned').rglob('*') if p.is_file())
    runtime_files=[dict(path=p,sha256=h) for p,h in read(PROFILE)['files'].items()]
    write(FREEZE,dict(utc=now(),bindings={p:sha(p) for p in sorted(paths)},runtime_files=runtime_files,source_calls=0))
    print('E1105 qualified owned route frozen before source query.')

def launch():
    verify();rev=subprocess.run(['git','rev-parse','HEAD'],cwd=R,capture_output=True,check=True).stdout.decode().strip()
    for p,h in read(FREEZE)['bindings'].items():
        b=subprocess.run(['git','show',rev+':'+p],cwd=R,capture_output=True)
        assert b.returncode==0 and hashlib.sha256(b.stdout).hexdigest()==h
    write(BASE+'/launch_permit.json',dict(utc=now(),creator_pid=os.getpid(),release_commit=rev,freeze_SHA256=sha(FREEZE)))
    print('E1105 local release verified; no managed call yet.')

def authorize():
    verify();g=guard('OP_E1105_launch_v1');p=read(BASE+'/launch_permit.json')
    assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
    local(BASE+'/raw').mkdir(parents=True,exist_ok=False)
    write(BASE+'/tool_intent.json',dict(utc=now(),creator_pid=os.getpid(),call=read(SPEC)['call'],
          sole_call=True,controller='tools/E1105_tool_controller_v1.js',controller_SHA256=sha('tools/E1105_tool_controller_v1.js')))
    print('E1105 sole fixed managed-call intent issued.')

def capture_managed():
    verify();guard('OP_E1105_authorize_v1')
    r=read(BASE+'/capture/managed/receipt.json');assert r['status']=='COMPLETE_ORIGINAL_RETAINED'
    p=BASE+'/capture/managed/original_typed_return.json';assert sha(p)==r['original_SHA256']
    e=read(BASE+'/raw/envelope.json');assert encode_A(e['return_value'])==encode_A(read(p))
    envelope(e);print('E1105 complete original/envelope linkage verified; no manual source view.')

def actual():
    verify();guard('OP_E1105_capture_managed_v1')
    root=BASE+'/run';local(root).mkdir(parents=True,exist_ok=False)
    v=actors(root,BASE+'/raw/envelope.json',False)
    assert type(v['explicit_error']) is bool and v['view'] is not None
    with local(root+'/display.bin').open('xb') as h:h.write(v['view'].encode('ascii'))
    write(root+'/preparation.json',dict(utc=now(),creator_pid=os.getpid(),all_children_ended=True,
         source_window_bytes=len(v['view'].encode('ascii')),whole_values_agree=True))
    print('E1105 two complete actual encoders agree; source window prepared, not displayed.')

def dispatch(phase):
    return globals()[phase]()
