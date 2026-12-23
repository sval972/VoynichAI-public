import os,subprocess,sys
from tools import E1074_io as io
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
    c=io.read(config);s=io.read(io.SPEC);source=c['source'];assert io.sha(source)==c['source_SHA256']and io.local(source).stat().st_size==c['source_bytes']
    if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
    else:io.verify();io.guard('OP_E1074_launch_gate_v1');assert config==io.BASE+'/analysis_config.json'and out==io.BASE+'/run'
    io.local(out).mkdir(exist_ok=False);actors=[];values=[]
    for role in ['A','B']:
        dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None;cmd=[s['BUNDLED'],'-B','-X','utf8',str(io.R/'tools/E1074_worker.py'),role,config,dest]+(['OWNED']if owned else[])
        with io.local(out+'/'+role+'_stdout.bin').open('xb')as stdout,io.local(out+'/'+role+'_stderr.bin').open('xb')as stderr:
            child=subprocess.Popen(cmd,cwd=io.R,env=io.env(),stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:code=child.wait(timeout=.1 if fault=='deadline'else s['actor_seconds'])
            except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
        terminal=out+'/'+role+'_terminal.json';io.write(terminal,dict(parent_pid=os.getpid(),child_pid=child.pid,command=cmd,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=s['private_result_cap'];actors.append(dict(role=role,result=dest,terminal=terminal,success=ok))
        if ok:
            value=io.read(dest);assert value['role']==role and value['pid']==child.pid and value['parent_pid']==os.getpid();values.append(value)
            if fault in ['ledger_missing','ledger_mutation','ledger_truncation']:
                p=io.local(value['ledger']['path']);assert p.is_relative_to(io.local(out))
                if fault=='ledger_missing':p.unlink()
                elif fault=='ledger_mutation':
                    with p.open('ab')as f:f.write(b'OWNED')
                else:
                    with p.open('r+b')as f:f.truncate(max(0,p.stat().st_size-2))
        if fault=='input_mutation':
            assert owned and io.local(source).is_relative_to(io.local(io.BASE+'/qualification'))
            with io.local(source).open('ab')as f:f.write(b'OWNED')
    P0='PASS_SCOPED_PROVENANCE';status='UNASSESSED';common=None;agreement=None;witnesses=None
    if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR'
    else:
        try:
            assert io.sha(source)==c['source_SHA256'];ledgers={}
            for value in values:
                d=value['ledger'];assert io.local(d['path']).is_relative_to(io.local(out))and io.local(d['path']).stat().st_size<=s['private_result_cap']and io.sha(d['path'])==d['SHA256'];ledger=io.read(d['path']);assert ledger['status']==value['status']and ledger['common']==value['common']and value['status']in ['COMPLETE','CONTRACT_REFUSAL']and(value['common']is None)==(value['status']=='CONTRACT_REFUSAL');ledgers[value['role']]=ledger
            agreement=values[0]['status']==values[1]['status']and values[0]['common']==values[1]['common']
            if agreement:
                common=values[0]['common'];status='TWO_ENGINE_SELECTED_TEXT_CONTRACT_PASS'if common is not None else'PDF_CONTRACT_REFUSAL'
                if common is not None:
                    assert common['selected_physical_pages']==list(range(1,min(common['page_count'],s['selected_page_cap'])+1));witnesses={role:ledgers[role]['private']for role in ['A','B']}
                    for role,w in witnesses.items():
                        assert [p['physical_PDF_page']for p in w['pages']]==common['selected_physical_pages']and w['unselected_pages_text_extracted']==0
                        for row in w['pages']:
                            text=row['text'];assert text is None or type(text)is str
                            if text is None:assert row['text_UTF8_bytes']is None and row['text_UTF8_SHA256']is None
                            else:
                                import hashlib
                                encoded=text.encode('utf8');assert len(encoded)==row['text_UTF8_bytes']<=s['page_text_UTF8_cap']and hashlib.sha256(encoded).hexdigest()==row['text_UTF8_SHA256']
            else:status='PDF_ENGINE_CONTRACT_DISAGREEMENT'
        except Exception:P0='NOT_READY_PROVENANCE';common=agreement=witnesses=None
    paths=[config]+[p.relative_to(io.R).as_posix()for p in io.local(out).rglob('*')if p.is_file()];bindings={p:io.sha(p)for p in paths};bindings[source]=c['source_SHA256']
    return dict(utc=io.now(),P0=P0,status=status,primary=None,container_and_page_contracts_identical=agreement,common=common,text_witnesses=witnesses,actors=actors,bindings=bindings,all_owned_children_ended=True,source_identity_after=io.sha(source)==c['source_SHA256'],text_witnesses_not_merged=True,full_physical_text_completeness='NOT_VERIFIED')
