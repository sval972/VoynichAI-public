from pathlib import Path
import sys,os,time,json,copy,importlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
mode,role,config,dest=sys.argv[1:5];owned=sys.argv[5:]==['OWNED'];assert mode in ['FONT','RASTER','DELIVERY','OBSERVATION'];assert role in (['POPPLER','MUPDF']if mode=='RASTER'else['A','B']);c=io.read(config);s=io.read(io.SPEC);fault=c.get('faults',{}).get(role)if owned else None;tag='delivery_'+c['target']['role']if mode=='DELIVERY'else mode.lower()
if owned:io.owned(config);io.owned(dest);io.owned(c['source']);manifest=io.OWNED_MANIFEST
else:
    assert config==io.BASE+'/'+tag+'_config.json'and dest==io.BASE+'/'+tag+'_run/'+role+'.json';io.guard('OP_E1089_launch_gate_v1');manifest=io.FREEZE
    if mode=='DELIVERY':assert c['target']['role']in s['roles']and c['source']==io.BASE+'/captures/'+c['target']['role']+'.json'
    if mode in ['FONT','RASTER']:assert all(c[k]==s[k]for k in ['source','source_bytes','source_SHA256'])
    if mode=='OBSERVATION':assert c['source']==io.BASE+'/observation.json'
cap=None;extra=None
if fault=='wrong_runtime_context':cap=io.read('data/metadata/E1087_code_freeze.json')['context_capsules']['controller']
if fault=='runtime_hash_mutation':
    cap=copy.deepcopy(io.read('data/metadata/E1087_code_freeze.json')['context_capsules']['bundled']);next(v for v in cap['records']if v['path']!=cap['interpreter'])['sha256']='0'*64
if fault=='renderer_hash_mutation':
    extra=copy.deepcopy(io.read(manifest)['renderer_runtime_files']);extra[0]['sha256']='0'*64
gate_pass=False;gate_error=None
try:assert io.verify(manifest,'bundled',cap,extra);gate_pass=True
except Exception as e:gate_error=type(e).__name__
if fault=='failure':raise RuntimeError('OWNED worker failure')
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(120)
status='RUNTIME_GATE_REFUSAL';projection=None;private=None;error=gate_error;entries=0
if gate_pass:
    entries=1;source=io.local(c['source']);assert source.stat().st_size==c['source_bytes']and io.sha(c['source'])==c['source_SHA256'];sys.path.insert(0,str(io.local(s['MuPDF_target'])));status='COMPLETE'
    try:
        if mode=='FONT':
            count=c['owned_page_count']if owned else s['expected_page_count'];v=importlib.import_module('tools.E1089_font_'+role).inspect(source,count,s);projection=v['common'];private=v['private']
        elif mode=='RASTER':
            from tools.E1089_render import render
            count=c['owned_page_count']if owned else s['expected_page_count'];out=io.local(c['output_root']+'/'+role+'.png')
            if owned:io.owned(out.relative_to(R).as_posix())
            else:
                io.guard('OP_E1089_font_gate_v1');assert io.read(io.BASE+'/font_audit.json')['primary']is True and c['source']==s['source']and c['source_SHA256']==s['source_SHA256']and c['output_root']==io.BASE+'/rasters'
            projection=render(role,source,out,count,s);private=projection
        elif mode=='DELIVERY':projection=importlib.import_module('tools.E1089_delivery_'+role).inspect(source.read_bytes(),c['target'],s);private=projection
        else:projection=importlib.import_module('tools.E1089_observation_'+role).inspect(source.read_bytes(),s,c['targets']);private=projection
        if fault=='disagreement':projection=dict(projection,OWNED_UNEXPECTED_FIELD=True)
        if fault=='private_inventory_mutation'and mode=='FONT'and private['fonts']:
            private=copy.deepcopy(private);private['fonts'][0]['index']=999
        assert len(json.dumps(dict(projection=projection,private=private),ensure_ascii=True).encode('ascii'))<=s['private_result_cap']-2048
    except OSError:raise
    except Exception as e:status='CONTRACT_REFUSAL';projection=None;private=None;error=type(e).__name__
    assert io.sha(c['source'])==c['source_SHA256']
ledger=dest+'.ledger.json';io.write(ledger,dict(status=status,projection=projection,private=private,private_error_class=error,runtime_gate_pass=gate_pass,callback_entries=entries));io.write(dest,dict(mode=mode,role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,source_SHA256=c['source_SHA256'],runtime_gate_pass=gate_pass,callback_entries=entries,ledger=dict(path=ledger,SHA256=io.sha(ledger))))
