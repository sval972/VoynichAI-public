import os,subprocess,json
from tools import E1088_io as io
from tools.E1010_process_tree_v2 import stop_tree
def validate(value,role,count):
    assert type(value)is dict and set(value)=={'page_count','physical_PDF_page','text','engine','engine_version','profile'}
    assert type(value['page_count'])is int and value['page_count']==count and type(value['physical_PDF_page'])is int and value['physical_PDF_page']==2 and value['engine']==('pypdf'if role=='A'else'MuPDF')and type(value['engine_version'])is str and type(value['profile'])is str
    assert io.valid_text(value['text']);return True
def run(config,out,owned=False):
    c=io.read(config);s=io.read(io.SPEC);count=c['owned_page_count']if owned else s['expected_page_count'];assert io.sha(c['source'])==c['source_SHA256']and io.local(c['source']).stat().st_size==c['source_bytes']
    if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'));io.verify(io.OWNED_MANIFEST)
    else:io.verify();assert config==io.BASE+'/analysis_config.json'and out==io.BASE+'/run';io.guard('OP_E1088_launch_gate_v1')
    io.local(out).mkdir(exist_ok=False);actors=[];values=[]
    for role in ['A','B']:
        dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None;cmd=[s['BUNDLED'],'-B','-X','utf8',str(io.R/'tools/E1088_worker.py'),role,config,dest]+(['OWNED']if owned else[])
        with io.local(out+'/'+role+'_stdout.bin').open('xb')as stdout,io.local(out+'/'+role+'_stderr.bin').open('xb')as stderr:
            child=subprocess.Popen(cmd,cwd=io.R,env=io.env(),stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:code=child.wait(timeout=.1 if fault=='deadline'else s['actor_seconds'])
            except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
        term=out+'/'+role+'_terminal.json';io.write(term,dict(parent_pid=os.getpid(),child_pid=child.pid,command=cmd,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=s['private_result_cap'];actors.append(dict(role=role,result=dest,terminal=term,success=ok))
        if ok:
            v=io.read(dest);assert v['pid']==child.pid and v['parent_pid']==os.getpid()and v['role']==role;values.append(v)
            if fault in ['ledger_missing','ledger_mutation','ledger_truncation']:
                p=io.local(v['ledger']['path']);assert p.is_relative_to(io.local(out))
                if fault=='ledger_missing':p.unlink()
                elif fault=='ledger_mutation':
                    with p.open('ab')as f:f.write(b'OWNED')
                else:
                    with p.open('r+b')as f:f.truncate(max(0,p.stat().st_size-2))
        if fault=='input_mutation':
            assert owned and io.local(c['source']).is_relative_to(io.local(io.BASE+'/qualification'))
            with io.local(c['source']).open('ab')as f:f.write(b'OWNED')
    a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',status='TEXT_CONTRACT_REFUSAL',usable=False,page_count=None,witnesses=None,actors=actors,all_owned_children_ended=True,source_identity_after=io.sha(c['source'])==c['source_SHA256'])
    if len(values)!=2:a['P0']='PARTIAL_REQUIRED_ACTOR'
    else:
        try:
            assert a['source_identity_after'];projections=[]
            for v in values:
                link=v['ledger'];p=io.local(link['path']);assert p.is_relative_to(io.local(out))and p.stat().st_size<=s['private_result_cap']and io.sha(link['path'])==link['SHA256'];ledger=io.read(link['path']);assert ledger['status']==v['status']and json.dumps(ledger['projection'],sort_keys=True,allow_nan=False)==json.dumps(v['projection'],sort_keys=True,allow_nan=False)and v['source_SHA256']==c['source_SHA256']and v['status']in ['COMPLETE','CONTRACT_REFUSAL','RUNTIME_GATE_REFUSAL']and (v['projection']is None)==(v['status']!='COMPLETE')
                assert type(v['runtime_gate_pass'])is type(ledger['runtime_gate_pass'])is bool and type(v['reader_callback_entries'])is type(ledger['reader_callback_entries'])is int and v['runtime_gate_pass']is ledger['runtime_gate_pass']and v['reader_callback_entries']==ledger['reader_callback_entries']==(1 if v['runtime_gate_pass']else 0)and v['runtime_gate_pass']is (v['status']!='RUNTIME_GATE_REFUSAL')
                if v['projection']is not None:assert validate(v['projection'],v['role'],count);projections.append(dict(reader=v['role'],**v['projection']))
            if len(projections)==2:a.update(status='TWO_COMPLETE_SECOND_PAGE_TEXT_WITNESSES',usable=True,page_count=count,witnesses=projections)
            elif len(projections)==1:a['status']='SECOND_PAGE_EXTRACTION_DISAGREEMENT'
        except Exception:a.update(P0='NOT_READY_PROVENANCE',witnesses=None,usable=False,page_count=None)
    if io.render(a) is None:a.update(status='WHOLE_WINDOW_CAP_REFUSAL',usable=False,witnesses=None,page_count=None)
    paths=[config]+[p.relative_to(io.R).as_posix()for p in io.local(out).rglob('*')if p.is_file()];a['bindings']={p:io.sha(p)for p in paths};a['bindings'][c['source']]=c['source_SHA256'];return a
