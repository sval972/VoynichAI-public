import os,subprocess,shutil,re
from tools import E1091_io as io
from tools.E1091_contract import typed,validate
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
    c=io.read(config);assert io.validate_config(c,owned);s=io.read(io.SPEC);manifest=c['owned_manifest']if owned else io.FREEZE;assert io.verify(manifest)
    assert type(c['source_bytes'])is type(c['expected_page_count'])is int and c['source_bytes']>0 and 2<=c['expected_page_count']<=10000 and type(c['source_SHA256'])is str and re.fullmatch('[0-9a-f]{64}',c['source_SHA256'])and io.local(c['source']).stat().st_size==c['source_bytes']and io.sha(c['source'])==c['source_SHA256']
    if owned:io.owned(config);io.owned(out);io.owned(c['source'])
    else:assert config==io.BASE+'/source_config.json'and out==io.BASE+'/source_run'and all(c[k]==s[k]for k in ['source','source_bytes','source_SHA256','expected_page_count']);io.guard('OP_E1091_launch_gate_v1')
    io.local(out).mkdir(parents=True,exist_ok=False);actors=[];values=[]
    for role in ['A','B']:
        dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;command=[s['BUNDLED'],'-B','-X','utf8',str(io.R/'tools/E1091_worker.py'),role,config,dest]+(['OWNED']if owned else[]);timed=False;cleanup=None
        with io.local(out+'/'+role+'_stdout.bin').open('xb')as stdout,io.local(out+'/'+role+'_stderr.bin').open('xb')as stderr:
            p=subprocess.Popen(command,cwd=io.R,env=io.env(),stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:code=p.wait(timeout=.1 if fault=='deadline'else s['actor_seconds'])
            except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(p,io.local(out+'/'+role+'_cleanup'));code=p.wait(timeout=2)
        terminal=out+'/'+role+'_terminal.json';io.write(terminal,dict(command=command,parent_pid=os.getpid(),child_pid=p.pid,returncode=code,child_ended=p.poll()is not None,timeout=timed,cleanup=cleanup));success=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=s['private_result_cap'];actors.append(dict(role=role,result=dest,terminal=terminal,success=success))
        if success:
            v=io.read(dest);assert v['role']==role and type(v['pid'])is type(v['parent_pid'])is int and v['pid']==p.pid and v['parent_pid']==os.getpid();values.append(v)
            if fault in ['ledger_missing','ledger_mutation','ledger_truncation']:
                ledger=io.local(v['ledger']['path']);assert ledger.is_relative_to(io.local(out));shutil.copyfile(ledger,ledger.with_suffix('.original_for_fault.bin'))
                if fault=='ledger_missing':ledger.unlink()
                elif fault=='ledger_mutation':
                    with ledger.open('ab')as f:f.write(b'OWNED')
                else:
                    with ledger.open('r+b')as f:f.truncate(max(0,ledger.stat().st_size-2))
        if fault=='input_mutation':
            assert owned;io.owned(c['source'])
            with io.local(c['source']).open('ab')as f:f.write(b'OWNED')
    audit=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',status='GRAPH_CONTRACT_NOT_READY',primary=None,projection=None,complete_contracts_identical=None,actors=actors,all_owned_children_ended=all(io.read(v['terminal'])['child_ended']is True for v in actors),source_identity_after=io.sha(c['source'])==c['source_SHA256'])
    if len(values)!=2:audit['P0']='PARTIAL_REQUIRED_ACTOR'
    else:
        try:
            assert audit['source_identity_after'];ledgers=[]
            for v in values:
                link=v['ledger'];path=io.local(link['path']);assert path.is_relative_to(io.local(out))and path.stat().st_size<=s['private_result_cap']and io.sha(link['path'])==link['SHA256'];ledger=io.read(link['path']);assert v['source_SHA256']==c['source_SHA256']and ledger['status']==v['status']and typed(ledger['projection'])==typed(v['projection'])and v['status']in ['COMPLETE','CONTRACT_REFUSAL','RUNTIME_GATE_REFUSAL']and (v['projection']is None)==(v['status']!='COMPLETE')and type(v['runtime_gate_pass'])is type(ledger['runtime_gate_pass'])is bool and type(v['graph_callback_entries'])is type(ledger['graph_callback_entries'])is int and v['runtime_gate_pass']is ledger['runtime_gate_pass']and v['graph_callback_entries']==ledger['graph_callback_entries']==(1 if v['runtime_gate_pass']else 0)
                if v['status']=='COMPLETE':assert validate(dict(common=v['projection'],private=ledger['private']),v['role'],c['expected_page_count'],s)
                ledgers.append(ledger)
            same=values[0]['status']==values[1]['status']and typed(values[0]['projection'])==typed(values[1]['projection']);audit['complete_contracts_identical']=same
            if same and values[0]['projection']is not None:
                projection=values[0]['projection'];ready=projection['graph_profile_supported']is True and projection['all_declared_fonts_supported']is True;audit.update(status='TWO_COMPLETE_SUPPORTED_GRAPH_CONTRACTS_AGREE'if ready else'TWO_COMPLETE_GRAPH_PROFILE_OR_FONT_REFUSALS',primary=True if ready else None,projection=projection)
            elif not same:audit['status']='COMPLETE_GRAPH_CONTRACT_DISAGREEMENT'
        except Exception:audit.update(P0='NOT_READY_PROVENANCE',status='WHOLE_LEDGER_LINK_OR_CONTRACT_REFUSAL',primary=None,projection=None,complete_contracts_identical=None)
    paths=[config]+[p.relative_to(io.R).as_posix()for p in io.local(out).rglob('*')if p.is_file()];audit['bindings']={p:io.sha(p)for p in paths};audit['bindings'][c['source']]=c['source_SHA256'];return audit
