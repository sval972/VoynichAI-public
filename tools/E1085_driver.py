import os,sys,subprocess,math
from tools import E1085_io as io
from tools.E1010_process_tree_v2 import stop_tree
def inventory(private,common,role,s):
    assert type(common)is dict and set(common)=={'format','page_count','encrypted'}and common['format']=='PDF'and common['encrypted']is False and type(common['page_count'])is int and 1<=common['page_count']<=s['page_count_cap']
    assert type(private)is dict and private['engine']==('pypdf'if role=='A'else'MuPDF')and private['text_or_metadata_strings_extracted']==0 and type(private['text_or_metadata_strings_extracted'])is int and private['image_render_or_attachment_APIs_called']is False
    rows=private['pages'];assert type(rows)is list and [v['physical_PDF_page']for v in rows]==list(range(1,common['page_count']+1))
    for row in rows:
        assert type(row['physical_PDF_page'])is int;box=row['media_box_as_returned'];assert type(box)is list and len(box)==4 and all(type(x)in [int,float]and math.isfinite(x)and abs(x)<=s['coordinate_abs_cap']for x in box)and box[0]<box[2]and box[1]<box[3]
        rotation=row['rotation_as_returned']
        if role=='A':
            assert type(row['rotation_present_in_parsed_page'])is bool and (rotation is None)==(row['rotation_present_in_parsed_page']is False)
        else:assert row['rotation_presence']=='NOT_VERIFIED_HIGH_LEVEL_EFFECTIVE_VALUE'and rotation is not None
        if rotation is not None:assert type(rotation)in [int,float]and math.isfinite(rotation)and -3600<=rotation<=3600 and rotation%90==0
    return True
def run(config,out,owned=False):
    c=io.read(config);s=io.read(io.SPEC);source=c['source'];assert io.sha(source)==c['source_SHA256']and io.local(source).stat().st_size==c['source_bytes']<=s['body_cap']
    if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
    else:io.verify_stage('decoder');io.guard('OP_E1085_launch_gate_v1');assert config==io.BASE+'/analysis_config.json'and out==io.BASE+'/run'
    io.local(out).mkdir(exist_ok=False);actors=[];values=[]
    for role in ['A','B']:
        dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None;cmd=[s['BUNDLED'],'-B','-X','utf8',str(io.R/'tools/E1085_worker.py'),role,config,dest]+(['OWNED']if owned else[])
        with io.local(out+'/'+role+'_stdout.bin').open('xb')as stdout,io.local(out+'/'+role+'_stderr.bin').open('xb')as stderr:
            child=subprocess.Popen(cmd,cwd=io.R,env=io.env(),stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:code=child.wait(timeout=.1 if fault=='deadline'else s['actor_seconds'])
            except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
        term=out+'/'+role+'_terminal.json';io.write(term,dict(parent_pid=os.getpid(),child_pid=child.pid,command=cmd,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=s['private_result_cap'];actors.append(dict(role=role,result=dest,terminal=term,success=ok))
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
    P0='PASS_SCOPED_PROVENANCE';state='UNASSESSED';common=None;agreement=None;counts=None
    if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR'
    else:
        try:
            assert io.sha(source)==c['source_SHA256'];ledgers={}
            for value in values:
                link=value['ledger'];p=io.local(link['path']);assert p.is_relative_to(io.local(out))and p.stat().st_size<=s['private_result_cap']and io.sha(link['path'])==link['SHA256'];ledger=io.read(link['path']);assert ledger['status']==value['status']and ledger['common']==value['common']and value['status']in ['COMPLETE','CONTRACT_REFUSAL']and (value['common']is None)==(value['status']=='CONTRACT_REFUSAL')
                if ledger['common']is not None:assert inventory(ledger['private'],ledger['common'],value['role'],s)
                ledgers[value['role']]=ledger
            agreement=values[0]['status']==values[1]['status']and values[0]['common']==values[1]['common']
            if agreement:
                common=values[0]['common'];state='TWO_ENGINE_CONTAINER_METADATA_PASS'if common is not None else'PDF_CONTAINER_CONTRACT_REFUSAL'
                if common is not None:counts={role:len(ledgers[role]['private']['pages'])for role in ['A','B']}
            else:state='PDF_CONTAINER_CONTRACT_DISAGREEMENT'
        except Exception:P0='NOT_READY_PROVENANCE';common=agreement=counts=None
    paths=[config]+[p.relative_to(io.R).as_posix()for p in io.local(out).rglob('*')if p.is_file()];bindings={p:io.sha(p)for p in paths};bindings[source]=c['source_SHA256']
    return dict(utc=io.now(),P0=P0,status=state,primary=True if common is not None else None,common=common,complete_common_contracts_identical=agreement,page_inventory_counts=counts,actors=actors,bindings=bindings,all_owned_children_ended=True,source_identity_after=io.sha(source)==c['source_SHA256'],document_text_extractions=0,document_image_views=0,geometry_cross_engine_equality_claimed=False)
