import os,subprocess,json,math
from tools import E1089_io as io
from tools.E1010_process_tree_v2 import stop_tree
def typed(v):return json.dumps(v,sort_keys=True,ensure_ascii=True,separators=(',',':'),allow_nan=False)
def font_inventory(private,common,role,count,s):
    assert type(common)is dict and set(common)=={'format','page_count','physical_PDF_page','all_page2_fonts_supported','source_viewport_supported'}and common['format']=='PDF'and type(common['page_count'])is int and common['page_count']==count and type(common['physical_PDF_page'])is int and common['physical_PDF_page']==2 and type(common['all_page2_fonts_supported'])is bool and common['source_viewport_supported']is True
    assert type(private)is dict and private['engine']==('pypdf'if role=='A'else'MuPDF')and private['embedding_is_metadata_declaration_only']is True and type(private['document_text_API_calls'])is int and private['document_text_API_calls']==0
    n=private['font_count'];rows=private['fonts'];assert type(n)is int and 0<=n<=s['font_cap']and type(rows)is list and len(rows)==n and all(type(v['index'])is int for v in rows)and [v['index']for v in rows]==list(range(1,n+1))
    valid=['EMBEDDED_TYPE3_CHARPROCS_DECLARED','EMBEDDED_FONT_PROGRAM_DECLARED','STANDARD_FONT_SUBSTITUTE_DECLARED','UNSUPPORTED_FONT_PROFILE'];assert all(v['classification']in valid for v in rows)and common['all_page2_fonts_supported']is all(v['classification']!='UNSUPPORTED_FONT_PROFILE'for v in rows)
    for key in ['MediaBox_as_parsed','CropBox_as_parsed']if role=='A'else['MediaBox_as_returned','CropBox_as_returned','display_rect_as_returned']:
        v=private[key];assert type(v)is list and len(v)==4 and all(type(x)in [int,float]and math.isfinite(x)and abs(x)<=1e6 for x in v)and v[0]<v[2]and v[1]<v[3]
    return True
def run(mode,config,out,owned=False):
    assert mode in ['FONT','RASTER','DELIVERY','OBSERVATION'];c=io.read(config);s=io.read(io.SPEC);manifest=io.OWNED_MANIFEST if owned else io.FREEZE;assert io.verify(manifest);source=c['source'];assert io.local(source).stat().st_size==c['source_bytes']and io.sha(source)==c['source_SHA256']
    if owned:io.owned(config);io.owned(out);io.owned(source)
    else:
        tag='delivery_'+c['target']['role']if mode=='DELIVERY'else mode.lower();assert config==io.BASE+'/'+tag+'_config.json'and out==io.BASE+'/'+tag+'_run';io.guard('OP_E1089_launch_gate_v1')
    io.local(out).mkdir(parents=True,exist_ok=False);roles=['POPPLER','MUPDF']if mode=='RASTER'else['A','B'];actors=[];values=[]
    for role in roles:
        dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;command=[s['BUNDLED'],'-B','-X','utf8',str(io.R/'tools/E1089_worker.py'),mode,role,config,dest]+(['OWNED']if owned else[]);timed=False;cleanup=None
        with io.local(out+'/'+role+'_stdout.bin').open('xb')as o,io.local(out+'/'+role+'_stderr.bin').open('xb')as e:
            p=subprocess.Popen(command,cwd=io.R,env=io.env(),stdout=o,stderr=e,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:code=p.wait(timeout=.1 if fault=='deadline'else s['actor_seconds'])
            except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(p,io.local(out+'/'+role+'_cleanup'));code=p.wait(timeout=2)
        term=out+'/'+role+'_terminal.json';io.write(term,dict(command=command,parent_pid=os.getpid(),child_pid=p.pid,returncode=code,child_ended=p.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=s['private_result_cap'];actors.append(dict(role=role,result=dest,terminal=term,success=ok))
        if ok:
            v=io.read(dest);assert v['mode']==mode and v['role']==role and v['pid']==p.pid and v['parent_pid']==os.getpid();values.append(v)
            if fault in ['ledger_missing','ledger_mutation','ledger_truncation']:
                path=io.local(v['ledger']['path']);assert path.is_relative_to(io.local(out))
                if fault=='ledger_missing':path.unlink()
                elif fault=='ledger_mutation':
                    with path.open('ab')as f:f.write(b'OWNED')
                else:
                    with path.open('r+b')as f:f.truncate(max(0,path.stat().st_size-2))
        if fault=='input_mutation':
            assert owned;io.owned(source)
            with io.local(source).open('ab')as f:f.write(b'OWNED')
    a=dict(utc=io.now(),mode=mode,P0='PASS_SCOPED_PROVENANCE',status='CONTRACT_NOT_READY',primary=None,projection=None,complete_contracts_identical=None,actors=actors,all_owned_children_ended=True,source_identity_after=io.sha(source)==c['source_SHA256'])
    if len(values)!=2:a['P0']='PARTIAL_REQUIRED_ACTOR'
    else:
        try:
            assert a['source_identity_after'];ledgers=[]
            for v in values:
                link=v['ledger'];path=io.local(link['path']);assert path.is_relative_to(io.local(out))and path.stat().st_size<=s['private_result_cap']and io.sha(link['path'])==link['SHA256'];ledger=io.read(link['path']);assert ledger['status']==v['status']and typed(ledger['projection'])==typed(v['projection'])and v['source_SHA256']==c['source_SHA256']and v['status']in ['COMPLETE','CONTRACT_REFUSAL','RUNTIME_GATE_REFUSAL']and (v['projection']is None)==(v['status']!='COMPLETE');assert type(v['runtime_gate_pass'])is type(ledger['runtime_gate_pass'])is bool and type(v['callback_entries'])is type(ledger['callback_entries'])is int and v['runtime_gate_pass']is ledger['runtime_gate_pass']and v['callback_entries']==ledger['callback_entries']==(1 if v['runtime_gate_pass']else 0)
                if mode=='FONT'and v['projection']is not None:assert font_inventory(ledger['private'],v['projection'],v['role'],c['owned_page_count']if owned else s['expected_page_count'],s)
                ledgers.append(ledger)
            if mode=='RASTER':
                if all(v['status']=='COMPLETE'for v in values):
                    from tools.E1089_render import raster_profile
                    rasters=[]
                    for v in values:
                        data=v['projection'];proof=raster_profile(io.local(data['path']),s);assert all(data[k]==proof[k]for k in proof)and data['renderer']==v['role']and data['source_SHA256']==c['source_SHA256']and data['physical_PDF_page']==2 and data['DPI']==s['DPI'];rasters.append(data)
                    a.update(status='TWO_FULL_SOURCE_VIEWPORT_RASTERS_READY',primary=True,projection=rasters)
            else:
                same=values[0]['status']==values[1]['status']and typed(values[0]['projection'])==typed(values[1]['projection']);a['complete_contracts_identical']=same
                if same and values[0]['projection']is not None:
                    projection=values[0]['projection'];ready=projection['all_page2_fonts_supported']if mode=='FONT'else projection['primary']if mode=='OBSERVATION'else True;a.update(status='TWO_COMPLETE_'+mode+'_CONTRACTS_AGREE',primary=True if ready else None,projection=projection)
                elif not same:a['status']='COMPLETE_'+mode+'_CONTRACT_DISAGREEMENT'
        except Exception:a.update(P0='NOT_READY_PROVENANCE',primary=None,projection=None,complete_contracts_identical=None)
    paths=[config]+[p.relative_to(io.R).as_posix()for p in io.local(out).rglob('*')if p.is_file()]
    if mode=='RASTER'and a['projection']is not None:paths += [v['path']for v in a['projection']]
    a['bindings']={p:io.sha(p)for p in paths};a['bindings'][source]=c['source_SHA256'];return a
